#!/usr/bin/env python3
"""Copy the ORIGINAL Still Life tree files for every mapped species into a scratch directory as still_life_naturalized:orig/<name>,
so tools/dev/stress_trees.py can compare success rates of original vs swapped trees. Test tooling; the output is never
part of the mod jar (point it at build/resources/main/... of the dev server, then /reload).

    python tools/dev/export_originals.py OUT_DIR      # OUT_DIR = .../data/still_life_naturalized/worldgen/configured_feature/orig
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SL_TREES, Jar  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    from common import edition_cfg, edition_paths
    sl = Jar(edition_paths(edition_cfg(sys.argv[2] if len(sys.argv) > 2 else None)[0])["still_life"])   # optional 2nd arg: edition
    mapping = json.loads((ROOT / "tools/mapping.json").read_text(encoding="utf-8"))
    n = 0
    for s in mapping["species"].values():
        for f in s["files"]:
            (out / f"{f}.json").write_text(sl.read_text(f"{SL_TREES}{f}.json"), encoding="utf-8", newline="\n")
            n += 1
    print(f"exported {n} original tree files to {out}")


if __name__ == "__main__":
    main()
