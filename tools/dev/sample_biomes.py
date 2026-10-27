#!/usr/bin/env python3
"""Find where each Still Life biome set occurs, without /locate (which takes minutes). Test tooling.

    python tools/dev/sample_biomes.py [EXTENT=3200] [STEP=160]

For a grid of points: force-load the point's chunk, test it against the pack's own biome-set tags
(`execute if biome X Y Z #still_life_naturalized:sets/<name>`; the chunk must be loaded), release it. Writes
tools/cache/biome_samples.json: set -> list of [x, z]. Generates ~ (2*EXTENT/STEP)^2 chunks as a side effect.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rcon import Rcon  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BATCH = 128


def wait_loaded(r, x, z):
    for _ in range(4800):
        if "passed" in r.cmd(f"execute if loaded {x} 64 {z}").lower():
            return
        time.sleep(0.1)
    raise SystemExit(f"chunk at {x},{z} never loaded")


def main():
    extent = int(sys.argv[1]) if len(sys.argv) > 1 else 3200
    step = int(sys.argv[2]) if len(sys.argv) > 2 else 160
    sys.path.insert(0, str(ROOT / "tools"))
    from common import edition_cfg, edition_paths
    pack = edition_paths(edition_cfg(sys.argv[3] if len(sys.argv) > 3 else None)[0])["pack"]   # optional 3rd arg: edition
    sets = sorted(p.stem for p in (pack / "data/still_life_naturalized/tags/worldgen/biome/sets").glob("*.json"))
    r = Rcon(timeout=900)
    pts = [(x, z) for x in range(-extent, extent + 1, step) for z in range(-extent, extent + 1, step)]
    found = {s: [] for s in sets}
    t0 = time.time()
    for i in range(0, len(pts), BATCH):
        chunk = pts[i:i + BATCH]
        for x, z in chunk:
            r.cmd(f"forceload add {x} {z}")
        for x, z in chunk:
            wait_loaded(r, x, z)
        for x, z in chunk:
            for s in sets:
                if "passed" in r.cmd(f"execute if biome {x} 70 {z} #still_life_naturalized:sets/{s}").lower():
                    found[s].append([x, z])
        r.cmd("forceload remove all")
        print(f"{min(i + BATCH, len(pts))}/{len(pts)} points, {time.time() - t0:.0f}s", flush=True)
    out = ROOT / "tools/cache/biome_samples.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(found), encoding="utf-8")
    for s, pts_ in found.items():
        print(f"{s:22s} {len(pts_):4d} sample points")


if __name__ == "__main__":
    main()
