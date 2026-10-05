#!/usr/bin/env python3
"""Generator for the still_life_spirit data pack. Reads the Still Life and Nature's Spirit jars plus tools/mapping.json.

    python tools/generate.py report-trees    # writes reports/tree_swaps.md only (review gate)
    python tools/generate.py trees           # writes the tree overrides into the pack
    python tools/generate.py report-vegetation / vegetation   # B2, added later

Generated pack files are never hand-edited: every run wipes and rewrites the generated parts of the pack, so re-running
after a Still Life update reproduces everything.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (PACK_NAMESPACE, SL_TREES, BlockReport, Jar, dump_json, write_text)  # noqa: E402
import reports  # noqa: E402
import trees  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "src/main/resources/resourcepacks/still_life_spirit"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["report-trees", "trees"])
    p.add_argument("--still-life", default=str(ROOT / "libs/still_life.jar"))
    p.add_argument("--ns", default=str(ROOT / "libs/natures_spirit.jar"))
    p.add_argument("--mapping", default=str(ROOT / "tools/mapping.json"))
    p.add_argument("--blocks-report", default=str(ROOT / "build/block_report/reports/blocks.json"))
    p.add_argument("--no-validate", action="store_true", help="skip validation against the registry report (not recommended)")
    p.add_argument("--reports-dir", default=str(ROOT / "reports"))
    p.add_argument("--mirror-reports", default=None, help="also copy reports to this directory")
    return p.parse_args()


def build_tree_plans(args):
    sl = Jar(args.still_life)
    mapping = json.loads(Path(args.mapping).read_text(encoding="utf-8"))
    cfgs = trees.load_cfgs(mapping)
    report = None if args.no_validate else BlockReport(args.blocks_report)
    plans = []
    for f, cfg in cfgs.items():
        name = f"{SL_TREES}{f}.json"
        if not sl.has(name):
            raise SystemExit(f"mapped tree file missing from Still Life jar: {name}")
        plans.append(trees.plan_file(f, sl.read_json(name), cfg, report))
    errors = [(p.file, e) for p in plans for v in p.variants for e in v.result.errors]
    if errors:
        for f, e in errors:
            print(f"ERROR {f}: {e}", file=sys.stderr)
        raise SystemExit(1)
    refs, inline, other = trees.scan_references(sl, set(cfgs))
    return plans, refs, inline, other, report is not None, sl


def write_tree_pack(plans):
    # wipe only what this stage generates
    for d in (PACK / "data/still_life/worldgen/configured_feature/cf_foliage/trees",
              PACK / f"data/{PACK_NAMESPACE}/worldgen/configured_feature/trees"):
        if d.exists():
            shutil.rmtree(d)
    n = 0
    for p in plans:
        out = PACK / f"data/still_life/worldgen/configured_feature/cf_foliage/trees/{p.file}.json"
        write_text(out, dump_json(p.override))
        n += 1
        if p.multi:
            for v in p.variants:
                write_text(PACK / f"data/{PACK_NAMESPACE}/worldgen/configured_feature/{v.rel_path}.json", dump_json(v.result.json))
                n += 1
    return n


def main():
    args = parse_args()
    reports_dir = Path(args.reports_dir)
    if args.command in ("report-trees", "trees"):
        plans, refs, inline, other, validated, sl = build_tree_plans(args)
        md = reports.tree_report(plans, refs, inline, other, validated, {p.file for p in plans},
                                 Path(args.still_life).name, Path(args.ns).name)
        write_text(reports_dir / "tree_swaps.md", md)
        print(f"wrote {reports_dir / 'tree_swaps.md'}")
        if args.mirror_reports:
            write_text(Path(args.mirror_reports) / "tree_swaps.md", md)
        if args.command == "trees":
            n = write_tree_pack(plans)
            print(f"wrote {n} tree files into {PACK}")


if __name__ == "__main__":
    main()
