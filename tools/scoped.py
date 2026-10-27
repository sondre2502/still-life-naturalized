"""Biome-scoped swaps of Still Life trees and bushes: new species on Still Life's own shapes, only where it fits.

Still Life builds each biome's vegetation from per-biome "group" configured features that reference placed tree/bush features. Swapping
a shared tree file would change every biome that uses it (birch_bush appears in 110 biomes), so instead, for each scoped item:
  * the source tree/bush config is transformed exactly like a normal swap (Still Life's shape, other species' blocks),
  * a copy of Still Life's placed feature (same placement) points at that new config,
  * only the listed group files are overridden, with the old placed-feature id replaced by the new one.
Nature's Spirit shapes are never used. keep_original: N keeps Still Life's own tree for N in N+1 trees (a share, not all of them).
pack "seasonal": the files go to the pack that is only enabled with Ecliptic Seasons (fixed autumn-coloured leaves need its textures).
"""
from __future__ import annotations

import copy
from collections import OrderedDict
from dataclasses import dataclass, field

from common import PACK_NAMESPACE, BlockReport, Jar
from trees import FileCfg, FilePlan, plan_file, produced_ids

SL = "still_life:"
CF = "data/still_life/worldgen/configured_feature/cf_foliage/"
PLACED = "data/still_life/worldgen/placed_feature/"
GROUPS = "data/still_life/worldgen/configured_feature/cf_foliage/groups/"


@dataclass
class ScopedItem:
    id: str
    sources: list
    log: str
    wood: str
    leaves: list
    groups: list
    note: str = ""
    keep_original: int = 0
    pack: str = "main"
    ns_features: list = field(default_factory=list)  # [(NS configured tree, weight)]: use Nature's Spirit's own shapes instead of a re-skin
    plans: list = field(default_factory=list)       # (source name, FilePlan)
    replaced: dict = field(default_factory=dict)    # group -> count of replaced references


@dataclass
class ScopedPlan:
    items: list
    configured: dict = field(default_factory=OrderedDict)   # rel -> json  (data/still_life_naturalized/worldgen/configured_feature/<rel>.json)
    placed: dict = field(default_factory=OrderedDict)       # rel -> json
    groups: dict = field(default_factory=OrderedDict)       # group name -> json (overrides under data/still_life/.../groups/)
    seasonal: set = field(default_factory=set)              # ("configured"|"placed"|"groups", key) written to the seasonal pack


def _replace(node, old: str, new: str) -> int:
    n = 0
    if isinstance(node, dict):
        for k, v in node.items():
            if v == old:
                node[k] = new
                n += 1
            else:
                n += _replace(v, old, new)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            if v == old:
                node[i] = new
                n += 1
            else:
                n += _replace(v, old, new)
    return n


def plan_scoped(sl: Jar, mapping: dict, report: BlockReport | None, ns: Jar | None = None) -> ScopedPlan:
    items = []
    for s in mapping.get("scoped", []):
        items.append(ScopedItem(s["id"], s["sources"], s["log"], s["wood"], [(l["block"], int(l.get("weight", 1))) for l in s["leaves"]],
                                s["groups"], s.get("_note", ""), int(s.get("keep_original", 0)), s.get("pack", "main"),
                                [(f["feature"], int(f.get("weight", 1))) for f in s.get("ns_features", [])]))
    plan = ScopedPlan(items)
    placed_ids = {}
    for n in sl.names(prefix=PLACED, suffix=".json"):
        placed_ids[SL + n[len(PLACED):-5]] = n

    for it in items:
        cfg = FileCfg(file=it.id, species=it.id, log=it.log, wood=it.wood, leaves=it.leaves, swap_decorator_leaves=True,
                      ns_decorators=False)
        for source in it.sources:
            kind, name = source.split("/", 1)
            src = sl.read_json(f"{CF}{kind}/{name}.json")
            rel = f"scoped/{it.id}/{name}"
            seasonal = it.pack == "seasonal"
            put = lambda kind, key, j: (getattr(plan, kind).__setitem__(key, j), seasonal and plan.seasonal.add((kind, key)))
            if it.ns_features:
                # Nature's Spirit's own tree shapes, copied into this namespace (its ids are re-pointed for saplings)
                entries = []
                for feat, weight in it.ns_features:
                    fns, fpath = feat.split(":", 1)
                    # always in the main pack: saplings point at these copies too, with or without Ecliptic Seasons
                    plan.configured[f"ns_shapes/{fpath}"] = ns.read_json(f"data/{fns}/worldgen/configured_feature/{fpath}.json")
                    entries += [OrderedDict(feature=f"{PACK_NAMESPACE}:ns_shapes/{fpath}", placement=[])] * weight
                put("configured", rel, OrderedDict(type="minecraft:simple_random_selector", config=OrderedDict(features=entries)))
            else:
                fp = plan_file(f"{it.id}/{name}", src, cfg, report, produced_ids(src), None)
                errs = [e for v in fp.variants for e in v.result.errors]
                if errs:
                    raise SystemExit(f"scoped {it.id}/{name}: {errs}")
                it.plans.append((source, fp))
                # configured: the override (single config or colour selector) plus the colour variants
                put("configured", rel, fp.override)
                if fp.multi:
                    for v in fp.variants:
                        put("configured", v.rel_path, v.result.json)
            target = rel
            if it.keep_original:
                # 1 in keep+1 trees is the new species, the rest stay Still Life's own
                target = f"{rel}_share"
                entries = [OrderedDict(feature=f"{PACK_NAMESPACE}:{rel}", placement=[])]
                entries += [OrderedDict(feature=f"{SL}cf_foliage/{kind}/{name}", placement=[])] * it.keep_original
                put("configured", target, OrderedDict(type="minecraft:simple_random_selector", config=OrderedDict(features=entries)))
            # placed features of Still Life that point at this source config (same placement, new feature)
            old_cf = f"{SL}cf_foliage/{kind}/{name}"
            mapping_ids = {}
            for pid, path in placed_ids.items():
                pj = sl.read_json(path)
                if pj.get("feature") == old_cf:
                    new_rel = f"scoped/{it.id}/{pid.split('/')[-1]}"
                    npj = copy.deepcopy(pj)
                    npj["feature"] = f"{PACK_NAMESPACE}:{target}"
                    put("placed", new_rel, npj)
                    mapping_ids[pid] = f"{PACK_NAMESPACE}:{new_rel}"
            if not mapping_ids:
                raise SystemExit(f"scoped {it.id}: no placed feature of Still Life references {old_cf}")
            for g in it.groups:
                gj = plan.groups.get(g)
                if gj is None:
                    gname = f"{GROUPS}{g}.json"
                    if not sl.has(gname):
                        raise SystemExit(f"scoped {it.id}: group file {g} does not exist in Still Life")
                    gj = sl.read_json(gname)
                    put("groups", g, gj)
                elif (("groups", g) in plan.seasonal) != seasonal:
                    raise SystemExit(f"scoped {it.id}: group {g} is also changed by a scoped item of the other pack")
                for old, new in mapping_ids.items():
                    c = _replace(gj, old, new)
                    if c:
                        it.replaced[g] = it.replaced.get(g, 0) + c
        if not it.replaced:
            raise SystemExit(f"scoped {it.id}: none of the listed groups references the sources {it.sources}; Still Life changed?")
    # drop groups that ended up unchanged (listed but never referencing any source)
    changed = {g for it in items for g in it.replaced}
    plan.groups = OrderedDict((g, j) for g, j in plan.groups.items() if g in changed)
    return plan
