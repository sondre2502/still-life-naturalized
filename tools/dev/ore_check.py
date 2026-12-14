#!/usr/bin/env python3
"""Ore density in Nature's Spirit rock versus stone, from a saved world. Test tooling.

    python tools/dev/ore_check.py WORLD_DIR

For every 16x16x16 section of full chunks: counts rock blocks (stone/deepslate family versus the Nature's Spirit stone that replaces Still
Life's terracotta) and ore blocks, and which block sits right next to each ore. Prints ores per 10,000 rock blocks for sections that are
mostly stone and for sections that are mostly Nature's Spirit rock, and the ore counts per neighbour rock.
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anvil_census import chunks_of, unpack  # noqa: E402

STONE = {"minecraft:stone", "minecraft:deepslate", "minecraft:granite", "minecraft:diorite", "minecraft:andesite", "minecraft:tuff"}
NS_ROCK = ("kaolin", "chert", "travertine", "chalk")


def main():
    world = Path(sys.argv[1])
    rock = {"stone": Counter(), "ns": Counter()}      # section kind -> {"rock": n, "ore": n}
    neighbour = Counter()
    for region in sorted((world / "region").glob("r.*.mca")):
        for c in chunks_of(region):
            if c.get("Status") not in ("minecraft:full", "full"):
                continue
            for s in c.get("sections", []):
                bs = s.get("block_states", {})
                pal = [p["Name"] for p in bs.get("palette", [])]
                if len(pal) < 2 or "data" not in bs:
                    continue
                bits = max(4, (len(pal) - 1).bit_length())
                idx = unpack(bs["data"], bits, 4096)
                names = [pal[i] for i in idx]
                n_stone = sum(1 for b in names if b in STONE)
                n_ns = sum(1 for b in names if b.startswith("natures_spirit:") and any(r in b for r in NS_ROCK) and not b.endswith("_ore"))
                ores = [i for i, b in enumerate(names) if b.endswith("_ore")]
                if n_stone + n_ns < 1000:
                    continue
                kind = "ns" if n_ns > n_stone else "stone"
                rock[kind]["rock"] += n_stone + n_ns
                rock[kind]["ore"] += len(ores)
                for i in ores:
                    x, z, y = i & 15, (i >> 4) & 15, i >> 8
                    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                        nx, ny, nz = x + dx, y + dy, z + dz
                        if 0 <= nx < 16 and 0 <= ny < 16 and 0 <= nz < 16:
                            b = names[(ny << 8) | (nz << 4) | nx]
                            if not b.endswith("_ore"):
                                neighbour[(names[i], b if b in STONE else ("ns_rock" if b.startswith("natures_spirit:") else "other"))] += 1
                                break
    for k, v in rock.items():
        dens = 10000 * v["ore"] / v["rock"] if v["rock"] else 0
        print(f"sections mostly {k:5}: {v['rock']:>10} rock blocks, {v['ore']:>7} ores = {dens:.1f} per 10k")
    print("ore next to:")
    for (ore, nb), n in neighbour.most_common(25):
        print(f"  {ore:38} {nb:22} {n}")


if __name__ == "__main__":
    main()
