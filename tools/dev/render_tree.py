#!/usr/bin/env python3
"""Textured side view of a box of the dev world (trees placed with /place), as Minecraft's own textures in a flat elevation. Test tooling.

    python tools/dev/render_tree.py WORLD X1 Y1 Z1 X2 Y2 Z2 OUT.png [--season summer] [--edition ftf] [--scale 1]

Looks north (from +z towards -z): every pixel walks back through the box until it hits an opaque texture pixel, so cut-out leaves show
the branches behind them. Textures come from this mod's generated season textures (Ecliptic Seasons, including entries that are switched
off in tools/seasons.json, for previews), Nature's Spirit, VanillaBackport and the vanilla client jar. Biome-tinted leaves and grass get a
fixed foliage colour per season (a rough stand-in for Ecliptic Seasons' colour maps). No lighting, no ambient occlusion: this is for
judging colours and shapes side by side, not a screenshot.
"""
from __future__ import annotations

import copy
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
from anvil_census import chunks_of, unpack  # noqa: E402
from render_map import color_of  # noqa: E402
import pngio  # noqa: E402
import seasons  # noqa: E402
from common import Jar, edition_paths  # noqa: E402

AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
CLIENT = Path.home() / ".gradle/caches/neoformruntime/artifacts/minecraft_1.21.1_client.jar"
FOLIAGE = {"spring": (0x86, 0xC4, 0x3F), "summer": (0x59, 0xAE, 0x30), "autumn": (0xC2, 0x8C, 0x2E), "winter": (0x8A, 0x7A, 0x52)}
GRASS = {"spring": (0x8C, 0xC4, 0x50), "summer": (0x79, 0xC0, 0x5A), "autumn": (0xB8, 0xA8, 0x50), "winter": (0x9A, 0x92, 0x6A)}
TINTED_LEAVES = {"minecraft:oak_leaves", "minecraft:jungle_leaves", "minecraft:acacia_leaves", "minecraft:dark_oak_leaves",
                 "minecraft:mangrove_leaves", "minecraft:vine", "natures_spirit:aspen_leaves", "natures_spirit:larch_leaves",
                 "natures_spirit:mahogany_leaves", "natures_spirit:sugi_leaves"}
FIXED_TINT = {"minecraft:birch_leaves": (0x80, 0xA7, 0x55), "minecraft:spruce_leaves": (0x61, 0x99, 0x61)}
TINTED_PLANTS = {"minecraft:short_grass", "minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern", "minecraft:bush"}


def load_blocks(world: Path, x1, y1, z1, x2, y2, z2):
    out = {}
    want = {(cx, cz) for cx in range(x1 >> 4, (x2 >> 4) + 1) for cz in range(z1 >> 4, (z2 >> 4) + 1)}
    for rx, rz in {(cx >> 5, cz >> 5) for cx, cz in want}:
        f = world / "region" / f"r.{rx}.{rz}.mca"
        if not f.exists():
            continue
        for c in chunks_of(f):
            cx, cz = c.get("xPos"), c.get("zPos")
            if (cx, cz) not in want:
                continue
            for s in c.get("sections", []):
                sy = s.get("Y", 0) * 16
                if sy + 15 < y1 or sy > y2:
                    continue
                bs = s.get("block_states", {})
                pal = bs.get("palette", [])
                if not pal or all(p["Name"] in AIR for p in pal):
                    continue
                idx = [0] * 4096 if len(pal) == 1 else unpack(bs.get("data", []), max(4, (len(pal) - 1).bit_length()), 4096)
                for i, v in enumerate(idx):
                    p = pal[v]
                    if p["Name"] in AIR:
                        continue
                    x, y, z = cx * 16 + (i & 15), sy + (i >> 8), cz * 16 + ((i >> 4) & 15)
                    if x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2:
                        out[(x, y, z)] = (p["Name"], p.get("Properties", {}))
    return out


class Textures:
    def __init__(self, edition: str, season: str):
        paths = edition_paths(edition)
        self.season = season
        self.jars = [zipfile.ZipFile(paths["ns"]), zipfile.ZipFile(paths["vanillabackport"]), zipfile.ZipFile(CLIENT)]
        self.cache = {}
        # season textures: every entry of tools/seasons.json, the switched-off ones too (previews of candidates)
        cfg = json.loads((ROOT / "tools/seasons.json").read_text(encoding="utf-8"))
        cfg = copy.deepcopy(cfg)
        for e in cfg["textures"]:
            e.pop("enabled", None)
        plan = seasons.plan_seasons(cfg, {"natures_spirit": Jar(paths["ns"]), "vanillabackport": Jar(paths["vanillabackport"])})
        self.season_files = plan.files
        self.season_tex = {}
        for _id, model, tex in plan.rows:
            ns, path = model.split(":", 1)
            self.season_tex[f"{ns}:{path.split('/')[-1]}"] = tex[season]

    def png(self, tex_id: str):
        if tex_id in self.cache:
            return self.cache[tex_id]
        ns, path = tex_id.split(":", 1)
        img = None
        if ns == "still_life_naturalized":
            data = self.season_files.get(f"textures/{path}.png")
            img = pngio.read(data) if data else None
        else:
            for z in self.jars:
                try:
                    img = pngio.read(z.read(f"assets/{ns}/textures/{path}.png"))
                    break
                except KeyError:
                    continue
        if img is not None:
            w, h, px = img
            img = (w, w, px[:w])           # first frame of animated textures
        self.cache[tex_id] = img
        return img

    def for_block(self, name: str, props: dict):
        """(16x16 pixels, tint or None) for the face seen from the south."""
        ns, short = name.split(":", 1)
        tint = None
        if name in self.season_tex:
            tex = self.season_tex[name]
        elif short.endswith(("_wood", "_hyphae")):
            tex = f"{ns}:block/{short[:-5]}_log" if short.endswith("_wood") else f"{ns}:block/{short[:-7]}_stem"
        elif short.endswith("_log") and props.get("axis") == "z":
            tex = f"{ns}:block/{short}_top"
        elif short == "grass_block":
            tex, tint = "minecraft:block/grass_block_side", None
        elif short in ("podzol", "mycelium"):
            tex = f"minecraft:block/{short}_side"
        else:
            tex = f"{ns}:block/{short}"
            if props.get("half") in ("lower", "upper") and self.png(f"{ns}:block/{short}_{'bottom' if props['half'] == 'lower' else 'top'}"):
                tex = f"{ns}:block/{short}_{'bottom' if props['half'] == 'lower' else 'top'}"
        if name in TINTED_LEAVES:
            tint = FOLIAGE[self.season]
        elif name in FIXED_TINT:
            tint = FIXED_TINT[name]
        elif name in TINTED_PLANTS:
            tint = GRASS[self.season]
        img = self.png(tex)
        if img is None:
            c = color_of(name)
            return [[c + (255,)] * 16 for _ in range(16)], None
        return img[2], tint


def main():
    a = sys.argv[1:]
    world = Path(a[0])
    x1, y1, z1, x2, y2, z2 = map(int, a[1:7])
    out = a[7]
    season = a[a.index("--season") + 1] if "--season" in a else "summer"
    edition = a[a.index("--edition") + 1] if "--edition" in a else "ftf"
    blocks = load_blocks(world, x1, y1, z1, x2, y2, z2)
    tx = Textures(edition, season)
    W, H = (x2 - x1 + 1) * 16, (y2 - y1 + 1) * 16
    sky = (196, 214, 232)
    rows = [[sky + (255,)] * W for _ in range(H)]
    face = {}
    for py in range(H):
        y = y2 - py // 16
        v = py % 16
        for px_ in range(W):
            x = x1 + px_ // 16
            u = px_ % 16
            for z in range(z2, z1 - 1, -1):
                b = blocks.get((x, y, z))
                if b is None:
                    continue
                key = (b[0], tuple(sorted(b[1].items())))
                if key not in face:
                    face[key] = tx.for_block(*b)
                pix, tint = face[key]
                p = pix[v][u] if v < len(pix) and u < len(pix[v]) else (255, 0, 255, 255)
                if p[3] < 128:
                    continue
                c = [p[0], p[1], p[2]]
                if tint:
                    c = [c[i] * tint[i] // 255 for i in range(3)]
                f = max(0.55, 1 - 0.035 * (z2 - z))
                rows[py][px_] = (int(c[0] * f), int(c[1] * f), int(c[2] * f), 255)
                break
    if "--half" in a:          # 2x2 average, for wide rows of trees
        rows = [[tuple(sum(rows[y + dy][x + dx][k] for dy in (0, 1) for dx in (0, 1)) // 4 for k in range(4))
                 for x in range(0, W - 1, 2)] for y in range(0, H - 1, 2)]
        W, H = W // 2, H // 2
    pngio.write(out, W, H, rows)
    print(f"wrote {out} ({W}x{H}, {len(blocks)} blocks, season {season})")


if __name__ == "__main__":
    main()
