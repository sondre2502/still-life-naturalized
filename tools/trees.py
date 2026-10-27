"""B1: re-skin Still Life trees with Nature's Spirit wood and leaves, keeping Still Life's shapes.

Rules (all configurable per species in mapping.json):
  * block state {"Name": vanilla *_log / stripped_*_log}   -> species log   (axis kept if NS block has it)
  * block state {"Name": vanilla *_wood / stripped_*_wood} -> species wood
  * block state {"Name": vanilla *_leaves}                 -> species leaves (distance/persistent/waterlogged kept if valid)
  * everything else (dirt, rooted dirt, roots, moss, snow, vines, air, ...) and every decorator type is left alone.
  * block-id strings in `blocks` / `muddy_roots_in` lists are renamed only when the same file *produces* that id
    (a marker or trunk block that the tree itself places, e.g. cedar's crowding check on its own oak_log). Ids the
    file never places (e.g. palm's oak_leaves/acacia_leaves match) refer to blocks in the world and stay vanilla.
  * several leaf blocks per species => one copy of the tree config per leaf block, picked per tree.
  * no leaf blocks ("leaves": []) => the tree keeps Still Life's own leaves (new bark, same crown: maple bark with dark oak leaves).
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field

from common import (PACK_NAMESPACE, SL_CONFIGURED, SL_PLACED, SL_TREES, BlockReport, Jar)

LOG_RE = re.compile(r"^minecraft:(?:stripped_)?[a-z_]+_log$")
WOOD_RE = re.compile(r"^minecraft:(?:stripped_)?[a-z_]+_wood$")
LEAVES_RE = re.compile(r"^minecraft:[a-z_]+_leaves$")
# Only `blocks` (matching_blocks predicates) is renamed. `muddy_roots_in` is deliberately NOT: it selects which
# *existing* world blocks get muddy roots, and both root providers map to the same NS block anyway.
ID_LIST_KEYS = ("blocks",)


def role_of(block_id: str):
    if LOG_RE.match(block_id):
        return "log"
    if WOOD_RE.match(block_id):
        return "wood"
    if LEAVES_RE.match(block_id):
        return "leaves"
    return None


def is_state(node) -> bool:
    return isinstance(node, dict) and isinstance(node.get("Name"), str) and set(node) <= {"Name", "Properties"}


def short_where(path) -> str:
    skip = {"config", "feature", "features", "data", "entries", "state"}
    parts = [str(p) for p in path if not str(p).isdigit() and p not in skip]
    return ".".join(parts[-2:]) if parts else "(root)"


# ---------------------------------------------------------------- config

@dataclass
class FileCfg:
    file: str
    species: str
    log: str
    wood: str
    leaves: list  # [(block, weight)]
    swap_decorator_leaves: bool
    note: str = ""
    ns_trees: dict = field(default_factory=dict)         # leaf block (or "*") -> NS configured tree to take decorators from
    ns_decorators: bool = False
    exclude_decorators: list = field(default_factory=list)
    replace_with: str | None = None                      # replace the whole file with a reference to this NS placed feature
    mix_ns: dict = field(default_factory=dict)           # {"tree": NS configured tree, "weight": n, "keep": m}: n in n+m trees use NS's shape


def load_cfgs(mapping: dict) -> dict[str, FileCfg]:
    defaults = mapping.get("defaults", {})
    out: dict[str, FileCfg] = {}
    for species, s in mapping["species"].items():
        replace = s.get("replace_with", {})
        for f in s["files"]:
            if f in out:
                raise ValueError(f"{f} is mapped twice")
            ov = s.get("file_overrides", {}).get(f, {})
            leaves = ov.get("leaves", s.get("leaves", []))
            ns_trees = ov.get("ns_trees", s.get("ns_trees", {"*": s["ns_tree"]} if "ns_tree" in s else {}))
            out[f] = FileCfg(
                file=f,
                species=species,
                log=ov.get("log", s.get("log", "")),
                wood=ov.get("wood", s.get("wood", "")),
                leaves=[(l["block"], int(l.get("weight", 1))) for l in leaves],
                swap_decorator_leaves=ov.get("swap_decorator_leaves", s.get("swap_decorator_leaves", defaults.get("swap_decorator_leaves", True))),
                note=s.get("_note", ""),
                ns_trees=ns_trees,
                ns_decorators=ov.get("ns_decorators", s.get("ns_decorators", defaults.get("ns_decorators", False))),
                exclude_decorators=list(defaults.get("exclude_decorators", [])),
                replace_with=replace.get(f),
                mix_ns=s["mix_ns"] if f in s.get("mix_ns", {}).get("files", []) else {},
            )
    return out


def ns_tree_decorators(ns: Jar, tree_id: str, exclude: list) -> list:
    """Decorators of Nature's Spirit's own tree config (`natures_spirit:willow_tree`...), minus excluded types."""
    ns_name, path = tree_id.split(":", 1)
    j = ns.read_json(f"data/{ns_name}/worldgen/configured_feature/{path}.json")
    if j.get("type") != "minecraft:tree":
        raise ValueError(f"{tree_id} is not a minecraft:tree configured feature")
    return [copy.deepcopy(d) for d in j["config"].get("decorators", []) if d.get("type") not in exclude]


# ---------------------------------------------------------------- transform

@dataclass
class Sub:
    role: str
    from_name: str
    from_props: dict
    to_name: str
    to_props: dict
    dropped: list
    where: str
    decorator: bool
    kept: bool = False  # decorator leaves deliberately left vanilla


@dataclass
class Result:
    json: dict
    subs: list = field(default_factory=list)
    id_swaps: list = field(default_factory=list)      # (from, to, where)
    stray_ids: list = field(default_factory=list)     # (id, where): vanilla wood/leaf ids left unchanged
    unchanged_states: dict = field(default_factory=dict)  # block name -> count
    errors: list = field(default_factory=list)
    added_decorators: list = field(default_factory=list)  # (type, probability-or-None, ns tree id) injected from Nature's Spirit
    skipped_decorators: list = field(default_factory=list)  # (type, reason)


def collect_state_names(node, out=None):
    out = set() if out is None else out
    if is_state(node):
        out.add(node["Name"])
    elif isinstance(node, dict):
        for v in node.values():
            collect_state_names(v, out)
    elif isinstance(node, list):
        for v in node:
            collect_state_names(v, out)
    return out


def produced_ids(src: dict) -> set:
    return {n for n in collect_state_names(src) if role_of(n)}


def transform(src: dict, cfg: FileCfg, leaf_block: str, report: BlockReport | None, produced: set,
              ns: Jar | None = None) -> Result:
    """`produced` = vanilla wood/leaf ids that the whole species places (union over its files). Files of one species can
    depend on each other's marker blocks (palm_crown matches the oak_wood markers palm_trunk places)."""
    res = Result(json={})
    target = {"log": cfg.log, "wood": cfg.wood, "leaves": leaf_block}

    def validate_block(block_id):
        if report is not None and not report.has(block_id):
            err = f"target block {block_id} is not in the registry report"
            if err not in res.errors:
                res.errors.append(err)

    def sub_state(node, path):
        name = node["Name"]
        role = role_of(name)
        if role is None:
            res.unchanged_states[name] = res.unchanged_states.get(name, 0) + 1
            return copy.deepcopy(node)
        decorator = "decorators" in path
        props_in = dict(node.get("Properties", {}))
        if role == "leaves" and decorator and not cfg.swap_decorator_leaves:
            res.subs.append(Sub(role, name, props_in, name, props_in, [], short_where(path), True, kept=True))
            return copy.deepcopy(node)
        new = target[role]
        if new is None:                                   # "leaves": [] keeps Still Life's leaves
            res.subs.append(Sub(role, name, props_in, name, props_in, [], short_where(path), decorator, kept=True))
            return copy.deepcopy(node)
        validate_block(new)
        if report is not None and report.has(new):
            allowed = report.properties(new)
            props_out = {k: v for k, v in props_in.items() if k in allowed and v in allowed[k]}
        else:
            props_out = dict(props_in)
        dropped = [f"{k}={v}" for k, v in props_in.items() if k not in props_out]
        out = OrderedDict(Name=new)
        if props_out:
            out["Properties"] = props_out
        res.subs.append(Sub(role, name, props_in, new, props_out, dropped, short_where(path), decorator))
        return dict(out)

    def swap_id(s, path):
        role = role_of(s)
        if role is None or s.startswith("#"):
            return s
        if s in produced and target[role] is not None:
            new = target[role]
            validate_block(new)
            res.id_swaps.append((s, new, short_where(path)))
            return new
        res.stray_ids.append((s, short_where(path)))
        return s

    def rec(node, path):
        if is_state(node):
            return sub_state(node, path)
        if isinstance(node, dict):
            out = {}
            for k, v in node.items():
                if k == "type":  # registry type ids such as minecraft:attached_to_leaves are not blocks
                    out[k] = v
                elif k in ID_LIST_KEYS and isinstance(v, (str, list)):
                    out[k] = swap_id(v, path + [k]) if isinstance(v, str) else [swap_id(x, path + [k]) if isinstance(x, str) else x for x in v]
                else:
                    out[k] = rec(v, path + [k])
            return out
        if isinstance(node, list):
            return [rec(v, path + [i]) for i, v in enumerate(node)]
        if isinstance(node, str) and role_of(node):
            res.stray_ids.append((node, short_where(path)))
        return node

    res.json = rec(src, [])

    # --- Nature's Spirit's own tree decorators (willow vines, olive branches, ...) on top of Still Life's shape
    if cfg.ns_decorators and ns is not None:
        tree_id = cfg.ns_trees.get(leaf_block) or cfg.ns_trees.get("*")
        if tree_id and tree_configs(res.json):
            places_leaves = any(s.role == "leaves" and not s.kept for s in res.subs)
            if not places_leaves:
                res.skipped_decorators.append(("all", "this file places no leaves, and NS decorators assume a crown"))
            else:
                decs = ns_tree_decorators(ns, tree_id, cfg.exclude_decorators)
                for n in collect_state_names(decs):
                    validate_block(n)
                for d in decs:
                    added = False
                    for tcfg in tree_configs(res.json):
                        existing = tcfg.setdefault("decorators", [])
                        if any(e.get("type") == d["type"] for e in existing):
                            continue
                        existing.append(copy.deepcopy(d))
                        added = True
                    if added:
                        res.added_decorators.append((d["type"], d.get("probability"), tree_id))
                    else:
                        res.skipped_decorators.append((d["type"], "already present in the Still Life tree"))
    return res


# ---------------------------------------------------------------- planning

@dataclass
class Variant:
    leaf_block: str | None   # None for single-variant files
    weight: int
    result: Result
    rel_path: str | None     # path (under still_life_naturalized configured_feature/) for multi-variant files


@dataclass
class FilePlan:
    file: str
    cfg: FileCfg
    src: dict
    variants: list
    override: dict           # json written at data/still_life/.../trees/<file>.json
    has_leaves: bool
    replaced: str | None = None   # NS placed feature the whole file was replaced with

    @property
    def multi(self) -> bool:
        return len(self.variants) > 1


def plan_file(file: str, src: dict, cfg: FileCfg, report: BlockReport | None, produced: set,
              ns: Jar | None = None) -> FilePlan:
    if cfg.replace_with:
        ns_name, path = cfg.replace_with.split(":", 1)
        if ns is not None and not ns.has(f"data/{ns_name}/worldgen/placed_feature/{path}.json"):
            raise SystemExit(f"replace_with target {cfg.replace_with} is not a placed feature in the NS jar")
        override = {"type": "minecraft:simple_random_selector", "config": {"features": [cfg.replace_with]}}
        return FilePlan(file, cfg, src, [Variant(None, 1, Result(json=override), None)], override, False, replaced=cfg.replace_with)
    first = transform(src, cfg, cfg.leaves[0][0] if cfg.leaves else None, report, produced, ns)
    has_leaves = any(s.role == "leaves" and not s.kept for s in first.subs)
    if len(cfg.leaves) > 1 and has_leaves:
        variants = []
        for block, weight in cfg.leaves:
            r = transform(src, cfg, block, report, produced, ns)
            short = block.split(":", 1)[1]
            variants.append(Variant(block, weight, r, f"trees/{file}/{short}"))
        entries = []
        for v in variants:
            entries += [{"feature": f"{PACK_NAMESPACE}:{v.rel_path}", "placement": []}] * v.weight
        override = {"type": "minecraft:simple_random_selector", "config": {"features": entries}}
    else:
        variants = [Variant(None, 1, first, None)]
        override = first.json
    if cfg.mix_ns:
        # some of these trees use Nature's Spirit's own shape: a copy of its tree config in this mod's namespace (Nature's Spirit's own id
        # is re-pointed at Still Life shapes for saplings, so referencing it would loop)
        if ns is None:
            raise SystemExit(f"{file}: mix_ns needs the Nature's Spirit jar")
        tree = cfg.mix_ns["tree"]
        tns, tpath = tree.split(":", 1)
        ns_json = ns.read_json(f"data/{tns}/worldgen/configured_feature/{tpath}.json")
        for n in collect_state_names(ns_json):
            if report is not None and not report.has(n):
                raise SystemExit(f"{file}: {tree} places {n}, which is not a registered block")
        if len(variants) == 1:
            variants = [Variant(cfg.leaves[0][0] if cfg.leaves else "still_life:own_leaves", 1, first, f"trees/{file}/still_life")]
        keep = int(cfg.mix_ns.get("keep", 1))
        weight = int(cfg.mix_ns.get("weight", 1))
        sl_entries = []
        for v in variants:
            sl_entries += [{"feature": f"{PACK_NAMESPACE}:{v.rel_path}", "placement": []}] * v.weight
        variants.append(Variant(tree, weight, Result(json=ns_json), f"ns_shapes/{tpath}"))
        entries = sl_entries * keep + [{"feature": f"{PACK_NAMESPACE}:ns_shapes/{tpath}", "placement": []}] * (weight * len(sl_entries))
        override = {"type": "minecraft:simple_random_selector", "config": {"features": entries}}
    return FilePlan(file, cfg, src, variants, override, has_leaves)


# ---------------------------------------------------------------- scans

def canon(node) -> str:
    return json.dumps(node, sort_keys=True, separators=(",", ":"))


def tree_configs(node, out=None):
    out = [] if out is None else out
    if isinstance(node, dict):
        if node.get("type") == "minecraft:tree" and isinstance(node.get("config"), dict):
            out.append(node["config"])
        for v in node.values():
            tree_configs(v, out)
    elif isinstance(node, list):
        for v in node:
            tree_configs(v, out)
    return out


def scan_references(sl: Jar, mapped: set) -> tuple[dict, list, dict]:
    """Where mapped trees are referenced, plus inline copies of their tree configs elsewhere.

    Returns (refs, inline_matches, other_inline) where
      refs         file -> sorted list of jar paths that reference still_life:cf_foliage/trees/<file>
      inline_matches  [(path, mapped_file)] exact inline copies of a mapped tree config
      other_inline path -> sorted set of vanilla wood/leaf ids used by inline tree configs outside trees/ (for review)
    """
    mapped_hashes = {}
    for f in mapped:
        for c in tree_configs(sl.read_json(f"{SL_TREES}{f}.json")):
            mapped_hashes[hashlib.sha1(canon(c).encode()).hexdigest()] = f

    refs = defaultdict(list)
    inline, other = [], {}
    for name in sl.names(prefix="data/still_life/worldgen/", suffix=".json"):
        text = sl.read_text(name)
        for f in mapped:
            if f'"still_life:cf_foliage/trees/{f}"' in text:
                refs[f].append(name.removeprefix("data/still_life/worldgen/"))
        if name.startswith(SL_TREES):
            continue
        j = json.loads(text)
        cfgs = tree_configs(j)
        if not cfgs:
            continue
        for c in cfgs:
            h = hashlib.sha1(canon(c).encode()).hexdigest()
            if h in mapped_hashes:
                inline.append((name.removeprefix("data/still_life/worldgen/"), mapped_hashes[h]))
        ids = {n for c in cfgs for n in collect_state_names(c) if role_of(n)}
        if ids:
            other[name.removeprefix("data/still_life/worldgen/")] = sorted(ids)
    return {k: sorted(v) for k, v in refs.items()}, inline, other
