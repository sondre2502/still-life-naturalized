"""Extras (0.10.0): riverbank plants and trees placed by distance to water, and fallen poplar logs.

Still Life's river banks are mostly bare dirt and gravel. These features add to the river biomes only, and only where the water is at a
given distance: bank plants (sedge, with stands of cattails and tall sedge) within a few blocks of the water and in the shallow water at
the edge, Nature's Spirit's river flowers further back, and now and then a willow, black poplar or balsam poplar (Still Life shapes, see
tools/mapping.json). Plants choose their block from a smooth noise, so each kind grows in its own drifts, and how many patches a chunk gets
follows a large-scale noise, so some stretches of river are lush and others nearly bare. Config: tools/extras.json.
"""
from __future__ import annotations

import hashlib
from collections import OrderedDict
from dataclasses import dataclass, field

from common import PACK_NAMESPACE, BlockReport, Jar

STEP = "vegetal_decoration"


@dataclass
class ExtrasPlan:
    files: "OrderedDict[str, dict]" = field(default_factory=OrderedDict)   # path under data/ -> json
    rows: list = field(default_factory=list)                                # (id, biomes, count/rarity, why)


def _seed(name: str) -> int:
    return int(hashlib.sha1(name.encode()).hexdigest()[:8], 16)


def _ring(lo: int, hi: int, drops=(0, -1)):
    """Offsets at sideways distance lo..hi (axis and diagonal points), at the given heights relative to the plant."""
    out = []
    for d in range(lo, hi + 1):
        for dx, dz in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (d, -d), (-d, d), (-d, -d)):
            for dy in drops:
                out.append([dx, dy, dz])
    return out


# banks rise away from the water: a plant a few blocks back may stand up to three blocks above the water surface
WATER_DROPS = (0, -1, -2, -3)


def water_near(lo: int, hi: int) -> dict:
    """Water at distance lo..hi (up to three blocks below), and (lo > 1) none closer."""
    near = OrderedDict(type="minecraft:any_of", predicates=[
        OrderedDict(type="minecraft:matching_fluids", fluids="minecraft:water", offset=o) for o in _ring(lo, hi, WATER_DROPS)])
    if lo <= 1:
        return near
    closer = OrderedDict(type="minecraft:any_of", predicates=[
        OrderedDict(type="minecraft:matching_fluids", fluids="minecraft:water", offset=o) for o in _ring(1, lo - 1, WATER_DROPS)])
    return OrderedDict(type="minecraft:all_of", predicates=[near, OrderedDict(type="minecraft:not", predicate=closer)])


def _state(name: str, report: BlockReport | None, wet: bool = False) -> dict:
    if report is not None and not report.has(name):
        raise SystemExit(f"extras: {name} is not a registered block")
    props = report.properties(name) if report is not None else {}
    st = OrderedDict(Name=name)
    p = OrderedDict()
    if "half" in props:
        p["half"] = "lower"
    if "waterlogged" in props:
        p["waterlogged"] = "true" if wet else "false"
    elif wet:
        raise SystemExit(f"extras: {name} cannot stand in water")
    if p:
        st["Properties"] = p
    return st


def land_near(lo: int, hi: int) -> dict:
    """A solid block (the bank) at sideways distance lo..hi, level with the water or one above."""
    return OrderedDict(type="minecraft:any_of", predicates=[
        OrderedDict(type="minecraft:solid", offset=[dx, dy + 1, dz]) for dx, dy, dz in _ring(lo, hi)])


def _patch(provider: dict, cfg: dict, where: dict | None = None) -> dict:
    if where is None:
        lo, hi = cfg["water"]
        where = OrderedDict(type="minecraft:all_of", predicates=[
            OrderedDict(type="minecraft:matching_blocks", blocks="minecraft:air"), water_near(lo, hi)])
    return OrderedDict(type="minecraft:random_patch", config=OrderedDict(
        tries=cfg["tries"], xz_spread=cfg["xz_spread"], y_spread=cfg["y_spread"],
        feature=OrderedDict(feature=OrderedDict(type="minecraft:simple_block", config=OrderedDict(to_place=provider)),
                            placement=[OrderedDict(type="minecraft:block_predicate_filter", predicate=where)])))


def _shallow(cfg: dict) -> dict:
    """Water one block deep (ground right under it, air above) with the bank within reach."""
    lo, hi = cfg["land"]
    return OrderedDict(type="minecraft:all_of", predicates=[
        OrderedDict(type="minecraft:matching_fluids", fluids="minecraft:water"),
        OrderedDict(type="minecraft:matching_blocks", blocks="minecraft:air", offset=[0, 1, 0]),
        OrderedDict(type="minecraft:solid", offset=[0, -1, 0]),
        land_near(lo, hi)])


def _placed(feature: str, count=None, rarity=None, extra=None, density=None) -> dict:
    pl = []
    if rarity:
        pl.append(OrderedDict(type="minecraft:rarity_filter", chance=rarity))
    if density:          # [few, many]: patches per chunk follow the large-scale biome noise, so stretches differ
        pl.append(OrderedDict(type="minecraft:noise_threshold_count", noise_level=0.0, below_noise=density[0], above_noise=density[1]))
    if count:
        pl.append(OrderedDict(type="minecraft:count", count=count))
    pl += [OrderedDict(type="minecraft:in_square"), OrderedDict(type="minecraft:heightmap", heightmap="MOTION_BLOCKING_NO_LEAVES")]
    pl += extra or []
    pl.append(OrderedDict(type="minecraft:biome"))
    return OrderedDict(feature=feature, placement=pl)


def plan_extras(sl: Jar, cfg: dict, report: BlockReport | None, known_features: set) -> ExtrasPlan:
    plan = ExtrasPlan()
    if not cfg.get("enabled", True):
        return plan
    ns = PACK_NAMESPACE
    sl_biomes = {n[len("data/still_life/worldgen/biome/"):-5] for n in sl.names(prefix="data/still_life/worldgen/biome/", suffix=".json")}
    sets = {}
    for k, v in cfg["biome_sets"].items():
        missing = [b for b in v if b not in sl_biomes]
        if missing:
            raise SystemExit(f"extras.json biome set {k}: not Still Life biomes: {missing}")
        sets[k] = v

    def add(fid: str, cf: dict | None, pf: dict, set_names: list, what: str, why: str):
        if cf is not None:
            plan.files[f"{ns}/worldgen/configured_feature/extras/{fid}.json"] = cf
        plan.files[f"{ns}/worldgen/placed_feature/extras/{fid}.json"] = pf
        biomes = sorted({f"still_life:{b}" for s in set_names for b in sets[s]})
        plan.files[f"{ns}/neoforge/biome_modifier/extras/{fid}.json"] = OrderedDict(
            type="neoforge:add_features", biomes=biomes, features=[f"{ns}:extras/{fid}"], step=STEP)
        plan.rows.append((fid, biomes, what, why))

    rp = cfg["reed_patch"]
    wp = cfg["reed_water_patch"]

    def reeds(wet: bool):
        st = lambda n: _state(n, report, wet)
        low = [st("natures_spirit:sedge_grass")] * 4 + [st("natures_spirit:tall_sedge_grass")]
        high = [st("natures_spirit:cattail")] * 3 + [st("natures_spirit:tall_sedge_grass")] * 2 + [st("natures_spirit:sedge_grass")]
        return low, high

    for e in cfg["reed_edge"]:
        for wet, pcfg, suffix in ((False, rp, ""), (True, wp, "_water")):
            low, high = reeds(wet)
            prov = OrderedDict(type="minecraft:noise_threshold_provider", seed=_seed(e["id"]),
                               noise=OrderedDict(firstOctave=0, amplitudes=[1.0]), scale=pcfg["scale"], threshold=pcfg["threshold"],
                               high_chance=pcfg["high_chance"], default_state=low[0], low_states=low, high_states=high)
            dens = e["density"] if not wet else [d // 2 for d in e["density"]]
            add(e["id"] + suffix, _patch(prov, pcfg, _shallow(pcfg) if wet else None),
                _placed(f"{ns}:extras/{e['id']}{suffix}", density=dens), e["sets"], f"{dens[0]}-{dens[1]} per chunk",
                e["why"] + (" (in the shallow water at the edge)" if wet else " (on the bank)"))

    fp = cfg["flower_patch"]
    for e in cfg["bank_flowers"]:
        prov = OrderedDict(type="minecraft:noise_provider", seed=_seed(e["id"]), noise=OrderedDict(firstOctave=0, amplitudes=[1.0]),
                           scale=fp["scale"], states=[_state(s, report) for s in e["states"]])
        add(e["id"], _patch(prov, fp), _placed(f"{ns}:extras/{e['id']}", density=e["density"]), e["sets"],
            f"{e['density'][0]}-{e['density'][1]} per chunk", e["why"])

    lo, hi = cfg["tree_water"]
    for e in cfg["bank_trees"]:
        for t in e["trees"]:
            if t not in known_features:
                raise SystemExit(f"extras.json {e['id']}: tree feature {t} does not exist")
        cf = OrderedDict(type="minecraft:simple_random_selector", config=OrderedDict(
            features=[OrderedDict(feature=t, placement=[]) for t in e["trees"]]))
        checks = [OrderedDict(type="minecraft:block_predicate_filter", predicate=OrderedDict(type="minecraft:all_of", predicates=[
            OrderedDict(type="minecraft:would_survive", state=OrderedDict(Name="minecraft:oak_sapling", Properties=OrderedDict(stage="0"))),
            water_near(lo, hi)]))]
        add(e["id"], cf, _placed(f"{ns}:extras/{e['id']}", count=e["count"], extra=checks), e["sets"], f"{e['count']} tries per chunk", e["why"])

    for e in cfg.get("fallen_poplar", []):
        # on dry, plantable ground only (without it the log also lands on the water surface)
        checks = [OrderedDict(type="minecraft:would_survive", state=OrderedDict(Name="minecraft:oak_sapling", Properties=OrderedDict(stage="0")))]
        if "water" in e:
            checks.append(water_near(*e["water"]))
        extra = [OrderedDict(type="minecraft:block_predicate_filter", predicate=OrderedDict(type="minecraft:all_of", predicates=checks))]
        add(e["id"], None, _placed("minecraft:fallen_poplar_tree", rarity=e["rarity"], extra=extra), e["sets"], f"1 in {e['rarity']} chunks",
            e["why"])
    return plan
