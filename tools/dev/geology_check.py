#!/usr/bin/env python3
"""Offline check of the generated surface rule (no Minecraft needed). Test tooling.

    python tools/dev/geology_check.py

Evaluates the generated geology sequence (the `stone_depth 20` branch of the rewritten overworld.json) for sampled inputs: every biome, random
noise values drawn like Still Life's noises (sd ~0.6), random heights, steep or not. Asserts that it always returns a block, never terracotta, only
uses blocks of the palette of the biome's class, only produces chalk where allowed (beach biome, surface high enough, noise, regime), and prints the block distribution per palette so it can be
compared with the shares in reports/geology.md.
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import geology  # noqa: E402
from common import Jar  # noqa: E402

from common import edition_cfg, edition_paths, geology_cfg  # noqa: E402


def cond(c, ctx):
    t = c["type"].split(":")[1]
    if t == "biome":
        return ctx["biome"] in c["biome_is"]
    if t == "noise_threshold":
        return c["min_threshold"] <= ctx["n"][c["noise"].split(":")[1]] < c["max_threshold"]
    if t == "y_above":
        # vanilla: (blockY + stoneDepthAbove if add_stone_depth else blockY) >= anchor + surface_depth * multiplier (surface depth taken as 4 here)
        base = ctx["surface"] if c.get("add_stone_depth") else ctx["y"]
        return base >= c["anchor"]["absolute"] + 4 * c.get("surface_depth_multiplier", 0)
    if t == "not":
        return not cond(c["invert"], ctx)
    if t == "steep":
        return ctx["steep"]
    raise SystemExit(f"unhandled condition {t}")


def run(n, ctx):
    t = n["type"].split(":")[1]
    if t == "sequence":
        for s in n["sequence"]:
            r = run(s, ctx)
            if r:
                return r
        return None
    if t == "condition":
        return run(n["then_run"], ctx) if cond(n["if_true"], ctx) else None
    if t == "block":
        return n["result_state"]["Name"]
    raise SystemExit(f"unhandled node {t}")


def main():
    edition, ecfg = edition_cfg(sys.argv[sys.argv.index("--edition") + 1] if "--edition" in sys.argv else None)
    paths = edition_paths(edition)
    where = paths["mod_data"] if ecfg["noise_settings"] == "mod_data" else paths["pack"]
    ns = json.loads((where / geology.NOISE_SETTINGS).read_text(encoding="utf-8"))
    cfg = geology_cfg(ROOT / "tools/geology.json", ecfg)
    sl = Jar(paths["still_life"])
    print(f"edition {edition}: {where / geology.NOISE_SETTINGS}")
    plan = geology.plan_geology(sl, cfg, None)
    geo = geology._find(ns["surface_rule"], lambda x: x.get("type") == "minecraft:condition" and x.get("if_true", {}).get("type") == "minecraft:stone_depth"
                        and x["if_true"].get("offset") == 20)[0]["then_run"]
    cls_of = {b: pal for pal, ids in plan.class_biomes.items() for b in ids}
    allowed = {pal: set(geology._palette_blocks(cfg["palettes"][pal])) for pal in cfg["palettes"]}
    allowed_all = {b for s in allowed.values() for b in s}
    rng = random.Random(1)
    dist = defaultdict(Counter)
    regimes = defaultdict(Counter)
    chalk_seen = Counter()
    flint_seen = Counter()
    problems = 0
    for biome, pal in cls_of.items():
        for _ in range(3000):
            y = rng.randint(50, 400)   # FreeTerraForged terrain; the bands are remapped up to y 320
            ctx = {"biome": biome, "y": y, "surface": y + rng.randint(0, 12), "steep": rng.random() < 0.25,
                   "n": {k: rng.gauss(0, 0.59) for k in ("intrusion", "pluton", "pyroclastic", "sedimentary", "river_sediments", "surface")}}
            r = run(geo, ctx)
            if r is None:
                problems += 1
                print("NO BLOCK", biome, ctx)
                continue
            if "terracotta" in r:
                problems += 1
                print("TERRACOTTA", biome, r)
            n = ctx["n"]
            sed_terracotta = n["intrusion"] < -0.2 and n["sedimentary"] < 0.1
            ch = cfg["chalk"]
            chalk_ok = (biome in plan.chalk_biomes and (not ch.get("steep_only") or ctx["steep"]) and ctx["surface"] >= ch.get("min_surface_y", -999)
                        and n["river_sediments"] >= ch["min"] and n["intrusion"] < ch["intrusion_max"])
            flint = ch.get("flint", {}).get("block")
            if chalk_ok and r in (ch["block"], flint):
                chalk_seen[biome] += 1
                if r == flint:
                    flint_seen[biome] += 1
                    fl = ch["flint"]
                    if not (n["surface"] >= fl["min"] and (y - fl["from"]) % fl["every"] == 0 and fl["from"] <= y < fl["to"]):
                        problems += 1
                        print("FLINT OFF ITS LINE", biome, ctx)
            elif r == ch["block"]:
                problems += 1
                print("CHALK WHERE NOT ALLOWED", biome, ctx)
            elif sed_terracotta:
                if r not in allowed[pal]:
                    problems += 1
                    print("WRONG PALETTE", biome, pal, r)
                dist[pal][r.split(":")[1]] += 1
            elif r not in allowed_all and r.startswith("natures_spirit:") and r != cfg["light_gray_pluton"]:
                problems += 1
                print("UNEXPECTED NS BLOCK", biome, r)
    for pal, c in dist.items():
        tot = sum(c.values())
        print(f"{pal:14s} " + ", ".join(f"{k} {100 * v / tot:.0f}%" for k, v in c.most_common()))
    print("chalk by biome (of 3000 samples with random steepness):", dict(chalk_seen))
    print("of which flint lines:", dict(flint_seen))
    print("PROBLEMS:", problems)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
