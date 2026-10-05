#!/usr/bin/env python3
"""How many columns satisfy the surface rule's `steep` condition, per biome of a generated world. Test tooling.

    python tools/dev/steep_census.py WORLD_DIR [--min-chunks N] [--biome-filter substr]

Uses the saved MOTION_BLOCKING_NO_LEAVES heightmap (no tree canopy; water counts) as a stand-in for WORLD_SURFACE_WG (what the rule really reads) and the biome of each column AT its surface
(not the chunk's centre). steep = height(x, z+1) >= height(x, z-1) + 4 or height(x+1, z) >= height(x-1, z) + 4 inside the chunk (indices clamped to
0..15), exactly like vanilla's SurfaceRules.Steep. Prints per biome: columns, steep columns, and the surface heights of the steep ones.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anvil_census import chunks_of, unpack  # noqa: E402


def main():
    args = sys.argv[1:]
    world = Path(args[0])
    filt = args[args.index("--biome-filter") + 1] if "--biome-filter" in args else ""
    cols, steep = Counter(), Counter()
    heights = defaultdict(list)
    for region in sorted((world / "region").glob("r.*.mca")):
        for c in chunks_of(region):
            if c.get("Status") not in ("minecraft:full", "full"):
                continue
            hm = c.get("Heightmaps", {}).get("MOTION_BLOCKING_NO_LEAVES")
            if not hm:
                continue
            per = -(-256 // len(hm))
            h = unpack(hm, 64 // per, 256)   # index = z * 16 + x; heights are relative to the world's min_y
            secs = {s["Y"]: s for s in c.get("sections", [])}
            min_sec = min(secs)
            cache = {}

            def biome_at(x, z, hy):
                sy = (hy - 1) // 16 + min_sec          # section holding the surface block (hy is relative to min_y)
                s = secs.get(sy)
                if s is None:
                    return "?"
                key = sy
                if key not in cache:
                    bp = s.get("biomes", {})
                    pal = bp.get("palette", [])
                    if len(pal) == 1:
                        cache[key] = (pal, None)
                    else:
                        bits = max(1, (len(pal) - 1).bit_length())
                        cache[key] = (pal, unpack(bp.get("data", []), bits, 64))
                pal, idx = cache[key]
                if idx is None:
                    return pal[0]
                yq = (((hy - 1) % 16) // 4)
                return pal[idx[(yq * 4 + (z // 4)) * 4 + (x // 4)]]

            H = lambda x, z: h[z * 16 + x]
            for z in range(16):
                for x in range(16):
                    zm, zp, xm, xp = max(z - 1, 0), min(z + 1, 15), max(x - 1, 0), min(x + 1, 15)
                    b = biome_at(x, z, H(x, z)).replace("still_life:", "")
                    cols[b] += 1
                    if H(x, zp) >= H(x, zm) + 4 or H(xp, z) >= H(xm, z) + 4:
                        steep[b] += 1
                        heights[b].append(H(x, z))
    for b, k in cols.most_common():
        if filt in b and steep[b]:
            hs = sorted(heights[b])
            print(f"{b:42s} columns {k:8d} | steep {steep[b]:7d} ({100 * steep[b] / k:5.1f}%) | height rel. min_y: median {hs[len(hs) // 2]}, p10 {hs[len(hs) // 10]}, p90 {hs[9 * len(hs) // 10]}")


if __name__ == "__main__":
    main()
