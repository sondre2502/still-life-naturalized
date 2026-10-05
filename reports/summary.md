# Summary

Personal-use only. Nature's Spirit is "All Rights Reserved" (its `mods.toml` says so, and the upstream repo has no LICENSE file, so the "MIT" in the brief could not be confirmed). Nothing here should be published or shared.

## Delivered

| file | what |
|---|---|
| `dist/natures_spirit-2.2.5-1.21.1-notb.jar` | Part A: Nature's Spirit without TerraBlender |
| `dist/still_life_spirit-0.1.0.jar` | Part B: the integration mod (modid `still_life_spirit`) |
| `dist/natures_spirit-notb.patch` | the exact source change behind the Part A jar |
| `still_life_spirit/` | Part B source, generator (`tools/`), reports, git history |
| `reports/` | `tree_swaps.md`, `vegetation_plan.md`, `test_checklist.md`, this file |

## Part A: Nature's Spirit without TerraBlender

Built from Team Hibiscus's `1.21.1` branch (commit `7934d93`, version `2.2.5-1.21.1`). Changes: the five `Regions.register` calls and the one `SurfaceRuleManager.addSurfaceRules` call, the `terrablender` package (10 classes), the TerraBlender dependency in `build.gradle`/`gradle.properties`/`neoforge.mods.toml`, version `2.2.5-1.21.1-notb`. Nothing else: modid and all registry ids unchanged, `NSSurfaceRules` and `SurfaceBuilderMixin` kept (they don't use TerraBlender).

Verified:
- against your original jar, only the 10 removed classes, `NatureSpirit.class`, `neoforge.mods.toml` and the manifest differ; the other 7,381 entries (all assets and data) are byte-identical, which also shows the source matches the shipped jar;
- no `terrablender` string anywhere in the jar (scanned every entry);
- a NeoForge 21.1.255 run with Still Life, Lithosphere, VanillaBackport, Platform, MoreDensityFunctions and this jar, with no TerraBlender, loaded 1,902 blocks (771 Nature's Spirit) and ran a dedicated server to a working world.

Left as they are on purpose: the five `terra*Weight` config entries (now dead config), the 11 modified-vanilla toggles (switch them off in the config, see the checklist), the two always-on client resource packs.

## Part B: `still_life_spirit`

One built-in data pack, always on, at `Position.TOP` (modelled on Nature's Spirit's `addPackFinders`). Everything in it is produced by `python tools/generate.py` from the Still Life and Nature's Spirit jars plus `tools/mapping.json` and `tools/vegetation.json`; regenerate after a Still Life update, never hand-edit. The block states are checked against a registry dump of the real game (`gradlew runData`, written by a small data provider in the mod).

- **Trees (28 files).** Vanilla logs and wood become the species' Nature's Spirit log/wood (stripped variants become the plain NS log, for NS's bark), every leaf block becomes the species' NS leaves (hanging-leaf decorators included), and only block properties NS blocks really have are kept. Colour mixes (aspen about 25% yellow, maple equal red/orange/yellow) are separate copies of the tree config picked per tree (10 generated copies), not speckled blocks. Cedar's crowding check and palm's marker blocks follow the renamed trunk so their logic still works. Tree shapes, dirt, rooted dirt, roots, moss, snow and vines are untouched; everything else in Still Life (including `fallen/`, `snowy/`, unlisted species) stays vanilla.
- **Joshua (your decision).** `joshua_tree` is replaced by a reference to Nature's Spirit's own `natures_spirit:joshua_checked`; Still Life's placed feature still decides where and how often.
- **NS tree features on Still Life shapes (your decision, my reading).** Each species also gets the decorators its own NS tree has: willow and wisteria vines, redwood branches and shelf polypores, olive branches, coconuts, the maple ground ring, mahogany vines. Not copied: bee nests and `alter_ground`. Not added to dead trees without leaves. This is an interpretation of "a willow should have the features of the NS willow": set `ns_decorators` to `false` per species (or in `defaults`) in `tools/mapping.json` for leaf/wood swaps only.
- **Vegetation (51 NS placed features, 38 biome modifiers).** `neoforge:add_features`, step `vegetal_decoration`, referencing the NS placed features by id; NS's files are not copied, density as shipped. Targets are 17 biome-set tags (`#still_life_spirit:sets/...`) matched to the NS biomes that use each feature by climate, wetness and vegetation type.

## Skipped, and why

| skipped | why |
|---|---|
| Polypore, shiitake | Nature's Spirit has no placed feature or biome entry for them (polypore exists only as a decorator on its own redwoods) |
| `succulent_patch`, `succulent_patch_2`, `patch_tundra_red_vegetation` | need `natures_spirit:sandy_soil` / `red_moss_block`, which Still Life never generates; they would silently place nothing. Your call: maybe later with ground rules |
| `patch_cactus_*`, `patch_dead_bush_desert` | ambiguous, you said skip |
| Trees, bushes, rocks, cliffs, layers, ores, water, deltas, fixers, snow patch, pumpkins, bamboo | out of scope |
| Ground/surface rules, new trees or bushes, fallen logs, sapling growth, NS biomes, other addons | out of scope |

## What was tested, and what was not

Tested on a NeoForge 21.1.255 dev server with exactly the jar set above (no TerraBlender, NS toggles off):
- the pack loads and is enabled; zero parse/unknown-block/missing-feature lines;
- 2,304 chunks pregenerated around spawn plus about 1,700 loaded sample chunks out to 3,200 blocks: no error lines caused by this mod;
- every swapped tree placed about 120 times at random spots (about 3,300 placements, twice) with no crash;
- 67 `Detected setBlock in a far chunk` messages, **all** from Still Life's own `huge_red_mushrooms` and `dry_grass_*` features, none from ours (I did not run a no-mod baseline; this is by feature name only).

Not tested by me, so please look: how it **looks**, that leaves don't decay (the generator keeps `distance`/`persistent` and the trees use Minecraft's own leaf update, but I did not watch random ticks), that the new plants appear in fresh chunks of their target biomes (the biome sets and tags exist and the modifiers load, but I did not get to count plants per biome), palm trees in a real beach/tropical biome, and the launcher. A few trees (`coast_redwood`, `buried_maple`, `olive_large`, `bald_cypress`) only place on their own ground type, same as the originals.

## Open questions / watch for

1. **Decorators (above):** keep NS's extras, or leaf/wood swaps only?
2. **Joshua density:** NS's own tree on Still Life's spawn rule. If joshua trees look too rare or too common, that is the knob.
3. **Grass density:** `patch_grass_field` and `patch_tall_grass_2` reach about 100 Still Life biomes, as you decided; trim in `tools/vegetation.json` if it looks heavy.
4. **Redwood decorators** (`redwood_branch_decorator`) assume NS's own trunk/crown layout; the stress test did not crash but I cannot judge how they look on Still Life's redwoods.
5. **`/locate biome`** on Still Life's noise is extremely slow (4.5 minutes for one biome); use the `execute if biome ... #still_life_spirit:sets/...` trick in the checklist.
6. `coast_redwood_small` is not referenced anywhere in Still Life 0.3 (unused file); swapped anyway.

## Housekeeping

- Installed on this PC via `winget`: Git, Python 3.12 and Microsoft OpenJDK 21 (the Nature's Spirit repo pins its Gradle daemon to that vendor).
- During the rebuild I stopped every running `java` process once, which would have closed a Minecraft or IDE if one was open.
- Dev work is in `C:\dev\still-life-spirit\` (outside OneDrive to avoid file-lock problems), with `naturespirit-src` (branch `notb`) and `still_life_spirit`.
- To regenerate: put the jars in `libs/` (`still_life.jar`, `natures_spirit.jar`, ...), run `gradlew runData`, then `python tools/generate.py trees` and `python tools/generate.py vegetation`, then `gradlew build`.
