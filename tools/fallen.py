"""Fallen logs that match the replaced trees.

Still Life's fallen logs mirror the bark stand-in of the trees around them: it uses pale oak logs for douglas fir, stripped dark oak for
fir, stripped pale oak for aspen, and so on, so `fallen_pale_oak_log` next to a Nature's Spirit fir is wrong. This planner works out,
per biome, which of Still Life's fallen-log features correspond ONLY to replaced trees and swaps those for fallen logs made of the
species' Nature's Spirit log (same fallen_tree config, mushrooms/moss decorators and placement as Still Life's).

Mechanism: neoforge:remove_features (Still Life's placed fallen log) + neoforge:add_features (ours), per biome group.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field

from common import PACK_NAMESPACE, BlockReport, Jar
from trees import FileCfg, collect_state_names, tree_configs

SL = "still_life:"
TREE_ID = re.compile(r"^still_life:cf_foliage/trees/([a-z_/]+)$")
STEP_NAMES = ["raw_generation", "lakes", "local_modifications", "underground_structures", "surface_structures",
              "strongholds", "underground_ores", "underground_decoration", "fluid_springs", "vegetal_decoration", "top_layer_modification"]


@dataclass
class Decision:
    biome: str
    placed_id: str
    step: int
    fallen: str                      # fallen configured name, e.g. fallen/fallen_pale_oak_log
    trunk: str
    users: list                      # tree files in the biome that use this bark block
    species: list = field(default_factory=list)   # empty => kept
    reason: str = ""


@dataclass
class FallenPlan:
    decisions: list
    configured: dict = field(default_factory=OrderedDict)   # rel path -> json   (data/still_life_naturalized/worldgen/configured_feature/<rel>.json)
    placed: dict = field(default_factory=OrderedDict)       # rel path -> json   (.../placed_feature/<rel>.json)
    modifiers: dict = field(default_factory=OrderedDict)    # rel path -> json   (.../neoforge/biome_modifier/<rel>.json)
    unhandled: list = field(default_factory=list)           # fallen logs reached only through groups (not direct biome entries)


def _read_tables(sl: Jar):
    placed, conf = {}, {}
    pre = "data/still_life/worldgen/"
    for n in sl.names(prefix=pre + "placed_feature/", suffix=".json"):
        placed[SL + n[len(pre + "placed_feature/"):-5]] = sl.read_json(n)
    for n in sl.names(prefix=pre + "configured_feature/", suffix=".json"):
        conf[SL + n[len(pre + "configured_feature/"):-5]] = sl.read_json(n)
    return placed, conf


def trunk_names(conf: dict) -> dict:
    out = {}
    for cid, j in conf.items():
        m = TREE_ID.match(cid)
        if not m or m.group(1).startswith("fallen/"):
            continue
        names = set()
        for tc in tree_configs(j):
            names |= collect_state_names(tc.get("trunk_provider", {}))
        out[m.group(1)] = names
    return out


def _reach(node_id, placed, conf, memo, stack=()):
    """Tree file names reachable from a placed/configured feature id."""
    if node_id in memo:
        return memo[node_id]
    m = TREE_ID.match(node_id)
    if m and node_id in conf:
        memo[node_id] = frozenset({m.group(1)})
        return memo[node_id]
    if node_id in stack:
        return frozenset()
    found = set()
    for table in (placed, conf):
        if node_id in table:
            _collect(table[node_id], placed, conf, memo, stack + (node_id,), found)
    memo[node_id] = frozenset(found)
    return memo[node_id]


def _collect(node, placed, conf, memo, stack, out):
    if isinstance(node, str):
        if node in placed or node in conf:
            out |= _reach(node, placed, conf, memo, stack)
    elif isinstance(node, dict):
        for v in node.values():
            _collect(v, placed, conf, memo, stack, out)
    elif isinstance(node, list):
        for v in node:
            _collect(v, placed, conf, memo, stack, out)


def plan_fallen(sl: Jar, mapping: dict, cfgs: dict[str, FileCfg], report: BlockReport | None) -> FallenPlan:
    fcfg = mapping.get("fallen", {})
    plan = FallenPlan(decisions=[])
    if not fcfg.get("enabled", True):
        return plan
    exclude = set(fcfg.get("exclude_species", []))
    placed, conf = _read_tables(sl)
    trunks = trunk_names(conf)
    mapped = {f: c for f, c in cfgs.items() if not c.replace_with and c.species not in exclude}
    species_log = {}
    for c in mapped.values():
        species_log.setdefault(c.species, c.log)
    memo: dict = {}

    biome_names = sorted(n for n in sl.names(prefix="data/still_life/worldgen/biome/", suffix=".json"))
    for bn in biome_names:
        biome = SL + bn[len("data/still_life/worldgen/biome/"):-5]
        bj = sl.read_json(bn)
        trees_here, direct = set(), []
        for step, feats in enumerate(bj.get("features", [])):
            for ft in feats:
                if not isinstance(ft, str):
                    continue
                reached = _reach(ft, placed, conf, memo)
                for t in reached:
                    if not t.startswith("fallen/"):
                        trees_here.add(t)
                pj = placed.get(ft)
                if pj and isinstance(pj.get("feature"), str):
                    m = TREE_ID.match(pj["feature"])
                    if m and m.group(1).startswith("fallen/"):
                        direct.append((step, ft, m.group(1)))
                    elif any(t.startswith("fallen/") for t in reached):
                        plan.unhandled.append((biome, ft))
                elif any(t.startswith("fallen/") for t in reached):
                    plan.unhandled.append((biome, ft))
        for step, ft, fname in direct:
            fj = conf[SL + "cf_foliage/trees/" + fname]
            tn = collect_state_names(fj["config"].get("trunk_provider", {}))
            x = sorted(tn)[0] if tn else ""
            users = sorted(t for t in trees_here if x in trunks.get(t, ()))
            d = Decision(biome, ft, step, fname, x, users)
            if not users:
                d.reason = "no tree in this biome uses that bark block"
            else:
                unreplaced = [t for t in users if t not in mapped]
                if unreplaced:
                    d.reason = "also used by unreplaced trees: " + ", ".join(unreplaced)
                else:
                    d.species = sorted({mapped[t].species for t in users})
            plan.decisions.append(d)

    # ---- build the generated features
    groups: "OrderedDict[tuple, list]" = OrderedDict()
    for d in plan.decisions:
        if d.species:
            groups.setdefault((d.placed_id, tuple(d.species), d.step, d.fallen), []).append(d.biome)

    def validate(block):
        if report is not None and not report.has(block):
            raise SystemExit(f"fallen: target block {block} is not in the registry report")
        return report.properties(block) if report is not None else {"axis": ["x", "y", "z"]}

    for (placed_id, species, step, fname), biomes in groups.items():
        base_f = fname.split("/", 1)[1]
        base_p = placed_id.split("/")[-1]
        sp_key = "__".join(species)
        for sp in species:
            rel = f"fallen/{base_f}/{sp}"
            if rel not in plan.configured:
                cj = copy.deepcopy(conf[SL + "cf_foliage/trees/" + fname])
                log = species_log[sp]
                props = validate(log)
                state = {"Name": log}
                if "axis" in props:
                    state["Properties"] = {"axis": "y"}
                cj["config"]["trunk_provider"] = {"type": "minecraft:simple_state_provider", "state": state}
                plan.configured[rel] = cj
        if len(species) == 1:
            cid = f"{PACK_NAMESPACE}:fallen/{base_f}/{species[0]}"
        else:
            rel = f"fallen/{base_f}/{sp_key}"
            if rel not in plan.configured:
                plan.configured[rel] = {"type": "minecraft:simple_random_selector", "config": {"features": [
                    {"feature": f"{PACK_NAMESPACE}:fallen/{base_f}/{sp}", "placement": []} for sp in species]}}
            cid = f"{PACK_NAMESPACE}:{rel}"
        prel = f"fallen/{base_p}/{sp_key}"
        pj = copy.deepcopy(placed[placed_id])
        pj["feature"] = cid
        plan.placed[prel] = pj
        tag = hashlib.sha1(",".join(sorted(biomes)).encode()).hexdigest()[:6]
        name = f"fallen/{base_p}__{sp_key}__{tag}"
        steps = [STEP_NAMES[step]]
        plan.modifiers[name + "_remove"] = OrderedDict(type="neoforge:remove_features", biomes=sorted(biomes), features=[placed_id], steps=steps)
        plan.modifiers[name + "_add"] = OrderedDict(type="neoforge:add_features", biomes=sorted(biomes), features=[f"{PACK_NAMESPACE}:{prel}"], step=STEP_NAMES[step])
    return plan
