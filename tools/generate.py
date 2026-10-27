#!/usr/bin/env python3
"""Generator for the still_life_naturalized data pack. Reads the Still Life and Nature's Spirit jars plus tools/mapping.json.

    python tools/generate.py report-trees    # writes reports/tree_swaps.md only (review gate)
    python tools/generate.py trees           # writes the tree overrides into the pack
    python tools/generate.py report-vegetation / vegetation   # B2, added later
    python tools/generate.py all --edition lithosphere         # one edition (tools/editions.json; default ftf)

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

from common import (PACK_NAMESPACE, SL_TREES, BlockReport, Jar, dump_json, edition_cfg, edition_paths, geology_cfg, write_text)  # noqa: E402
import seasons  # noqa: E402
import companions  # noqa: E402
import fallen  # noqa: E402
import geology  # noqa: E402
import reports  # noqa: E402
import scoped  # noqa: E402
import swaps  # noqa: E402
import trees  # noqa: E402
import vegetation as veg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# Each edition (tools/editions.json) is generated from its own Still Life jar into src/generated/<edition>/: the TOP built-in pack under
# resourcepacks/, and the mod's own data/ (NeoForge mod_data). The FreeTerraForged edition puts the noise settings in mod_data: FTF bakes a
# per-world preset pack that carries its own noise_settings/overworld.json and inherits the surface rule from the layer beneath it; that
# preset sits above mod_data but below a TOP built-in pack, so in the TOP pack our copy would shadow FTF's whole file (terrain, height).
# A second built-in pack (resourcepacks/still_life_naturalized_seasonal) holds what only looks right with Ecliptic Seasons' season textures
# (maple, red shrub); the mod registers it only when Ecliptic Seasons is installed. The season textures themselves are client assets
# (assets/still_life_naturalized/eclipticseasons/), which only Ecliptic Seasons reads.


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["report-trees", "trees", "report-vegetation", "vegetation", "report-geology", "geology", "swaps", "all"])
    p.add_argument("--vegetation-config", default=str(ROOT / "tools/vegetation.json"))
    p.add_argument("--swaps-config", default=str(ROOT / "tools/swaps.json"))
    p.add_argument("--seasons-config", default=str(ROOT / "tools/seasons.json"))
    p.add_argument("--geology-config", default=str(ROOT / "tools/geology.json"))
    p.add_argument("--edition", default=None, help="ftf or lithosphere (tools/editions.json); default: the file's default")
    p.add_argument("--still-life", default=None, help="default: libs/<edition>/still_life.jar")
    p.add_argument("--ns", default=None, help="default: libs/common/natures_spirit.jar")
    p.add_argument("--mapping", default=str(ROOT / "tools/mapping.json"))
    p.add_argument("--blocks-report", default=str(ROOT / "build/block_report/reports/blocks.json"))
    p.add_argument("--no-validate", action="store_true", help="skip validation against the registry report (not recommended)")
    p.add_argument("--pack-dir", default=None, help="where the generated data pack files go (default: src/generated/<edition>/resourcepacks/...)")
    p.add_argument("--reports-dir", default=None, help="default: reports/<edition>")
    p.add_argument("--mirror-reports", default=None, help="also copy reports to this directory")
    args = p.parse_args()
    args.edition, args.edition_cfg = edition_cfg(args.edition)
    paths = edition_paths(args.edition)
    args.still_life = args.still_life or str(paths["still_life"])
    args.ns = args.ns or str(paths["ns"])
    args.pack_dir = args.pack_dir or str(paths["pack"])
    args.mod_data = paths["mod_data"]
    args.seasonal_dir = str(paths["seasonal"])
    args.assets_dir = str(paths["assets"])
    args.reports_dir = args.reports_dir or str(ROOT / "reports" / args.edition)
    print(f"edition {args.edition} ({args.edition_cfg['title']}): {args.still_life} -> {paths['generated']}")
    return args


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
    comps = companions.plan_companions(mapping, cfgs, produced_by_species, sl)
    fallen_plan = fallen.plan_fallen(sl, mapping, cfgs, report)
    scoped_plan = scoped.plan_scoped(sl, mapping, report, ns)
    return plans, refs, inline, other, report is not None, sl, comps, fallen_plan, scoped_plan


def write_tree_pack(plans, comps, fallen_plan, scoped_plan, pack: Path, seasonal: Path):
    """Everything under data/still_life/ (overrides of Still Life files), the trees/fallen/scoped parts of data/still_life_naturalized/worldgen/
    and the fallen-log modifiers is generated by this stage and wiped first. Vegetation (its own stage) owns biome_modifier/vegetation,
    tags/ and worldgen/*/ground. The seasonal pack's data/ is owned by this stage and the swaps stage, and wiped here."""
    ns = PACK_NAMESPACE
    if (seasonal / "data").exists():
        shutil.rmtree(seasonal / "data")
    for d in (pack / "data/still_life", pack / f"data/{ns}/neoforge/biome_modifier/fallen",
              pack / f"data/{ns}/worldgen/configured_feature/trees", pack / f"data/{ns}/worldgen/configured_feature/fallen",
              pack / f"data/{ns}/worldgen/configured_feature/scoped", pack / f"data/{ns}/worldgen/placed_feature/fallen",
              pack / f"data/{ns}/worldgen/placed_feature/scoped"):
        if d.exists():
            shutil.rmtree(d)
    n = 0
    where = lambda kind, key: seasonal if (kind, key) in scoped_plan.seasonal else pack
    for rel, j in scoped_plan.configured.items():
        write_text(where("configured", rel) / f"data/{ns}/worldgen/configured_feature/{rel}.json", dump_json(j))
        n += 1
    for rel, j in scoped_plan.placed.items():
        write_text(where("placed", rel) / f"data/{ns}/worldgen/placed_feature/{rel}.json", dump_json(j))
        n += 1
    for g, j in scoped_plan.groups.items():
        write_text(where("groups", g) / f"data/still_life/worldgen/configured_feature/cf_foliage/groups/{g}.json", dump_json(j))
        n += 1
    for p in plans:
        out = seasonal if p.cfg.pack == "seasonal" else pack
        write_text(out / f"data/still_life/worldgen/configured_feature/cf_foliage/trees/{p.file}.json", dump_json(p.override))
        n += 1
        if p.multi:
            for v in p.variants:
                write_text(out / f"data/{ns}/worldgen/configured_feature/{v.rel_path}.json", dump_json(v.result.json))
                n += 1
    for c in comps:
        write_text(pack / f"data/still_life/worldgen/{c.path}.json", dump_json(c.json))
        n += 1
    for rel, j in fallen_plan.configured.items():
        write_text(pack / f"data/{ns}/worldgen/configured_feature/{rel}.json", dump_json(j))
        n += 1
    for rel, j in fallen_plan.placed.items():
        write_text(pack / f"data/{ns}/worldgen/placed_feature/{rel}.json", dump_json(j))
        n += 1
    for rel, j in fallen_plan.modifiers.items():
        write_text(pack / f"data/{ns}/neoforge/biome_modifier/{rel}.json", dump_json(j))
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
    patch_cf, patch_pf, patch_feats = veg.plan_patches(cfg) if cfg.get("enabled", True) else ({}, {}, [])
    thinned, river_feats, river_cf = veg.plan_thinned(data, features, cfg) if cfg.get("enabled", True) else ({}, [], {})
    for pf in patch_feats + river_feats:
        features[pf.id] = pf
    # our own features (ground patches, thinned and river copies) all live in this mod's namespace
    patch_pf = OrderedDict(list(patch_pf.items()) + list(thinned.items()))
    patch_cf = OrderedDict(list(patch_cf.items()) + list(river_cf.items()))
    groups = veg.plan_modifiers(features)
    sl_biomes = [f"still_life:{n[len('data/still_life/worldgen/biome/'):-5]}" for n in sl.names(prefix="data/still_life/worldgen/biome/", suffix=".json")]
    return cfg, data, features, sets, missing, unknown, groups, sl_biomes, patch_cf, patch_pf


def write_veg_pack(groups, sets, patch_cf, patch_pf, pack: Path):
    ns = PACK_NAMESPACE
    for top in (pack / f"data/{ns}/neoforge/biome_modifier/vegetation", pack / f"data/{ns}/tags",
                pack / f"data/{ns}/worldgen/configured_feature/ground", pack / f"data/{ns}/worldgen/placed_feature/ground",
                pack / f"data/{ns}/worldgen/placed_feature/thinned", pack / f"data/{ns}/worldgen/placed_feature/river",
                pack / f"data/{ns}/worldgen/configured_feature/river"):
        if top.exists():
            shutil.rmtree(top)
    used_sets = sorted({s for (_, ss, _) in groups for s in ss})
    n = 0
    for s in used_sets:
        write_text(pack / f"data/{ns}/tags/worldgen/biome/sets/{s}.json", dump_json({"values": sets[s]}))
        n += 1
    for (cat, ss, step), fids in groups.items():
        if len(ss) > 1:
            write_text(pack / f"data/{ns}/tags/worldgen/biome/targets/{veg.target_name(list(ss))}.json",
                       dump_json({"values": [f"#{ns}:sets/{s}" for s in ss]}))
            n += 1
        write_text(pack / f"data/{ns}/neoforge/biome_modifier/vegetation/{cat}/{veg.target_name(list(ss))}__{veg.STEP_NAMES[step]}.json",
                   dump_json(veg.modifier_json(cat, ss, fids, step)))
        n += 1
    for rel, j in patch_cf.items():
        write_text(pack / f"data/{ns}/worldgen/configured_feature/{rel}.json", dump_json(j))
        n += 1
    for rel, j in patch_pf.items():
        write_text(pack / f"data/{ns}/worldgen/placed_feature/{rel}.json", dump_json(j))
        n += 1
    return n


def build_geology(args):
    cfg = geology_cfg(args.geology_config, args.edition_cfg)
    if not cfg.get("enabled", True):
        return cfg, None
    report = None if args.no_validate else BlockReport(args.blocks_report)
    return cfg, geology.plan_geology(Jar(args.still_life), cfg, report)


def write_geology_pack(plan, pack: Path, mod_data: Path, noise_in: str):
    """data/minecraft/ (carver tags) belongs to this stage, and so does the noise settings file: in the mod's own data (noise_in 'mod_data')
    or in the pack ('pack'), see tools/editions.json. Its
    Still Life feature overrides sit next to the tree files; the tree stage wipes data/still_life first, so every run of `trees` runs this
    stage right after it."""
    if (pack / "data/minecraft").exists():
        shutil.rmtree(pack / "data/minecraft")
    if (mod_data / "data").exists():
        shutil.rmtree(mod_data / "data")
    if plan is None:
        return 0
    n = 0
    if noise_in not in ("mod_data", "pack"):
        raise SystemExit(f"editions.json: noise_settings must be 'mod_data' or 'pack', got {noise_in!r}")
    write_text((mod_data if noise_in == "mod_data" else pack) / geology.NOISE_SETTINGS, dump_json(plan.noise_settings))
    n += 1
    for rel, j in plan.features.items():
        write_text(pack / f"{geology.SL_CF}{rel}.json", dump_json(j))
        n += 1
    for rel, j in plan.tags.items():
        write_text(pack / f"data/{rel}", dump_json(j))
        n += 1
    return n


def stage_geology(args, reports_dir: Path, write: bool):
    cfg, plan = build_geology(args)
    md = reports.geology_report(plan, cfg, Path(args.still_life).name) if plan else "# Geology\n\nDisabled (`\"enabled\": false` in tools/geology.json).\n"
    write_text(reports_dir / "geology.md", md)
    print(f"wrote {reports_dir / 'geology.md'}")
    if args.mirror_reports:
        write_text(Path(args.mirror_reports) / "geology.md", md)
    if write:
        n = write_geology_pack(plan, Path(args.pack_dir), Path(args.mod_data), args.edition_cfg["noise_settings"])
        print(f"wrote {n} geology files into {args.pack_dir} (noise settings in {args.edition_cfg['noise_settings']})")


def stage_swaps(args, reports_dir: Path):
    """Runs after trees and geology have written the pack (it builds on their Still Life overrides), then the ground-list pass."""
    pack = Path(args.pack_dir)
    ns = PACK_NAMESPACE
    for d in (pack / f"data/{ns}/worldgen/configured_feature/swaps", pack / f"data/{ns}/worldgen/placed_feature/swaps",
              pack / f"data/{ns}/neoforge/biome_modifier/swaps", pack / "data/natures_spirit"):
        if d.exists():
            shutil.rmtree(d)
    cfg = json.loads(Path(args.swaps_config).read_text(encoding="utf-8"))
    report = None if args.no_validate else BlockReport(args.blocks_report)
    plan = swaps.plan_swaps(Jar(args.still_life), pack, cfg, report, {}) if cfg.get("enabled", True) else swaps.SwapPlan()
    for rel, j in plan.files.items():
        write_text((Path(args.seasonal_dir) if rel in plan.seasonal else pack) / "data" / rel, dump_json(j))
    md = reports.swaps_report(plan, cfg, Path(args.still_life).name)
    write_text(reports_dir / "swaps.md", md)
    if args.mirror_reports:
        write_text(Path(args.mirror_reports) / "swaps.md", md)
    print(f"wrote {len(plan.files)} swap files into {args.pack_dir} and {reports_dir / 'swaps.md'}")
    finish_ground_lists(args)


def finish_ground_lists(args):
    gcfg = geology_cfg(args.geology_config, args.edition_cfg)
    extras = {k: v for k, v in gcfg.get("ground_list_extras", {}).items() if not k.startswith("_")}
    if gcfg.get("enabled", True) and extras:
        changed = geology.extend_ground_lists(Jar(args.still_life), Path(args.pack_dir), extras)
        print(f"ground lists: {sum(changed.values())} block lists in {len(changed)} files got {sorted({e for v in extras.values() for e in v})}")


def stage_vegetation(args, reports_dir: Path, write: bool):
    cfg, data, features, sets, missing, unknown, groups, sl_biomes, patch_cf, patch_pf = build_veg(args)
    md = reports.vegetation_report(features, cfg, sets, missing, unknown, sl_biomes, groups, data, Path(args.still_life).name, Path(args.ns).name)
    write_text(reports_dir / "vegetation_plan.md", md)
    print(f"wrote {reports_dir / 'vegetation_plan.md'}")
    if args.mirror_reports:
        write_text(Path(args.mirror_reports) / "vegetation_plan.md", md)
    if write:
        if cfg.get("enabled", True):
            n = write_veg_pack(groups, sets, patch_cf, patch_pf, Path(args.pack_dir))
            print(f"wrote {n} vegetation files into {args.pack_dir}")
            finish_ground_lists(args)
        else:
            write_veg_pack(OrderedDict(), sets, {}, {}, Path(args.pack_dir))  # wipes the generated vegetation files, writes none
            print("vegetation disabled in tools/vegetation.json (\"enabled\": false): removed generated vegetation files, wrote none")


def stage_trees(args, reports_dir: Path, write: bool):
    plans, refs, inline, other, validated, sl, comps, fallen_plan, scoped_plan = build_tree_plans(args)
    md = reports.tree_report(plans, refs, inline, other, validated, {p.file for p in plans},
                             Path(args.still_life).name, Path(args.ns).name, comps, scoped_plan)
    write_text(reports_dir / "tree_swaps.md", md)
    fmd = reports.fallen_report(fallen_plan, Path(args.still_life).name)
    write_text(reports_dir / "fallen_logs.md", fmd)
    print(f"wrote {reports_dir / 'tree_swaps.md'} and fallen_logs.md")
    if args.mirror_reports:
        write_text(Path(args.mirror_reports) / "tree_swaps.md", md)
        write_text(Path(args.mirror_reports) / "fallen_logs.md", fmd)
    if write:
        n = write_tree_pack(plans, comps, fallen_plan, scoped_plan, Path(args.pack_dir), Path(args.seasonal_dir))
        print(f"wrote {n} files into {args.pack_dir}")
        stage_geology(args, reports_dir, True)      # data/still_life was just wiped; restore the geology overrides that live in it
        stage_swaps(args, reports_dir)              # then the plant swaps on top of both, then the ground-list pass
        write_text(Path(args.pack_dir) / "pack.mcmeta", dump_json(OrderedDict(pack=OrderedDict(
            pack_format=48,
            description=f"Still Life: Naturalized ({args.edition_cfg['title']}) - generated tree overrides, plant swaps, vegetation biome "
                        f"modifiers and terracotta-to-stone geology"))))
        write_text(Path(args.seasonal_dir) / "pack.mcmeta", dump_json(OrderedDict(pack=OrderedDict(
            pack_format=48,
            description=f"Still Life: Naturalized, seasonal part ({args.edition_cfg['title']}) - maple and red shrub, active only with "
                        f"Ecliptic Seasons"))))
        stage_seasons(args, reports_dir)


def stage_seasons(args, reports_dir: Path):
    """Ecliptic Seasons season textures: recoloured leaf/plant textures plus eclipticseasons/season_textures files (client assets)."""
    cfg = json.loads(Path(args.seasons_config).read_text(encoding="utf-8"))
    out = Path(args.assets_dir)
    if out.exists():
        shutil.rmtree(out)
    plan = seasons.plan_seasons(cfg, {"natures_spirit": Jar(args.ns), "vanillabackport": Jar(edition_paths(args.edition)["vanillabackport"])})
    for rel, data in plan.files.items():
        f = out / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    md = reports.seasons_report(plan, cfg)
    write_text(reports_dir / "seasons.md", md)
    if args.mirror_reports:
        write_text(Path(args.mirror_reports) / "seasons.md", md)
    print(f"wrote {len(plan.files)} season texture files into {out} and {reports_dir / 'seasons.md'}")


def main():
    args = parse_args()
    reports_dir = Path(args.reports_dir)
    cmd = args.command
    if cmd in ("report-vegetation", "vegetation", "all"):
        stage_vegetation(args, reports_dir, cmd in ("vegetation", "all"))
    # every write of trees, geology or swaps rebuilds the whole data/still_life chain (trees -> geology -> swaps -> ground lists):
    # swaps build on the files the earlier stages wrote, so running one of them alone on an already generated pack would stack twice
    if cmd in ("report-trees", "trees", "geology", "swaps", "all"):
        stage_trees(args, reports_dir, cmd != "report-trees")
    if cmd == "report-geology":
        stage_geology(args, reports_dir, False)


if __name__ == "__main__":
    main()