#!/usr/bin/env python3
"""Pregenerate a square of chunks on the running dev server via /forceload (RCON). Test tooling.

    python tools/dev/pregen.py CX CZ RADIUS_CHUNKS [BATCH=8]

Loads BATCH x BATCH chunk blocks at a time, waits until the centre chunk of the block is loaded, then releases them,
so memory stays flat. Prints chunks/second.
"""
import sys
import time

sys.path.insert(0, __file__.rsplit("tools", 1)[0] + "tools/dev")
from rcon import Rcon  # noqa: E402


def main():
    cx, cz, radius = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    batch = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    r = Rcon(timeout=600)
    t0 = time.time()
    done = 0
    for bx in range(cx - radius, cx + radius, batch):
        for bz in range(cz - radius, cz + radius, batch):
            x1, z1 = bx * 16, bz * 16
            x2, z2 = (bx + batch) * 16 - 1, (bz + batch) * 16 - 1
            out = r.cmd(f"forceload add {x1} {z1} {x2} {z2}")
            if "Too many" in out or "Could not" in out:
                print("forceload failed:", out)
                sys.exit(1)
            mx, mz = (x1 + x2) // 2, (z1 + z2) // 2
            for _ in range(2400):
                if "passed" in r.cmd(f"execute if loaded {mx} 64 {mz}").lower() or "test passed" in r.cmd(f"execute if loaded {mx} 64 {mz}").lower():
                    break
                time.sleep(0.25)
            # a loaded centre does not mean the whole batch finished: wait for the corners too
            for cxx, czz in ((x1 + 8, z1 + 8), (x2 - 8, z2 - 8), (x1 + 8, z2 - 8), (x2 - 8, z1 + 8)):
                for _ in range(2400):
                    if "passed" in r.cmd(f"execute if loaded {cxx} 64 {czz}").lower():
                        break
                    time.sleep(0.25)
            r.cmd(f"forceload remove {x1} {z1} {x2} {z2}")
            done += batch * batch
            print(f"{done} chunks, {done / (time.time() - t0):.1f} chunks/s", flush=True)
    r.cmd("save-all flush")
    print(f"done: {done} chunks in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
