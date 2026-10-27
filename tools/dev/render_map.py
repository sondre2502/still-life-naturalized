#!/usr/bin/env python3
"""Render a generated area to PNG straight from the region files (no Minecraft, no image library). Test tooling.

    python tools/dev/render_map.py WORLD X1 Z1 X2 Z2 OUT.png [--scale N] [--highlight substr,substr] [--no-trees]
    python tools/dev/render_map.py WORLD X1 Z1 X2 Z2 OUT.png --side Z [--y1 Y --y2 Y]

Top view: the highest non-air block of every column, coloured by an approximate block colour and shaded by slope (light from the
north-west), so terrain, rock zones, soil patches and plant clumps show the way they are distributed. --highlight paints matching blocks in
bright marker colours (and enlarges them) to make sparse plants visible; --no-trees looks through logs and leaves to the ground.
Side view (--side Z): the vertical slice at block z = Z from X1 to X2, the way a cliff face looks from the south.
Colours are rough stand-ins for the textures: this shows placement, not what the game will look like up close.
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anvil_census import chunks_of, unpack  # noqa: E402

AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
COLORS = {
    "grass_block": (110, 150, 70), "dirt": (134, 96, 67), "coarse_dirt": (119, 85, 59), "rooted_dirt": (144, 103, 76), "podzol": (91, 63, 25),
    "mud": (60, 57, 61), "packed_mud": (142, 106, 80), "sand": (219, 207, 163), "red_sand": (190, 102, 33), "gravel": (131, 127, 126),
    "stone": (125, 125, 125), "andesite": (136, 136, 137), "granite": (149, 103, 86), "diorite": (188, 188, 189), "deepslate": (80, 80, 82),
    "tuff": (108, 109, 102), "calcite": (223, 224, 220), "snow": (249, 254, 254), "snow_block": (249, 254, 254), "powder_snow": (248, 253, 253),
    "ice": (145, 183, 253), "packed_ice": (141, 180, 250), "water": (63, 118, 228), "lava": (207, 92, 20), "clay": (160, 166, 179),
    "moss_block": (89, 109, 45), "moss_carpet": (89, 109, 45), "sandstone": (216, 203, 155), "red_sandstone": (186, 99, 29),
    "terracotta": (152, 94, 67), "short_grass": (98, 140, 60), "tall_grass": (92, 133, 56), "fern": (82, 120, 50), "large_fern": (80, 118, 48),
    "bush": (85, 120, 52), "leaf_litter": (150, 110, 60), "dead_bush": (107, 79, 40), "cactus": (88, 130, 44),
    "kaolin": (196, 128, 96), "orange_kaolin": (196, 110, 52), "white_kaolin": (222, 210, 196), "light_gray_kaolin": (168, 158, 150),
    "gray_kaolin": (110, 104, 100), "yellow_kaolin": (214, 170, 72), "brown_kaolin": (120, 84, 60), "red_kaolin": (168, 72, 56),
    "chert": (140, 110, 90), "travertine": (196, 186, 160), "white_chalk": (236, 236, 228), "sandy_soil": (192, 160, 112),
    "lavender": (150, 120, 200), "rose_bush": (190, 40, 50), "purple_heather": (150, 80, 160), "red_heather": (170, 50, 70),
    "white_heather": (230, 225, 230), "azure_bluet": (200, 215, 240), "foxglove": (200, 110, 180), "peony": (230, 170, 220),
    "bluebell": (80, 110, 220), "lily_of_the_valley": (240, 240, 240), "red_bearberries": (180, 40, 40), "purple_bearberries": (110, 50, 120),
    "green_bearberries": (90, 140, 70), "sweet_berry_bush": (60, 100, 50), "frigid_grass": (150, 180, 180), "oat_grass": (200, 180, 100),
    "tall_oat_grass": (200, 180, 100), "scorched_grass": (180, 150, 80), "tall_scorched_grass": (180, 150, 80), "lush_fern": (70, 130, 50),
    "large_lush_fern": (70, 130, 50), "basalt": (78, 78, 84), "smooth_basalt": (72, 72, 78), "blackstone": (42, 36, 41),
    "obsidian": (20, 18, 30), "magma_block": (142, 63, 31), "cobblestone": (122, 122, 122), "mossy_cobblestone": (110, 118, 94),
}
MARKERS = [(255, 0, 255), (0, 255, 255), (255, 255, 0), (255, 80, 0), (0, 255, 0), (255, 0, 0), (0, 120, 255), (255, 255, 255)]


def color_of(name: str):
    short = name.split(":", 1)[1]
    if short in COLORS:
        return COLORS[short]
    if short.endswith("_leaves"):
        return (54, 92, 40)
    if short.endswith(("_log", "_wood")):
        return (92, 70, 44)
    if "succulent" in short:
        return (120, 160, 120)
    h = zlib.crc32(short.encode())
    return (90 + h % 100, 90 + (h >> 8) % 100, 90 + (h >> 16) % 100)


def load(world: Path, x1, z1, x2, z2):
    """(x, z) -> list of (y, name) top to bottom for every column in the box (only sections that have blocks)."""
    cols = {}
    want = {(cx, cz) for cx in range(x1 >> 4, (x2 >> 4) + 1) for cz in range(z1 >> 4, (z2 >> 4) + 1)}
    regions = {(cx >> 5, cz >> 5) for cx, cz in want}
    for rx, rz in regions:
        f = world / "region" / f"r.{rx}.{rz}.mca"
        if not f.exists():
            continue
        for c in chunks_of(f):
            cx, cz = c.get("xPos"), c.get("zPos")
            if (cx, cz) not in want:
                continue
            for s in sorted(c.get("sections", []), key=lambda s: -s.get("Y", 0)):
                bs = s.get("block_states", {})
                pal = bs.get("palette", [])
                if not pal or all(p["Name"] in AIR for p in pal):
                    continue
                idx = [0] * 4096 if len(pal) == 1 else unpack(bs.get("data", []), max(4, (len(pal) - 1).bit_length()), 4096)
                sy = s["Y"] * 16
                for i, v in enumerate(idx):
                    name = pal[v]["Name"]
                    if name in AIR:
                        continue
                    y, zz, xx = i >> 8, (i >> 4) & 15, i & 15
                    cols.setdefault((cx * 16 + xx, cz * 16 + zz), []).append((sy + y, name))
    for k in cols:
        cols[k].sort(key=lambda t: -t[0])
    return cols


def write_png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    a = sys.argv[1:]
    world, x1, z1, x2, z2, out = Path(a[0]), int(a[1]), int(a[2]), int(a[3]), int(a[4]), a[5]
    scale = int(a[a.index("--scale") + 1]) if "--scale" in a else 2
    hl = a[a.index("--highlight") + 1].split(",") if "--highlight" in a else []
    no_trees = "--no-trees" in a
    cols = load(world, min(x1, x2), min(z1, z2), max(x1, x2), max(z1, z2))
    if "--side" in a:
        zs = int(a[a.index("--side") + 1])
        ys = [y for (x, z), col in cols.items() if z == zs for y, _ in col]
        y1 = int(a[a.index("--y1") + 1]) if "--y1" in a else min(ys)
        y2 = int(a[a.index("--y2") + 1]) if "--y2" in a else max(ys)
        w, h = (x2 - x1 + 1), (y2 - y1 + 1)
        img = [[(160, 200, 240)] * w for _ in range(h)]
        for x in range(x1, x2 + 1):
            for y, name in cols.get((x, zs), []):
                if y1 <= y <= y2:
                    img[y2 - y][x - x1] = color_of(name)
    else:
        w, h = (x2 - x1 + 1), (z2 - z1 + 1)
        top = {}
        for (x, z), col in cols.items():
            for y, name in col:
                short = name.split(":", 1)[1]
                if no_trees and (short.endswith(("_leaves", "_log", "_wood", "_branch")) or "vine" in short or "polypore" in short or short == "coconut"):
                    continue
                top[(x, z)] = (y, name)
                break
        img = []
        for z in range(z1, z2 + 1):
            row = []
            for x in range(x1, x2 + 1):
                if (x, z) not in top:
                    row.append((0, 0, 0))
                    continue
                y, name = top[(x, z)]
                c = color_of(name)
                yn = top.get((x - 1, z - 1), (y, None))[0]
                f = max(0.6, min(1.35, 1 + (y - yn) * 0.12))
                row.append(tuple(min(255, int(v * f)) for v in c))
            img.append(row)
        for i, sub in enumerate(hl):
            mc = MARKERS[i % len(MARKERS)]
            for (x, z), (y, name) in top.items():
                if sub in name:
                    for dz in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if 0 <= z - z1 + dz < h and 0 <= x - x1 + dx < w and (dx == 0 or dz == 0):
                                img[z - z1 + dz][x - x1 + dx] = mc
    rows = []
    for r in img:
        line = []
        for c in r:
            line += list(c) * scale
        rows += [line] * scale
    write_png(out, w * scale, h * scale, rows)
    print(f"wrote {out} ({w * scale}x{h * scale}); legend: " + ", ".join(f"{s}={MARKERS[i % len(MARKERS)]}" for i, s in enumerate(hl)))


if __name__ == "__main__":
    main()
