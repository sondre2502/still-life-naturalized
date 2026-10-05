"""Geology stage: replace Still Life's terracotta rock with Nature's Spirit stone, in place.

Still Life paints its sedimentary strata (and one kind of light pluton) with terracotta through its surface rule, and a handful of features
(cliff painting, boulders, slope patches ...) either continue or test for that rock. This module rewrites exactly those places:

  * noise_settings/overworld.json: Still Life's own surface rule, with the terracotta strata swapped for per-biome-class palettes
    (travertine, chert, kaolin ...) over the same noise regions and heights, plus rare steep chalk cliffs in temperate biomes;
  * the Still Life configured features that mention terracotta: blocks that are *placed* are mapped to a Nature's Spirit analogue, block lists
    that merely *test for* terracotta get the Nature's Spirit blocks appended, and the cliff-painting rules continue the new rock;
  * the carver tags, so caves and ravines cut through the new blocks like they did through terracotta.

Nothing is added on top of the terrain. Everything is derived from the Still Life jar at generation time and the generator fails loudly if
Still Life's rule no longer has the shape this expects.
"""
from __future__ import annotations

import copy
import re
from collections import OrderedDict
from dataclasses import dataclass, field

from common import BlockReport, Jar

NOISE_SETTINGS = "data/minecraft/worldgen/noise_settings/overworld.json"
SL_CF = "data/still_life/worldgen/configured_feature/"
SL_BIOME_DIR = "data/still_life/worldgen/biome/"
CARVER_TAGS = ("data/minecraft/tags/block/overworld_carver_replaceables.json",
               "data/minecraft/tags/block/overworld_carver_entrance_replaceables.json")
HI = 0.1  # Still Life's own upper threshold of the terracotta region


def is_terracotta(name) -> bool:
    return isinstance(name, str) and name.startswith("minecraft:") and name.endswith("terracotta") and "glazed" not in name


# ---------------------------------------------------------------- rule builders (same JSON shapes Still Life uses)

def _seq(items):
    return OrderedDict(type="minecraft:sequence", sequence=list(items))


def _cond(if_true, then_run):
    return OrderedDict(type="minecraft:condition", if_true=if_true, then_run=then_run)


def _block(name):
    return OrderedDict(type="minecraft:block", result_state=OrderedDict(Name=name))


def _noise(noise, lo, hi):
    return OrderedDict(type="minecraft:noise_threshold", max_threshold=hi, min_threshold=lo, noise=noise)


def _biome(ids):
    return OrderedDict(type="minecraft:biome", biome_is=list(ids))


def _walk(node, pred, out):
    if isinstance(node, dict):
        if pred(node):
            out.append(node)
        for v in node.values():
            _walk(v, pred, out)
    elif isinstance(node, list):
        for v in node:
            _walk(v, pred, out)
    return out


def _find(node, pred):
    return _walk(node, pred, [])


# ---------------------------------------------------------------- plan

@dataclass
class GeologyPlan:
    noise_settings: dict = field(default_factory=dict)
    features: "OrderedDict[str, dict]" = field(default_factory=OrderedDict)      # path under data/still_life/worldgen/configured_feature/ -> json
    tags: "OrderedDict[str, dict]" = field(default_factory=OrderedDict)          # full pack path (without data/) -> json
    extras: list = field(default_factory=list)                                   # every Nature's Spirit block the replacement can place
    class_biomes: "OrderedDict[str, list]" = field(default_factory=OrderedDict)  # palette -> still_life biome ids
    excluded_biomes: list = field(default_factory=list)                          # biomes the strata rule never applies to (caves)
    palettes: dict = field(default_factory=dict)
    bands: list = field(default_factory=list)                                    # (low, high) y of Still Life's six bands
    chalk_biomes: list = field(default_factory=list)
    chalk: dict = field(default_factory=dict)
    stats: dict = field(default_factory=dict)                                    # file -> {'lists': n, 'names': n, 'rules': n}
    unchanged_mentions: list = field(default_factory=list)                       # files with terracotta we deliberately did not touch


def expand_classes(cfg: dict, sl_biomes: list[str], excluded: set) -> "OrderedDict[str, list]":
    """palette -> sorted biome ids. Every pattern must match something; unmatched biomes use 'default'."""
    names = sorted(b for b in sl_biomes if b not in excluded)
    out: "OrderedDict[str, list]" = OrderedDict((p, []) for p in cfg["palettes"])
    taken: set = set()
    for cls in cfg["classes"]:
        for pat in cls["patterns"]:
            rx = re.compile(pat)
            hit = [b for b in names if rx.search(b)]
            if not hit:
                raise SystemExit(f"geology.json: class pattern {pat!r} ({cls['palette']}) matches no Still Life biome")
            for b in hit:
                if b not in taken:
                    taken.add(b)
                    out[cls["palette"]].append(b)
    out["default"] = [b for b in names if b not in taken]
    return OrderedDict((p, [f"still_life:{b}" for b in sorted(v)]) for p, v in out.items())


def _bands_node(zone_bands: dict, band_conds: list) -> dict:
    colors = zone_bands["colors"]
    if len(colors) not in (1, len(band_conds)):
        raise SystemExit(f"geology.json: bands need 1 or {len(band_conds)} colours, got {len(colors)}")
    items = []
    for i, (a, nb) in enumerate(band_conds):
        color = colors[0] if len(colors) == 1 else colors[i]
        items.append(_cond(copy.deepcopy(a), _cond(copy.deepcopy(nb), _block(color))))
    items.append(_block(zone_bands["base"]))
    return _seq(items)


def _palette_node(palette: dict, noise: str, band_conds: list) -> dict:
    items, lo = [], -10.0
    for z in palette["zones"]:
        body = _block(z["block"]) if "block" in z else _bands_node(z["bands"], band_conds)
        items.append(_cond(_noise(noise, lo, float(z["to"])), body))
        lo = float(z["to"])
    if abs(lo - HI) > 1e-9:
        raise SystemExit(f"geology.json: palette zones must end at {HI}, ends at {lo}")
    return _seq(items)


def _palette_blocks(palette: dict) -> list:
    out = []
    for z in palette["zones"]:
        if "block" in z:
            out.append(z["block"])
        else:
            out += [z["bands"]["base"]] + list(z["bands"]["colors"])
    return out


def transform_noise_settings(ns_json: dict, cfg: dict, sl_biomes: list[str], plan: GeologyPlan) -> dict:
    j = copy.deepcopy(ns_json)
    rule = j["surface_rule"]
    noise = cfg["sedimentary_noise"]

    # 1. the sedimentary terracotta region: noise_threshold(sedimentary, -10 .. 0.1)
    seds = _find(rule, lambda n: n.get("type") == "minecraft:condition"
                 and n.get("if_true", {}).get("type") == "minecraft:noise_threshold"
                 and n["if_true"].get("noise") == noise
                 and n["if_true"].get("min_threshold") == -10.0 and n["if_true"].get("max_threshold") == HI)
    if len(seds) != 1:
        raise SystemExit(f"Still Life surface rule changed: expected 1 sedimentary<{HI} node, found {len(seds)}")
    sed = seds[0]
    old = sed["then_run"]["sequence"]
    if not (len(old) >= 2 and old[-1].get("type") == "minecraft:block" and old[-1]["result_state"]["Name"] == "minecraft:terracotta"):
        raise SystemExit("Still Life surface rule changed: sedimentary region no longer ends in plain terracotta")
    band_conds = []
    for el in old[:-1]:
        try:
            a = el["if_true"]
            inner = el["then_run"]
            nb = inner["if_true"]
            assert a["type"] == "minecraft:y_above" and nb["type"] == "minecraft:not" and inner["then_run"]["result_state"]["Name"] == "minecraft:orange_terracotta"
        except (KeyError, AssertionError):
            raise SystemExit("Still Life surface rule changed: unexpected band structure in the sedimentary region")
        band_conds.append((a, nb))
    plan.bands = [(a["anchor"]["absolute"], nb["invert"]["anchor"]["absolute"]) for a, nb in band_conds]

    # 2. biome classes -> palettes
    excl = _find(rule, lambda n: n.get("type") == "minecraft:not" and n.get("invert", {}).get("type") == "minecraft:biome"
                 and any(b.endswith(":barren_caves") for b in n["invert"]["biome_is"]))
    excluded = set(excl[0]["invert"]["biome_is"]) if excl else set()
    plan.excluded_biomes = sorted(excluded)
    classes = expand_classes(cfg, [b.split(":", 1)[1] for b in sl_biomes], {b.split(":", 1)[1] for b in excluded})
    plan.class_biomes = classes
    branches = []
    for pal, ids in classes.items():
        if pal == "default" or not ids:
            continue
        branches.append(_cond(_biome(ids), _palette_node(cfg["palettes"][pal], noise, band_conds)))
    branches.append(_palette_node(cfg["palettes"]["default"], noise, band_conds))
    sed["then_run"] = _seq(branches)

    # 3. light-gray pluton and the buried-woods floor
    for old_name, key in (("minecraft:light_gray_terracotta", "light_gray_pluton"), ("minecraft:brown_terracotta", "buried_woods")):
        hits = _find(rule, lambda n, o=old_name: n.get("type") == "minecraft:block" and n["result_state"]["Name"] == o)
        if len(hits) != 1:
            raise SystemExit(f"Still Life surface rule changed: expected 1 {old_name} block, found {len(hits)}")
        hits[0]["result_state"]["Name"] = cfg[key]

    # 4. rare chalk cliffs, first in the geology sequence so they win over the regime beneath
    ch = cfg["chalk"]
    chalk_ids = []
    known = {b.split(":", 1)[1] for b in sl_biomes}
    for b in ch["biomes"]:
        if b not in known:
            raise SystemExit(f"geology.json: chalk biome {b!r} not in Still Life")
        chalk_ids.append(f"still_life:{b}")
    geo = _find(rule, lambda n: n.get("type") == "minecraft:condition" and n.get("if_true", {}).get("type") == "minecraft:stone_depth"
                and n["if_true"].get("offset") == 20 and n["if_true"].get("surface_type") == "floor")
    if len(geo) != 1 or geo[0]["then_run"].get("type") != "minecraft:sequence":
        raise SystemExit("Still Life surface rule changed: geology sequence (stone_depth 20) not found")
    inner = _block(ch["block"])
    inner = _cond(_noise(ch["noise"], float(ch["min"]), 10.0), inner)
    if ch.get("steep_only", False):
        # note: vanilla's `steep` (a 4-block height step within 2 blocks, in one direction only) almost never happens in Still Life's smooth terrain,
        # so it is off by default; `min_surface_y` is the cliff test that works
        inner = _cond(OrderedDict(type="minecraft:steep"), inner)
    if ch.get("min_surface_y") is not None:
        # the column's surface (block y + stone depth above) is at least this high: raised ground in a beach biome = a headland / cliff
        inner = _cond(OrderedDict(type="minecraft:y_above", add_stone_depth=True, anchor=OrderedDict(absolute=int(ch["min_surface_y"])),
                                  surface_depth_multiplier=0), inner)
    inner = _cond(_noise("still_life:intrusion", -10.0, float(ch["intrusion_max"])), inner)
    geo[0]["then_run"]["sequence"].insert(0, _cond(_biome(chalk_ids), inner))
    plan.chalk_biomes = chalk_ids
    plan.chalk = ch

    left = _find(j, lambda n: is_terracotta(n.get("Name")))
    if left:
        raise SystemExit(f"{len(left)} terracotta blocks remain in the surface rule after the rewrite")
    return j


# ---------------------------------------------------------------- features

def _pair_rule(r: dict) -> bool:
    try:
        b = r["if_true"]["blocks"]
        return isinstance(b, str) and is_terracotta(b) and r["then"]["state"]["Name"] == b
    except (KeyError, TypeError):
        return False


def transform_feature(name: str, src: dict, extras: list, tmap: dict) -> tuple[dict, dict]:
    out = copy.deepcopy(src)
    st = {"lists": 0, "names": 0, "rules": 0}

    def visit(node):
        if isinstance(node, dict):
            if "rules" in node and isinstance(node["rules"], list):
                pairs = [r for r in node["rules"] if _pair_rule(r)]
                if pairs:
                    template = [r for r in pairs if r["if_true"]["blocks"] == "minecraft:terracotta"]
                    if not template:
                        raise SystemExit(f"{name}: cliff rules without a plain terracotta template")
                    new = []
                    for blk in extras:
                        for r in template:
                            c = copy.deepcopy(r)
                            c["if_true"]["blocks"] = blk
                            c["then"]["state"]["Name"] = blk
                            new.append(c)
                    others = [r for r in node["rules"] if not _pair_rule(r)]
                    for r in others:
                        visit(r)
                    node["rules"] = node["rules"] + new
                    st["rules"] += len(new)
                    for k, v in node.items():
                        if k != "rules":
                            visit(v)
                    return
            if "blocks" in node:
                b = node["blocks"]
                lst = [b] if isinstance(b, str) else b
                if isinstance(lst, list) and any(is_terracotta(x) for x in lst):
                    node["blocks"] = list(lst) + [e for e in extras if e not in lst]
                    st["lists"] += 1
            nm = node.get("Name")
            if is_terracotta(nm):
                node["Name"] = tmap[nm]
                st["names"] += 1
            for v in node.values():
                visit(v)
        elif isinstance(node, list):
            for v in node:
                visit(v)

    visit(out)
    return out, st


def plan_geology(sl: Jar, cfg: dict, report: BlockReport | None) -> GeologyPlan:
    plan = GeologyPlan()
    tmap = {k: v for k, v in cfg["terracotta_map"].items() if not k.startswith("_")}
    sl_biomes = [f"still_life:{n[len(SL_BIOME_DIR):-5]}" for n in sl.names(prefix=SL_BIOME_DIR, suffix=".json")]

    blocks = set(tmap.values())
    for p in cfg["palettes"].values():
        blocks.update(_palette_blocks(p))
    blocks.update([cfg["light_gray_pluton"], cfg["buried_woods"], cfg["chalk"]["block"]])
    plan.extras = sorted(blocks)
    if report is not None:
        missing = [b for b in plan.extras if not report.has(b)]
        if missing:
            raise SystemExit("geology.json uses blocks that are not registered: " + ", ".join(missing))
    plan.palettes = cfg["palettes"]

    plan.noise_settings = transform_noise_settings(sl.read_json(NOISE_SETTINGS), cfg, sl_biomes, plan)

    for name in sl.names(prefix=SL_CF, suffix=".json"):
        if "terracotta" not in sl.read_text(name):
            continue
        rel = name[len(SL_CF):-5]
        out, st = transform_feature(rel, sl.read_json(name), plan.extras, tmap)
        if not any(st.values()):
            raise SystemExit(f"{rel}: mentions terracotta but nothing was transformed")
        plan.features[rel] = out
        plan.stats[rel] = st
    # carver tags: our blocks are rock and must be carvable like terracotta was
    for p in CARVER_TAGS:   # (the entrance tag comes from Lithosphere; tags merge, so listing it here is harmless without it)
        plan.tags[p[len("data/"):]] = OrderedDict(replace=False, values=list(plan.extras))
    # other Still Life data that names terracotta but is deliberately left alone (legacy preset)
    for name in sl.names(prefix="data/", suffix=".json"):
        if name.startswith(SL_CF) or name == NOISE_SETTINGS or name in CARVER_TAGS:
            continue
        if "terracotta" in sl.read_text(name):
            plan.unchanged_mentions.append(name)
    return plan
