#!/usr/bin/env python3
"""Place every swapped tree many times on the running dev server and report successes/failures. Test tooling.

    python tools/dev/stress_trees.py [ATTEMPTS=120]

Uses `execute positioned X 0 Z over world_surface run place feature <configured feature> ~ ~ ~` at random spots in a
force-loaded area. A worldgen exception inside a decorator would crash the server (the RCON connection then drops) - that is
exactly what this is looking for. Afterwards run tools/dev/scan_log.py on the server log.
"""
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rcon import Rcon  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def main():
    attempts = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    prefix = sys.argv[2] if len(sys.argv) > 2 else "still_life:cf_foliage/trees/"
    mapping = json.loads((ROOT / "tools/mapping.json").read_text(encoding="utf-8"))
    files = [f for s in mapping["species"].values() for f in s["files"]]
    r = Rcon(timeout=600)
    r.cmd("forceload add -80 -80 79 79")
    for _ in range(600):
        if "passed" in r.cmd("execute if loaded 70 64 70").lower() and "passed" in r.cmd("execute if loaded -70 64 -70").lower():
            break
        time.sleep(0.5)
    rng = random.Random(7)
    print(f"{'tree':22s} {'placed':>7s} {'failed':>7s}")
    total_fail = 0
    for f in files:
        ok = bad = 0
        for _ in range(attempts):
            x, z = rng.randint(-70, 70), rng.randint(-70, 70)
            out = r.cmd(f"execute positioned {x} 0 {z} positioned over world_surface run place feature {prefix}{f}")
            if "placed" in out.lower() and "could not" not in out.lower():
                ok += 1
            else:
                bad += 1
        total_fail += bad
        print(f"{f:22s} {ok:7d} {bad:7d}", flush=True)
    r.cmd("forceload remove all")
    r.cmd("save-all flush")
    print("done")


if __name__ == "__main__":
    main()
