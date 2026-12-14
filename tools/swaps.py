"""Swap stage: Nature's Spirit plants take over part of Still Life's own ground plants, in place, and saplings grow Still Life shapes.

Still Life places its ground plants with small random_patch features (one block, or a weighted pair, per patch). Every swap here starts
from that patch and changes only which block it places, so position, density, patch size and ground rules stay Still Life's.

Drifts (0.9.0): the new plant is not sprinkled evenly with a dice roll per plant (that reads as salt and pepper). A smooth noise across
the landscape decides where it takes over: a minecraft:noise_threshold_provider in the patch, so it forms its own stretches (a dune of
marram, a slope of lavender, a tundra flat of frigid grass) with soft edges, and Still Life's plant keeps the rest. Inside a drift a few of
Still Life's plants stay (1 - high_chance), outside it a few strays of the new plant appear (stray), so the edges blend.

  * mode "patch" (flowers, berries): whole clumps, large drifts, almost pure inside;
  * mode "tuft" (grass, ferns, succulents): smaller drifts with more mixing.
The share is the part of the area the drifts cover (the threshold comes from it); tools/swaps.json "drift" sets scale and mixing.

Where the patch file is used only in the right biomes (Still Life's rose bushes are Mediterranean-only), the file itself is overridden.
Where it is shared with other climates (grass_normal is in 163 biomes), "biomes" names a class: the patch and Still Life's placed
features for it are copied into this mod's namespace and swapped in per biome with neoforge:remove_features + add_features, exactly like
the fallen logs.

Every swap reads the current version of the Still Life file (the pack's override if an earlier stage wrote one, e.g. geology), so stages
stack instead of overwriting each other.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from statistics import NormalDist

from common import PACK_NAMESPACE, BlockReport, Jar

SL_CF = "data/still_life/worldgen/configured_feature/"
SL_PF = "data/still_life/worldgen/placed_feature/"
SL_BIOME_DIR = "data/still_life/worldgen/biome/"
STEP_NAMES = ["raw_generation", "lakes", "local_modifications", "underground_structures", "surface_structures",
              "strongholds", "underground_ores", "underground_decoration", "fluid_springs", "vegetal_decoration", "top_layer_modification"]
DRIFT_DEFAULTS = {
    "patch": {"scale": 0.025, "high_chance": 0.95, "stray": 0.0},
    "tuft": {"scale": 0.045, "high_chance": 0.8, "stray": 0.05},
}
NOISE_SD = 0.3          # spread of a one-octave Minecraft normal noise; the threshold for an area share comes from it (measured, see report)
SLOTS = 20              # states lists are weights spelled out as repeats


@dataclass
class SwapResult:
    id: str
    feature: str
    mode: str
    from_block: str
    to: list
    biomes: list                                      # [] = every biome that uses the patch
    providers: int = 0                                # block providers changed
    placed: list = field(default_factory=list)       # Still Life placed features copied (scoped swaps)
    biome_count: int = 0
    why: str = ""
    drift: str = ""                                   # summary of the noise settings


@dataclass
class SwapPlan:
    results: list = field(default_factory=list)
    files: "OrderedDict[str, dict]" = field(default_factory=OrderedDict)    # path under the pack's data/ -> json
    saplings: "OrderedDict[str, list]" = field(default_factory=OrderedDict)
    decorated: list = field(default_factory=list)    # (decorator id, feature path, decorator type)

    def put(self, rel: str, j: dict):
        self.files[rel] = j


# ---------------------------------------------------------------- reading the current state

class Current:
    """Still Life data as the pack will see it: the pack's override if one exists (written by an earlier stage or swap), else the jar."""

    def __init__(self, sl: Jar, pack: Path, written: dict):
        self.sl, self.pack, self.written = sl, pack, written

    def read(self, rel: str):
        if rel in self.written:
            return copy.deepcopy(self.written[rel])
        p = self.pack / "data" / rel
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
        name = "data/" + rel
        if not self.sl.has(name):
            raise SystemExit(f"swaps: {name} is not in the Still Life jar")
        return self.sl.read_json(name)


def _biome_features(sl: Jar) -> "dict[str, dict[str, int]]":
    """placed feature id -> {biome name: step index}"""
    out: dict = defaultdict(dict)
    for n in sl.names(prefix=SL_BIOME_DIR, suffix=".json"):
        b = n[len(SL_BIOME_DIR):-5]
        for step, feats in enumerate(sl.read_json(n).get("features", [])):
            for f in feats if isinstance(feats, list) else [feats]:
                if isinstance(f, str):
                    out[f][b] = step
    return out


def _placed_users(sl: Jar, cf_id: str) -> list:
    out = []
    for n in sl.names(prefix=SL_PF, suffix=".json"):
        j = sl.read_json(n)
        if j.get("feature") == cf_id:
            out.append(n[len("data/"):])
    return out


def expand_class(cfg: dict, name: str, sl_biomes: list) -> list:
    cls = cfg["classes"].get(name)
    if cls is None:
        raise SystemExit(f"swaps.json: unknown biome class {name!r}")
    hit = set()
    for pat in cls["patterns"]:
        rx = re.compile(pat)
        m = [b for b in sl_biomes if rx.search(b)]
        if not m:
            raise SystemExit(f"swaps.json: class {name!r} pattern {pat!r} matches no Still Life biome")
        hit.update(m)
    return sorted(hit)


# ---------------------------------------------------------------- transforms

def _ns_state(orig: dict, block: str, report: BlockReport | None) -> dict:
    """The Nature's Spirit state standing in for `orig`: same block properties where the new block has them (half=lower stays lower)."""
    st = OrderedDict(Name=block)
    if report is not None and not report.has(block):
        raise SystemExit(f"swaps: {block} is not a registered block")
    props = report.properties(block) if report is not None else {}
    keep = OrderedDict((k, v) for k, v in orig.get("Properties", {}).items() if k in props and v in props[k])
    if keep:
        st["Properties"] = keep
    return st


def _providers(node, names: set, out: list):
    """simple_block configs whose state provider places one of `names`."""
    if isinstance(node, dict):
        if node.get("type") == "minecraft:simple_block":
            tp = node["config"]["to_place"]
            t = tp.get("type")
            if t == "minecraft:simple_state_provider" and tp["state"]["Name"] in names:
                out.append(node["config"])
            elif t == "minecraft:weighted_state_provider" and any(e["data"]["Name"] in names for e in tp["entries"]):
                out.append(node["config"])
        for v in node.values():
            _providers(v, names, out)
    elif isinstance(node, list):
        for v in node:
            _providers(v, names, out)
    return out


def _spell(entries: list) -> list:
    """[(state, weight)] -> list of states with repeats in proportion (at least one each), about SLOTS long."""
    total = sum(w for _, w in entries if w > 0)
    out = []
    for st, w in entries:
        if w > 0:
            out += [copy.deepcopy(st)] * max(1, round(w / total * SLOTS))
    return out


def threshold_for(area: float) -> float:
    """Noise value above which `area` (0..1) of the ground lies."""
    area = min(max(area, 0.02), 0.98)
    return round(NormalDist(0, NOISE_SD).inv_cdf(1 - area), 4)


def _drift(src: dict, pairs: list, report, params: dict, seed: int) -> tuple[dict, int]:
    """pairs: [(from block, [{"block", "share"}])]. Every provider placing a `from` block becomes a noise_threshold_provider: above the
    threshold (about `share` of the ground) the new plants, with Still Life's plant kept at 1 - high_chance; below it Still Life's own mix
    plus `stray` of the new plants."""
    out = copy.deepcopy(src)
    mapping = {f: to for f, to in pairs}
    share = max(sum(t["share"] for t in to) for _, to in pairs)
    if not 0 < share < 1:
        raise SystemExit(f"swaps: shares must add up to more than 0 and less than 1, got {share}")
    hc, stray = params["high_chance"], params["stray"]
    confs = _providers(out, set(mapping), [])
    for conf in confs:
        tp = conf["to_place"]
        orig = [(tp["state"], 1)] if tp["type"] == "minecraft:simple_state_provider" else [(e["data"], e["weight"]) for e in tp["entries"]]
        high, low, default, best = [], [], None, -1
        for st, w in orig:
            if w <= 0:
                continue
            low.append((st, w))
            to = mapping.get(st["Name"])
            if not to:
                high.append((st, w))
                continue
            if w > best:
                default, best = st, w
            tot = sum(t["share"] for t in to)
            for t in to:
                ns_st = _ns_state(st, t["block"], report)
                high.append((ns_st, w * t["share"] / tot))
                if stray > 0:
                    low.append((ns_st, w * stray * t["share"] / tot))
        conf["to_place"] = OrderedDict(
            type="minecraft:noise_threshold_provider", seed=seed,
            noise=OrderedDict(firstOctave=0, amplitudes=[1.0]), scale=params["scale"],
            threshold=threshold_for(share / hc), high_chance=hc, default_state=copy.deepcopy(default),
            low_states=_spell(low), high_states=_spell(high))
    return out, len(confs)


# ---------------------------------------------------------------- plan

def plan_swaps(sl: Jar, pack: Path, cfg: dict, report: BlockReport | None, written: dict) -> SwapPlan:
    plan = SwapPlan()
    cur = Current(sl, pack, written)
    sl_biomes = [n[len(SL_BIOME_DIR):-5] for n in sl.names(prefix=SL_BIOME_DIR, suffix=".json")]
    in_biomes = _biome_features(sl)
    ns = PACK_NAMESPACE
    scoped_by_feature: dict = defaultdict(set)
    defaults = {k: dict(DRIFT_DEFAULTS[k], **cfg.get("drift_defaults", {}).get(k, {})) for k in DRIFT_DEFAULTS}

    for sw in cfg["swaps"]:
        if sw.get("enabled", True) is False:
            continue
        feature, mode = sw["feature"], sw["mode"]
        if mode not in defaults:
            raise SystemExit(f"swaps.json {sw['id']}: mode must be 'patch' or 'tuft'")
        pairs = [(sw["from"], sw["to"])] + [(a["from"], a["to"]) for a in sw.get("also", [])]
        params = dict(defaults[mode], **sw.get("drift", {}))
        # a tall partner (tall grass, large fern) takes its short plant's seed so both grow in the same drifts
        seed = int(hashlib.sha1(sw.get("seed_from", sw["id"]).encode()).hexdigest()[:8], 16)
        rel = f"still_life/worldgen/configured_feature/{feature}.json"
        src = cur.read(rel)
        new, count = _drift(src, pairs, report, params, seed)
        if count == 0:
            raise SystemExit(f"swaps.json {sw['id']}: {[f for f, _ in pairs]} not found in a block provider of still_life:{feature}")
        frm = " + ".join(f for f, _ in pairs)
        to = [t for _, ts in pairs for t in ts]
        res = SwapResult(sw["id"], feature, mode, frm, to, [], count, why=sw.get("why", ""),
                         drift=f"scale {params['scale']}, {round(params['high_chance'] * 100)}% inside, {round(params['stray'] * 100)}% strays")
        cf_id = f"still_life:{feature}"
        users = _placed_users(sl, cf_id)
        if not sw.get("biomes"):
            written[rel] = new
            plan.put(rel, new)
            res.biome_count = len({b for u in users for b in in_biomes.get("still_life:" + u[len("still_life/worldgen/placed_feature/"):-5], {})})
        else:
            targets = set(expand_class(cfg, sw["biomes"], sl_biomes))
            overlap = scoped_by_feature[feature] & targets
            if overlap:
                raise SystemExit(f"swaps.json {sw['id']}: biomes already swapped for {feature}: {sorted(overlap)[:5]}")
            scoped_by_feature[feature] |= targets
            res.biomes = sorted(targets)
            new_cf = f"{ns}:swaps/{sw['id']}"
            plan.put(f"{ns}/worldgen/configured_feature/swaps/{sw['id']}.json", new)
            used = set()
            for u in users:
                pf_name = u[len("still_life/worldgen/placed_feature/"):-5]
                pf_id = f"still_life:{pf_name}"
                here = {b: s for b, s in in_biomes.get(pf_id, {}).items() if b in targets}
                if not here:
                    continue
                pf = cur.read(u)
                pf["feature"] = new_cf
                short = pf_name.rsplit("/", 1)[-1]
                new_pf = f"{ns}:swaps/{sw['id']}/{short}"
                plan.put(f"{ns}/worldgen/placed_feature/swaps/{sw['id']}/{short}.json", pf)
                res.placed.append(pf_id)
                by_step = defaultdict(list)
                for b, s in here.items():
                    by_step[s].append(b)
                for step, bs in sorted(by_step.items()):
                    bl = [f"still_life:{b}" for b in sorted(bs)]
                    tag = hashlib.sha1(",".join(bl).encode()).hexdigest()[:6]
                    base = f"{ns}/neoforge/biome_modifier/swaps/{sw['id']}__{short}__{tag}"
                    plan.put(base + "_remove.json", OrderedDict(type="neoforge:remove_features", biomes=bl, features=[pf_id],
                                                                steps=[STEP_NAMES[step]]))
                    plan.put(base + "_add.json", OrderedDict(type="neoforge:add_features", biomes=bl, features=[new_pf],
                                                             step=STEP_NAMES[step]))
                used.update(here)
            if not used:
                raise SystemExit(f"swaps.json {sw['id']}: no biome of class {sw['biomes']!r} uses {cf_id}")
            res.biome_count = len(used)
        plan.results.append(res)

    for key, variants in cfg.get("saplings", {}).items():
        if key.startswith("_"):
            continue
        for v in variants:
            vns, vpath = v.split(":", 1)
            if not (v in _known_features(pack, written) or sl.has(f"data/{vns}/worldgen/configured_feature/{vpath}.json")):
                raise SystemExit(f"swaps.json saplings {key}: {v} does not exist")
        kns, kpath = key.split(":", 1)
        j = OrderedDict(type="minecraft:simple_random_selector",
                        config=OrderedDict(features=[OrderedDict(feature=v, placement=[]) for v in variants]))
        plan.files[f"{kns}/worldgen/configured_feature/{kpath}.json"] = j
        plan.saplings[key] = list(variants)

    for dec in cfg.get("decorators", []):
        if dec.get("enabled", True) is not False:
            _decorate(dec, cur, pack, written, plan)
    return plan


# ---------------------------------------------------------------- tree decorators added to existing trees and fallen logs

def _has_mushrooms(cf: dict) -> bool:
    """A fallen log Still Life itself treats as damp: it already grows mushrooms or moss on top."""
    return any(d.get("type") == "minecraft:attached_to_logs" and re.search(r"mushroom|moss", json.dumps(d.get("block_provider", {})))
               for d in cf.get("config", {}).get("log_decorators", []))


def _decorate(dec: dict, cur: Current, pack: Path, written: dict, plan: SwapPlan):
    """Adds one decorator (VanillaBackport's shelf mushroom) to Still Life's fallen logs that already carry mushrooms, this pack's own
    fallen-log copies of them, and the Still Life tree files listed in `trees`. Reads the current version (tree re-skins stack)."""
    d = dec["decorator"]
    targets = []
    if dec.get("fallen_logs"):
        for n in cur.sl.names(prefix=SL_CF + "cf_foliage/trees/fallen/", suffix=".json"):
            targets.append(n[len("data/"):])
        own = pack / "data" / PACK_NAMESPACE / "worldgen/configured_feature/fallen"
        if own.exists():
            targets += sorted(p.relative_to(pack / "data").as_posix() for p in own.rglob("*.json"))
    for t in dec.get("trees", []):
        targets.append(f"still_life/worldgen/configured_feature/cf_foliage/trees/{t}.json")
    for rel in targets:
        j = cur.read(rel)
        if j.get("type") == "minecraft:fallen_tree":
            if not _has_mushrooms(j):
                continue
            decs = j["config"].setdefault("log_decorators", [])
            confs = [j["config"]] if not any(x.get("type") == d["type"] for x in decs) else []
            if confs:
                decs.append(copy.deepcopy(d))
        else:
            from trees import tree_configs
            confs = [c for c in tree_configs(j) if not any(x.get("type") == d["type"] for x in c.get("decorators", []))]
            if not confs:
                if "trees/" in rel and rel.endswith(tuple(f"{t}.json" for t in dec.get("trees", []))) and not tree_configs(j):
                    # a re-skinned tree with several leaf colours is a selector over this pack's copies: decorate those
                    for f in j.get("config", {}).get("features", []):
                        fid = f["feature"] if isinstance(f, dict) else f
                        if isinstance(fid, str) and fid.startswith(PACK_NAMESPACE + ":"):
                            targets.append(f"{PACK_NAMESPACE}/worldgen/configured_feature/{fid.split(':', 1)[1]}.json")
                continue
            for c in confs:
                c.setdefault("decorators", []).append(copy.deepcopy(d))
        if not confs:
            continue
        written[rel] = j
        plan.put(rel, j)
        plan.decorated.append((dec["id"], rel, d["type"]))
    if not plan.decorated or all(x[0] != dec["id"] for x in plan.decorated):
        raise SystemExit(f"swaps.json decorators {dec['id']}: nothing was decorated")


def _known_features(pack: Path, written: dict) -> set:
    out = set()
    root = pack / "data"
    for p in root.glob("*/worldgen/configured_feature/**/*.json"):
        r = p.relative_to(root).as_posix()
        nsp, rest = r.split("/", 1)
        out.add(f"{nsp}:{rest[len('worldgen/configured_feature/'):-5]}")
    for r in written:
        nsp, rest = r.split("/", 1)
        if rest.startswith("worldgen/configured_feature/"):
            out.add(f"{nsp}:{rest[len('worldgen/configured_feature/'):-5]}")
    return out
