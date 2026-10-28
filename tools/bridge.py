"""Heights for the Still Life x FTF bridge (2.1+): Still Life's files give heights for Lithosphere's terrain. The bridge resolves them in each
FreeTerraForged world through its measured height curve (world height, vertical scale and sea level of the world's preset) when they use its
datapack types, which take the same fields as the vanilla ones:

  stilllife_ftf_bridge:y_above       surface rule condition, replaces minecraft:y_above with an absolute anchor
  stilllife_ftf_bridge:height_range  placement, replaces minecraft:height_range with a uniform height and an absolute anchor;
                                     keep_density for ranges that span the underground (y <= 20 up to y >= 150)

Editions with "bridge_heights": true in tools/editions.json write their Still Life-derived heights this way instead of baking in one preset's
numbers. Already converted input (a Still Life jar prepared by the bridge's tools/patch_still_life.py) passes through unchanged.
"""
from __future__ import annotations

from collections import OrderedDict
from pathlib import Path

from common import dump_json, loads_lenient, write_text

Y_ABOVE = "stilllife_ftf_bridge:y_above"
HEIGHT_RANGE = "stilllife_ftf_bridge:height_range"
MIN_Y = -64  # 1.21 overworld bottom; only used to classify ranges given as above_bottom


def is_y_above(node: dict) -> bool:
    return node.get("type") in ("minecraft:y_above", Y_ABOVE)


def y_above(anchor_y: int, add_stone_depth: bool, multiplier: int, bridge: bool) -> OrderedDict:
    return OrderedDict(type=Y_ABOVE if bridge else "minecraft:y_above", add_stone_depth=add_stone_depth,
                       anchor=OrderedDict(absolute=anchor_y), surface_depth_multiplier=multiplier)


def convert_surface_rule(rule) -> int:
    """minecraft:y_above with an absolute anchor -> stilllife_ftf_bridge:y_above, in place. Returns how many the rule now has (converted here
    or already converted in the input)."""
    n = 0
    stack = [rule]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            if o.get("type") == "minecraft:y_above" and "absolute" in o.get("anchor", {}):
                o["type"] = Y_ABOVE
            if o.get("type") == Y_ABOVE:
                n += 1
            stack.extend(o.values())
        elif isinstance(o, list):
            stack.extend(o)
    return n


def _anchor_y(a: dict):
    if "absolute" in a:
        return a["absolute"]
    if "above_bottom" in a:
        return MIN_Y + a["above_bottom"]
    return None  # below_top: relative to the world top already


def convert_placement(pf: dict) -> int:
    """minecraft:height_range (uniform, at least one absolute anchor) -> stilllife_ftf_bridge:height_range, in place."""
    n = 0
    pl = pf.get("placement", [])
    for i, p in enumerate(pl):
        if not isinstance(p, dict) or p.get("type") != "minecraft:height_range":
            continue
        h = p.get("height")
        if not isinstance(h, dict) or h.get("type") != "minecraft:uniform":
            continue
        lo, hi = h["min_inclusive"], h["max_inclusive"]
        if "absolute" not in lo and "absolute" not in hi:
            continue
        q = OrderedDict(type=HEIGHT_RANGE, min_inclusive=lo, max_inclusive=hi)
        ylo, yhi = _anchor_y(lo), _anchor_y(hi)
        if ylo is not None and yhi is not None and ylo <= 20 and yhi >= 150:
            q["keep_density"] = True
        pl[i] = q
        n += 1
    return n


def convert_placed_features(root: Path) -> tuple[int, int]:
    """Converts every generated placed feature under root. Returns (files changed, placements converted)."""
    files = placements = 0
    for p in sorted(root.glob("**/worldgen/placed_feature/**/*.json")):
        j = loads_lenient(p.read_text(encoding="utf-8"))
        k = convert_placement(j) if isinstance(j, dict) else 0
        if k:
            write_text(p, dump_json(j))
            files += 1
            placements += k
    return files, placements
