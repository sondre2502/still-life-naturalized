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
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (PACK_NAMESPACE, SL_TREES, BlockReport, Jar, dump_json, write_text)  # noqa: E402
import reports  # noqa: E402
import trees  # noqa: E402
import vegetation as veg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "src/main/resources/resourcepacks/still_life_spirit"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["report-trees", "trees", "report-vegetation", "vegetation"])
    p.add_argument("--vegetation-config", default=str(ROOT / "tools/vegetation.json"))
    p.add_argument("--still-life", default=str(ROOT / "libs/still_life.jar"))
    p.add_argument("--ns", default=str(ROOT / "libs/natures_spirit.jar"))
    p.add_argument("--mapping", default=str(ROOT / "tools/mapping.json"))
    p.add_argument("--blocks-report", default=str(ROOT / "build/block_report/reports/blocks.json"))
    p.add_argument("--no-validate", action="store_true", help="skip validation against the registry report (not recommended)")
    p.add_argument("--pack-dir", default=str(PACK), help="where the generated data pack files go (default: the mod's built-in pack)")
    p.add_argument("--reports-dir", default=str(ROOT / "reports"))
    p.add_argument("--mirror-reports", default=None, help="also copy reports to this directory")
    return p.parse_args()


def build_tree_plans(args):
    sl = Jar(args.still_life)
    mapping = json.loads(Path(args.mapping).read_text(encoding="utf-8"))
    cfgs = trees.load_cfgs(mapping)
    report = None if args.no_validate else BlockReport(args.blocks_report)
    ns = Jar(args.ns)
    srcs = {}
    for f in cfgs:
        name = f"{SL_TREES}{f}.json"
        if not sl.has(name):
            raise SystemExit(f"mapped tree file missing from Still Life jar: {name}")
        srcs[f] = sl.read_json(name)
    produced_by_species: dict[str, set] = {}
    for f, cfg in cfgs.items():
        if not cfg.replace_with:
            produced_by_species.setdefault(cfg.species, set()).update(trees.produced_ids(srcs[f]))
    plans = [trees.plan_file(f, srcs[f], cfg, report, produced_by_species.get(cfg.species, set()), ns) for f, cfg in cfgs.items()]
    errors = [(p.file, e) for p in plans for v in p.variants for e in v.result.errors]
    if errors:
        for f, e in errors:
            print(f"ERROR {f}: {e}", file=sys.stderr)
        raise SystemExit(1)
    refs, inline, other = trees.scan_references(sl, set(cfgs))
    return plans, refs, inline, other, report is not None, sl


def write_tree_pack(plans, pack: Path):
    # wipe only what this stage generates
    for d in (pack / "data/still_life/worldgen/configured_feature/cf_foliage/trees",
              pack / f"data/{PACK_NAMESPACE}/worldgen/configured_feature/trees"):
        if d.exists():
            shutil.rmtree(d)
    n = 0
    for p in plans:
        out = pack / f"data/still_life/worldgen/configured_feature/cf_foliage/trees/{p.file}.json"
        write_text(out, dump_json(p.override))
        n += 1
        if p.multi:
            for v in p.variants:
                write_text(pack / f"data/{PACK_NAMESPACE}/worldgen/configured_feature/{v.rel_path}.json", dump_json(v.result.json))
                n += 1
    return n


def build_veg(args):
    sl, ns = Jar(args.still_life), Jar(args.ns)
    cfg = json.loads(Path(args.vegetation_config).read_text(encoding="utf-8"))
    data = veg.NsData(ns)
    features = veg.classify(data, cfg)
    sets, missing = veg.expand_sets(cfg, sl)
    unknown = veg.assign_targets(features, cfg, sets, set(data.biomes))
    veg.analyse_risks(data, features)
    groups = veg.plan_modifiers(features)
    sl_biomes = [f"still_life:{n[len('data/still_life/worldgen/biome/'):-5]}" for n in sl.names(prefix="data/still_life/worldgen/biome/", suffix=".json")]
    return cfg, data, features, sets, missing, unknown, groups, sl_biomes


def write_veg_pack(groups, sets, pack: Path):
    ns = PACK_NAMESPACE
    for top in (pack / f"data/{ns}/neoforge", pack / f"data/{ns}/tags"):
        if top.exists():
            shutil.rmtree(top)
    used_sets = sorted({s for (_, ss) in groups for s in ss})
    n = 0
    for s in used_sets:
        write_text(pack / f"data/{ns}/tags/worldgen/biome/sets/{s}.json", dump_json({"values": sets[s]}))
        n += 1
    for (cat, ss), fids in groups.items():
        if len(ss) > 1:
            write_text(pack / f"data/{ns}/tags/worldgen/biome/targets/{veg.target_name(list(ss))}.json",
                       dump_json({"values": [f"#{ns}:sets/{s}" for s in ss]}))
            n += 1
        write_text(pack / f"data/{ns}/neoforge/biome_modifier/{cat}/{veg.target_name(list(ss))}.json",
                   dump_json(veg.modifier_json(cat, ss, fids)))
        n += 1
    return n


def main():
    args = parse_args()
    reports_dir = Path(args.reports_dir)
    if args.command in ("report-vegetation", "vegetation"):
        cfg, data, features, sets, missing, unknown, groups, sl_biomes = build_veg(args)
        md = reports.vegetation_report(features, cfg, sets, missing, unknown, sl_biomes, groups, data,
                                       Path(args.still_life).name, Path(args.ns).name)
        write_text(reports_dir / "vegetation_plan.md", md)
        print(f"wrote {reports_dir / 'vegetation_plan.md'}")
        if args.mirror_reports:
            write_text(Path(args.mirror_reports) / "vegetation_plan.md", md)
        if args.command == "vegetation":
            if cfg.get("enabled", True):
                n = write_veg_pack(groups, sets, Path(args.pack_dir))
                print(f"wrote {n} vegetation files into {args.pack_dir}")
            else:
                write_veg_pack(OrderedDict(), sets, Path(args.pack_dir))  # wipes the generated vegetation files, writes none
                print("vegetation disabled in tools/vegetation.json (\"enabled\": false): removed generated vegetation files, wrote none")
    if args.command in ("report-trees", "trees"):
        plans, refs, inline, other, validated, sl = build_tree_plans(args)
        md = reports.tree_report(plans, refs, inline, other, validated, {p.file for p in plans},
                                 Path(args.still_life).name, Path(args.ns).name)
        write_text(reports_dir / "tree_swaps.md", md)
        print(f"wrote {reports_dir / 'tree_swaps.md'}")
        if args.mirror_reports:
            write_text(Path(args.mirror_reports) / "tree_swaps.md", md)
        if args.command == "trees":
            n = write_tree_pack(plans, Path(args.pack_dir))
            print(f"wrote {n} tree files into {args.pack_dir}")


if __name__ == "__main__":
    main()
