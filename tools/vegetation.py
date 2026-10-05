"""B2: classify every Nature's Spirit placed feature, propose Still Life target biomes by analogy, emit biome modifiers.

NS placed features are referenced by id only; NS's feature files are never copied or altered, so NS's own density
(count / rarity / noise placement) is kept as shipped.
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter, OrderedDict, defaultdict
from dataclasses import dataclass, field

from common import PACK_NAMESPACE, Jar

NS_DATA = "data/natures_spirit/"
INCLUDE_CATEGORIES = ["wetland", "grasses_ferns", "flowers", "succulents_desert", "cold_vegetation", "mushrooms", "ground_stone"]
EXCLUDE_CATEGORIES = ["trees_bushes", "terrain", "other"]
STEP_NAMES = ["raw_generation", "lakes", "local_modifications", "underground_structures", "surface_structures",
              "strongholds", "underground_ores", "underground_decoration", "fluid_springs", "vegetal_decoration", "top_layer_modification"]


# ---------------------------------------------------------------- data loading

class NsData:
    def __init__(self, ns: Jar):
        self.placed: dict[str, dict] = {}
        self.configured: dict[str, dict] = {}
        self.biomes: dict[str, dict] = {}
        self.block_tags: dict[str, list] = {}
        self._ns = ns
        for name in ns.names(prefix=NS_DATA + "worldgen/placed_feature/", suffix=".json"):
            rel = name[len(NS_DATA + "worldgen/placed_feature/"):-5]
            self.placed[f"natures_spirit:{rel}"] = ns.read_json(name)
        for name in ns.names(prefix=NS_DATA + "worldgen/configured_feature/", suffix=".json"):
            rel = name[len(NS_DATA + "worldgen/configured_feature/"):-5]
            self.configured[f"natures_spirit:{rel}"] = ns.read_json(name)
        # NS also overrides a few minecraft: configured features (flower_warm, ...) in its always-on data
        for name in ns.names(prefix="data/minecraft/worldgen/configured_feature/", suffix=".json"):
            rel = name[len("data/minecraft/worldgen/configured_feature/"):-5]
            self.configured[f"minecraft:{rel}"] = ns.read_json(name)
        for name in ns.names(prefix=NS_DATA + "worldgen/biome/", suffix=".json"):
            self.biomes[name[len(NS_DATA + "worldgen/biome/"):-5]] = ns.read_json(name)
        for name in ns.names(prefix=NS_DATA + "tags/block/", suffix=".json"):
            self.block_tags["natures_spirit:" + name[len(NS_DATA + "tags/block/"):-5]] = ns.read_json(name).get("values", [])
        # c: biome tags per NS biome, as a short label list (evidence for the analog table)
        tags: dict[str, list] = defaultdict(list)
        base = "data/c/tags/worldgen/biome/"
        for name in ns.names(prefix=base, suffix=".json"):
            tag = name[len(base):-5].replace("/overworld", "")
            for v in ns.read_json(name).get("values", []):
                v = v["id"] if isinstance(v, dict) else v
                if v.startswith("natures_spirit:"):
                    tags[v.split(":", 1)[1]].append(tag.removeprefix("is_"))
        self.biome_tags = {b: ", ".join(sorted(set(t))) for b, t in tags.items()}

    # ---- tree detection (structural)
    def is_tree(self, placed_id: str) -> bool:
        return self._has_tree(self.placed[placed_id], {placed_id})

    def _has_tree(self, node, seen: set) -> bool:
        if isinstance(node, dict):
            if node.get("type") == "minecraft:tree":
                return True
            for k, v in node.items():
                if k in ("feature", "default") and isinstance(v, str):
                    if self._ref_has_tree(v, seen):
                        return True
                elif k == "features" and isinstance(v, list):
                    for e in v:
                        if isinstance(e, str):
                            if self._ref_has_tree(e, seen):
                                return True
                        elif self._has_tree(e, seen):
                            return True
                elif self._has_tree(v, seen):
                    return True
        elif isinstance(node, list):
            return any(self._has_tree(v, seen) for v in node)
        return False

    def _ref_has_tree(self, ref: str, seen: set) -> bool:
        if ref in seen:
            return False
        seen.add(ref)
        for table in (self.configured, self.placed):
            if ref in table and self._has_tree(table[ref], seen):
                return True
        return False

    def resolve_configured(self, placed_id: str):
        f = self.placed[placed_id]["feature"]
        if isinstance(f, str):
            return f, self.configured.get(f)
        return "(inline)", f


# ---------------------------------------------------------------- classification

@dataclass
class Feature:
    id: str
    category: str
    reason: str
    sources: list = field(default_factory=list)       # [(ns_biome, step)]
    configured_id: str = ""
    configured_type: str = ""
    placement: str = ""
    sets: list = field(default_factory=list)          # analog sets (ordered, unique)
    unmapped_sources: list = field(default_factory=list)
    risks: list = field(default_factory=list)
    skip_reason: str = ""
    enabled: bool = False
    step: int = 9                                      # decoration step: the one NS itself uses (most common over its biomes)
    keep: float = 1.0                                  # share of chunks that get the feature (1.0 = Nature's Spirit's own density)
    emit_id: str = ""                                  # placed feature the modifier references (own thinned copy, else the NS id)
    source_id: str = ""                                # for river entries: the NS placed feature they are a copy of


def classify(data: NsData, cfg: dict) -> dict[str, Feature]:
    rules = [(re.compile(r["match"]), r["category"], r["reason"]) for r in cfg["classification"]["rules"]]
    fb = cfg["classification"]["fallback"]
    out: dict[str, Feature] = {}
    for pid in sorted(data.placed):
        path = pid.split(":", 1)[1]
        if data.is_tree(pid):
            cat, reason = "trees_bushes", "tree / bush spawn (configured feature contains a tree)"
        else:
            cat, reason = fb["category"], fb["reason"]
            for rx, c, r in rules:
                if rx.search(path):
                    cat, reason = c, r
                    break
            else:
                if path.endswith("_checked"):
                    cat, reason = "trees_bushes", "checked tree variant"
        cid, cj = data.resolve_configured(pid)
        f = Feature(pid, cat, reason, configured_id=cid, configured_type=(cj or {}).get("type", "(vanilla configured feature)"))
        f.placement = placement_summary(data.placed[pid].get("placement", []))
        out[pid] = f
    # sources: every NS biome feature list
    for bname, bj in data.biomes.items():
        for step, feats in enumerate(bj.get("features", [])):
            for ft in feats:
                if isinstance(ft, str) and ft in out:
                    out[ft].sources.append((bname, step))
    for f in out.values():
        # plants always go in vegetal_decoration (as specified); only the ground/stone features keep the step NS itself uses
        if f.sources and f.category == "ground_stone":
            f.step = Counter(s for _, s in f.sources).most_common(1)[0][0]
    return out


def placement_summary(pl: list) -> str:
    parts = []
    for m in pl:
        t = m["type"].split(":")[-1]
        if t == "count":
            c = m["count"]
            parts.append(f"count {c if isinstance(c, int) else 'uniform(%s-%s)' % (c.get('min_inclusive'), c.get('max_inclusive'))}")
        elif t == "rarity_filter":
            if m["chance"] != 1:
                parts.append(f"1/{m['chance']}")
        elif t in ("noise_based_count", "noise_threshold_count"):
            parts.append("noise-driven")
        elif t in ("block_predicate_filter",):
            parts.append("predicate")
        elif t == "height_range":
            parts.append("height_range")
        elif t == "environment_scan":
            parts.append("env_scan")
    return ", ".join(parts)


# ---------------------------------------------------------------- targets & risks

def expand_sets(cfg: dict, sl: Jar) -> tuple[dict[str, list[str]], list[str]]:
    exist = {n[len("data/still_life/worldgen/biome/"):-5] for n in sl.names(prefix="data/still_life/worldgen/biome/", suffix=".json")}
    sets: dict[str, list[str]] = {}
    missing = []
    for name, s in cfg["biome_sets"].items():
        ids = []
        for b in s["biomes"]:
            if b not in exist:
                missing.append(f"{name}: {b}")
                continue
            ids.append(f"still_life:{b}")
        sets[name] = ids
    return sets, missing


ALLOW_SKIP = "not on the allow list"


def assign_targets(features: dict[str, Feature], cfg: dict, sets: dict[str, list[str]], ns_biomes: set[str]) -> list[str]:
    analogs = cfg["ns_biome_analogs"]
    unknown = sorted(ns_biomes - set(analogs))
    skip = cfg.get("skip", {})
    include_amb = set(cfg.get("include_ambiguous", []))
    allowed = cfg.get("category_allowed_sets", {})
    for f in features.values():
        seen: "OrderedDict[str, None]" = OrderedDict()
        for b, _ in f.sources:
            if b in analogs:
                for s in analogs[b]:
                    if f.category in allowed and s not in allowed[f.category]:
                        continue
                    seen[s] = None
            else:
                if b not in f.unmapped_sources:
                    f.unmapped_sources.append(b)
        f.sets = list(seen)
        included = f.category in INCLUDE_CATEGORIES or (f.category == "ambiguous" and f.id in include_amb)
        if f.id in skip:
            f.skip_reason = skip[f.id]
        allow = cfg.get("allow")
        if allow is not None:
            # curated mode: only listed features, optionally with their own (narrower) target sets
            if f.id not in allow:
                f.skip_reason = f.skip_reason or ALLOW_SKIP
            else:
                included = True
                entry = allow[f.id]
                if isinstance(entry, dict):          # {"sets": [...] | null, "keep": 0.7}
                    f.keep = float(entry.get("keep", 1.0))
                    entry = entry.get("sets")
                if entry:
                    f.sets = list(entry)
        f.enabled = bool(included and f.sets and not f.skip_reason)
    return unknown


def analyse_risks(data: NsData, features: dict[str, Feature]) -> None:
    """Static risk hints: NS-only ground blocks, required grass/mud, density. (Custom Java features were checked by hand.)"""
    for f in features.values():
        if f.category not in INCLUDE_CATEGORIES and f.category != "ambiguous":
            continue
        pj = data.placed[f.id]
        _, cj = data.resolve_configured(f.id)
        placed_names: set = set()
        _collect_names(cj, placed_names)
        preds: set = set()
        _collect_predicate_ids(pj.get("placement", []), preds)
        _collect_predicate_ids(cj, preds)
        needed = sorted(p for p in preds if p not in placed_names)
        ns_only = []
        for p in needed:
            if p.startswith("natures_spirit:"):
                ns_only.append(p)
            elif p.startswith("#natures_spirit:"):
                members = data.block_tags.get(p[1:], [])
                if not any(m.startswith("minecraft:") or m.startswith("#minecraft:") for m in members):
                    ns_only.append(p)
        vanilla_ok = any(p.startswith("minecraft:") or p.startswith("#minecraft:") for p in needed)
        if ns_only and not vanilla_ok:
            f.risks.append("NO-OP RISK: needs NS-only block " + ", ".join(f"`{x}`" for x in ns_only) + " (Still Life never generates it unless this mod's ground patches do)")
        elif ns_only:
            f.risks.append("also accepts NS blocks " + ", ".join(f"`{x}`" for x in ns_only) + " (optional)")
        for p in needed:
            if p == "minecraft:grass_block":
                f.risks.append("only places on `grass_block`")
            elif p == "minecraft:mud":
                f.risks.append("places on `mud` (only where Still Life has mud, e.g. mangrove-type wetlands)")
            elif p == "minecraft:water":
                f.risks.append("needs water at the placement position")
        if f.id.endswith("lotus_plant_placed"):
            f.risks.append("needs water surface (custom feature)")
        if f.configured_id.startswith("minecraft:") and f.configured_type.startswith("(vanilla"):
            f.risks.append("uses the vanilla configured feature `%s` with NS placement" % f.configured_id)
        if not f.sources:
            f.risks.append("not used by any NS biome (no source of analogy)")


def _collect_names(node, out):
    if isinstance(node, dict):
        if isinstance(node.get("Name"), str):
            out.add(node["Name"])
        for v in node.values():
            _collect_names(v, out)
    elif isinstance(node, list):
        for v in node:
            _collect_names(v, out)


def _collect_predicate_ids(node, out):
    if isinstance(node, dict):
        t = node.get("type", "")
        if t.endswith("matching_blocks"):
            b = node.get("blocks", [])
            out.update([b] if isinstance(b, str) else b)
        elif t.endswith("matching_block_tag"):
            out.add("#" + node.get("tag", ""))
        for v in node.values():
            _collect_predicate_ids(v, out)
    elif isinstance(node, list):
        for v in node:
            _collect_predicate_ids(v, out)
    out.discard("minecraft:air")
    out.discard("minecraft:cave_air")
    out.discard("minecraft:void_air")


# ---------------------------------------------------------------- modifiers

def target_name(sets_: list[str]) -> str:
    """Single set -> the set's own name. Several sets -> `mix_<hash>` (readable names would exceed Windows path limits).
    The report's 'Planned biome modifiers' section lists what each mix contains."""
    s = sorted(sets_)
    if len(s) == 1:
        return s[0]
    return "mix_" + hashlib.sha1("+".join(s).encode()).hexdigest()[:8]


def plan_modifiers(features: dict[str, Feature]) -> "OrderedDict[tuple, list]":
    """(category, sorted sets tuple, step) -> [placed feature ids]; one modifier each."""
    groups: "OrderedDict[tuple, list]" = OrderedDict()
    for pid in sorted(features):
        f = features[pid]
        if not f.enabled:
            continue
        groups.setdefault((f.category, tuple(sorted(f.sets)), f.step), []).append(f.emit_id or pid)
    return groups


def modifier_json(category: str, sets_: tuple, feature_ids: list, step: int = 9) -> dict:
    biomes = f"#{PACK_NAMESPACE}:sets/{sets_[0]}" if len(sets_) == 1 else f"#{PACK_NAMESPACE}:targets/{target_name(list(sets_))}"
    return OrderedDict(type="neoforge:add_features", biomes=biomes, features=list(feature_ids), step=STEP_NAMES[step])


# ---------------------------------------------------------------- thinned copies and river plants

def thin_modifier(keep: float) -> dict:
    """First placement modifier of a copy: a count of 1 with probability `keep`, else 0 (keep < 1), or `keep` runs per chunk (keep >= 1).
    Everything after it is Nature's Spirit's own placement, so a feature that ran 10 patches per chunk now runs them in `keep` of the chunks
    (same patch size, fewer patches overall); for river entries Nature's Spirit's `biome` modifier then keeps only the origins inside rivers."""
    if keep >= 1.0:                                  # more than one run per chunk: keep=3 -> 3 runs, keep=2.5 -> 2 or 3 (half each)
        lo, frac = int(keep), round((keep - int(keep)) * 100)
        if frac == 0:
            return OrderedDict(type="minecraft:count", count=lo)
        dist = [{"data": lo + 1, "weight": frac}, {"data": lo, "weight": 100 - frac}]
    else:
        w1 = max(1, min(99, round(keep * 100)))
        dist = [{"data": 1, "weight": w1}, {"data": 0, "weight": 100 - w1}]
    return OrderedDict(type="minecraft:count", count=OrderedDict(type="minecraft:weighted_list", distribution=dist))


def _thinned_copy(src_placed: dict, keep: float) -> dict:
    import copy
    out = copy.deepcopy(src_placed)
    out["placement"] = [thin_modifier(keep)] + list(out.get("placement", []))
    return out


def _sparse_configured(name: str, cj: dict, tries: float, spread) -> dict:
    """Copy of a random_patch / flower configured feature with fewer attempts per patch (`tries` is a factor) and, optionally, a wider spread:
    the same plants, but scattered singles and small groups instead of a dense clump."""
    import copy
    out = copy.deepcopy(cj)
    c = out.get("config", {})
    if "tries" not in c or "xz_spread" not in c:
        raise SystemExit(f"vegetation.json: {name} is not a patch-style feature (no tries / xz_spread), cannot make it sparser")
    c["tries"] = max(1, round(c["tries"] * tries))
    if spread:
        c["xz_spread"] = int(spread)
    return out


def plan_thinned(data: NsData, features: dict[str, Feature], cfg: dict) -> tuple[dict, list, dict]:
    """Own placed-feature copies for (a) allow-list features with keep < 1 and (b) the river entries of the config (optionally with a sparser
    configured-feature copy: `tries` factor, `spread`). Returns ({path under placed_feature/: json}, [river pseudo-features],
    {path under configured_feature/: json}); the modifier planner then references the copies."""
    placed: "OrderedDict[str, dict]" = OrderedDict()
    configured: "OrderedDict[str, dict]" = OrderedDict()
    for pid in sorted(features):
        f = features[pid]
        if f.enabled and f.keep < 1.0 and pid in data.placed:
            rel = f"thinned/{pid.split(':', 1)[1]}"
            placed[rel] = _thinned_copy(data.placed[pid], f.keep)
            f.emit_id = f"{PACK_NAMESPACE}:{rel}"
    rivers = []
    for r in cfg.get("rivers", []):
        src = r["feature"]
        if src not in data.placed:
            raise SystemExit(f"vegetation.json: river feature {src} is not a Nature's Spirit placed feature")
        name = src.split(":", 1)[1]
        rel = f"river/{name}"
        placed[rel] = _thinned_copy(data.placed[src], r["keep"])
        why = "river entry: " + r.get("why", "copy of a Nature's Spirit feature at reduced density")
        if "tries" in r or "spread" in r:
            cid, cj = data.resolve_configured(src)
            if cj is None or cid == "(inline)":
                raise SystemExit(f"vegetation.json: {src} has no separate configured feature to make sparser")
            configured[rel] = _sparse_configured(cid, cj, float(r.get("tries", 1.0)), r.get("spread"))
            placed[rel]["feature"] = f"{PACK_NAMESPACE}:{rel}"
            why += f"; patches of {round(float(r.get('tries', 1.0)) * 100)}% the attempts, spread {r.get('spread', 'as NS')}"
        base = features.get(src)
        f = Feature(f"{PACK_NAMESPACE}:{rel}", base.category if base else "wetland", why,
                    sources=[], configured_id=base.configured_id if base else "", configured_type=base.configured_type if base else "",
                    placement=base.placement if base else "", sets=list(r["sets"]), enabled=True, keep=float(r["keep"]), source_id=src)
        f.emit_id = f.id
        rivers.append(f)
    return placed, rivers, configured


# ---------------------------------------------------------------- our own ground patches (sandy soil, red moss)

def plan_patches(cfg: dict) -> tuple[dict, dict, list]:
    """Disk features that put Nature's Spirit ground blocks back in small patches (they only came from NS surface rules, which are gone).
    Returns (configured, placed, features) where features are pseudo placed-feature entries for the shared modifier planner."""
    configured, placed, feats = OrderedDict(), OrderedDict(), []
    for p in cfg.get("patches", []):
        cj = OrderedDict(type="minecraft:disk", config=OrderedDict(
            half_height=1,
            radius={"type": "minecraft:uniform", "min_inclusive": p["radius"][0], "max_inclusive": p["radius"][1]},
            state_provider={"fallback": {"type": "minecraft:simple_state_provider", "state": {"Name": p["block"]}}, "rules": []},
            target={"type": "minecraft:matching_blocks", "blocks": list(p["replace"])}))
        configured[f"ground/{p['id']}"] = cj
        placed[f"ground/{p['id']}"] = OrderedDict(
            feature=f"{PACK_NAMESPACE}:ground/{p['id']}",
            placement=[{"type": "minecraft:rarity_filter", "chance": p["rarity"]}, {"type": "minecraft:in_square"},
                       {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
                       {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"}, {"type": "minecraft:biome"}])
        f = Feature(f"{PACK_NAMESPACE}:ground/{p['id']}", "ground_stone", "generated ground patch", sets=list(p["sets"]), step=p["step"], enabled=True)
        f.placement = f"1/{p['rarity']}, radius {p['radius'][0]}-{p['radius'][1]}"
        feats.append(f)
    return configured, placed, feats
