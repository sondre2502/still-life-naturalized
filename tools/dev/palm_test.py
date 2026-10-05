#!/usr/bin/env python3
"""Palm crown test on a flat sky platform (isolated from terrain). Test tooling.

    python tools/dev/palm_test.py [INVOCATIONS=60] [SEED=1]

Still Life's `cf_foliage/groups/palms` is a random_selector: half the time it places a palm_trunk (trunk + a first crown pass), otherwise it
runs the separate palm_crown placed feature, which scans the chunk for marker blocks and finishes crowns. This runs that group many times
inside one chunk and counts coconut logs, leftover markers and leaves, so a broken second pass (palms without crowns) shows up as a low
leaves-per-log ratio. Run once with the fix and once with a world datapack that restores Still Life's original palm_crown placed features.
"""
import random
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rcon import Rcon  # noqa: E402

X0, Z0, SIZE, Y = 384, 384, 48, 200   # platform 384..431; centre chunk is 400..415


def slices(y1, y2, step=14):
    y = y1
    while y <= y2:
        yield y, min(y + step - 1, y2)
        y += step


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = Rcon(timeout=600)
    r.cmd(f"forceload add {X0} {Z0} {X0 + SIZE - 1} {Z0 + SIZE - 1}")
    for _ in range(1200):
        if "passed" in r.cmd(f"execute if loaded {X0 + 4} 64 {Z0 + 4}").lower() and "passed" in r.cmd(f"execute if loaded {X0 + SIZE - 4} 64 {Z0 + SIZE - 4}").lower():
            break
        time.sleep(0.5)
    x1, z1 = X0 + SIZE - 1, Z0 + SIZE - 1
    for ya, yb in slices(Y + 1, Y + 60):
        r.cmd(f"fill {X0} {ya} {Z0} {x1} {yb} {z1} minecraft:air")
    r.cmd(f"fill {X0} {Y} {Z0} {x1} {Y} {z1} minecraft:grass_block")
    rng = random.Random(seed)
    placed = failed = 0
    for _ in range(n):
        x, z = rng.randint(403, 412), rng.randint(403, 412)
        out = r.cmd(f"place feature still_life:cf_foliage/groups/palms {x} {Y + 1} {z}")
        if "Placed" in out:
            placed += 1
        else:
            failed += 1
    counts = {}
    for block in ("natures_spirit:coconut_log", "natures_spirit:coconut_wood", "natures_spirit:coconut_leaves", "natures_spirit:coconut_block"):
        total = 0
        for ya, yb in slices(Y + 1, Y + 60):
            out = r.cmd(f"fill {X0} {ya} {Z0} {x1} {yb} {z1} minecraft:air replace {block}")
            m = re.search(r"filled (\d+)", out)
            total += int(m.group(1)) if m else 0
        counts[block.split(":")[1]] = total
    r.cmd("forceload remove all")
    ratio = counts["coconut_leaves"] / max(1, counts["coconut_log"])
    print(f"invocations placed={placed} failed={failed}")
    print(f"logs={counts['coconut_log']} markers(wood)={counts['coconut_wood']} leaves={counts['coconut_leaves']} coconuts={counts['coconut_block']}")
    print(f"leaves per log = {ratio:.2f}")


if __name__ == "__main__":
    main()
