# Summary

Personal-use only. Nature's Spirit is "All Rights Reserved" (its `mods.toml` says so, and the upstream repo has no LICENSE file, so the "MIT" in the brief could not be confirmed). Nothing here should be published or shared.

## Delivered

| file | what |
|---|---|
| `dist/natures_spirit-2.2.5-1.21.1-notb.jar` | Part A: Nature's Spirit without TerraBlender |
| `dist/still_life_spirit-0.2.0.jar` | Part B, **current**: trees only (modid `still_life_spirit`) |
| `dist/older/still_life_spirit-0.1.0.jar` | first version: trees **plus** 51 ground-plant features. Superseded; do not install both |
| `dist/natures_spirit-notb.patch` | the exact source change behind the Part A jar |
| `still_life_spirit/` | Part B source, generator (`tools/`), reports, git history |
| `reports/` | `tree_swaps.md`, `vegetation_plan.md` (reference only), `test_checklist.md`, this file |

## Version history

- **0.1.0:** replaced trees, joshua and NS tree decorators, plus 51 Nature's Spirit plant features added to Still Life biomes (38 biome modifiers).
- **0.2.0 (current):** same trees, **all vegetation removed**: no biome modifiers, no biome tags, no ground foliage. Done by setting `"enabled": false` in `tools/vegetation.json`; the plan is kept in `reports/vegetation_plan.md` and can be switched back on and regenerated. The jar went from 85 KB to 49 KB and contains 28 tree overrides, 10 colour-variant copies and nothing else.

## Part A: Nature's Spirit without TerraBlender

Built from Team Hibiscus's `1.21.1` branch (commit `7934d93`, version `2.2.5-1.21.1`). Changes: the five `Regions.register` calls and the one `SurfaceRuleManager.addSurfaceRules` call, the `terrablender` package (10 classes), the TerraBlender dependency in `build.gradle`/`gradle.properties`/`neoforge.mods.toml`, version `2.2.5-1.21.1-notb`. Nothing else: modid and all registry ids unchanged, `NSSurfaceRules` and `SurfaceBuilderMixin` kept (they don't use TerraBlender).

Verified:
- against your original jar, only the 10 removed classes, `NatureSpirit.class`, `neoforge.mods.toml` and the manifest differ; the other 7,381 entries (all assets and data) are byte-identical, which also shows the source matches the shipped jar;
- no `terrablender` string anywhere in the jar (scanned every entry);
- a NeoForge 21.1.255 run with Still Life, Lithosphere, VanillaBackport, Platform, MoreDensityFunctions and this jar, with no TerraBlender, loaded 1,902 blocks (771 Nature's Spirit) and ran a dedicated server to a working world.

Left as they are on purpose: the five `terra*Weight` config entries (now dead config), the 11 modified-vanilla toggles (switch them off in the config, see the checklist), the two always-on client resource packs.

## Part B: `still_life_spirit` 0.2.0

One built-in data pack, always on, at `Position.TOP` (modelled on Nature's Spirit's `addPackFinders`). Everything in it is produced by `python tools/generate.py trees` from the Still Life and Nature's Spirit jars plus `tools/mapping.json`; regenerate after a Still Life update, never hand-edit. The block states are checked against a registry dump of the real game (`gradlew runData`, written by a small data provider in the mod).

- **Trees (28 files).** Vanilla logs and wood become the species' Nature's Spirit log/wood (stripped variants become the plain NS log, for NS's bark), every leaf block becomes the species' NS leaves (hanging-leaf decorators included), and only block properties NS blocks really have are kept. Colour mixes (aspen about 25% yellow, maple equal red/orange/yellow) are separate copies of the tree config picked per tree (10 generated copies), not speckled blocks. Cedar's crowding check and palm's marker blocks follow the renamed trunk so their logic still works. Tree shapes, dirt, rooted dirt, roots, moss, snow and vines are untouched; everything else in Still Life (including `fallen/`, `snowy/`, unlisted species) stays vanilla.
- **Joshua (your decision).** `joshua_tree` is replaced by a reference to Nature's Spirit's own `natures_spirit:joshua_checked`; Still Life's placed feature still decides where and how often.
- **NS tree features on Still Life shapes (your decision, my reading).** Each species also gets the decorators its own NS tree has: willow and wisteria vines, redwood branches and shelf polypores, olive branches, coconuts, the maple ground ring (podzol/coarse dirt at the trunk base), mahogany vines. Not copied: bee nests and `alter_ground`. Not added to dead trees without leaves. This is an interpretation of "a willow should have the features of the NS willow": set `ns_decorators` to `false` per species (or in `defaults`) in `tools/mapping.json` for leaf/wood swaps only.

## Skipped, and why

| skipped | why |
|---|---|
| All ground vegetation (grass, ferns, flowers, wetland plants, desert plants) | your request for 0.2.0; the plan and generator remain, disabled |
| Polypore, shiitake | Nature's Spirit has no placed feature or biome entry for them |
| `succulent_patch`, `succulent_patch_2`, `patch_tundra_red_vegetation` | would place nothing without Nature's Spirit's ground blocks (sandy soil, red moss) |
| Ground/surface rules, new trees or bushes, fallen logs, sapling growth, NS biomes, other addons | out of scope |

## What was tested, and what was not

Tested on a NeoForge 21.1.255 dev server with exactly the jar set above (no TerraBlender, NS toggles off):
- **0.2.0 jar:** pack loads and is enabled; fresh world; 1,024 chunks pregenerated and every swapped tree placed 60 times (1,680 placements); log scan found 0 problems and 0 far-chunk messages.
- **0.1.0 (same tree pack):** 2,304 chunks plus about 1,700 sample chunks out to 3,200 blocks and about 3,300 tree placements with no crash. It logged 67 `Detected setBlock in a far chunk` messages, all from Still Life's own `huge_red_mushrooms` and `dry_grass_*` features (by feature name; no no-mod baseline).
- Joshua places on sand, red sand, dirt and grass.

Not tested by me, so please look: how the trees **look**, that leaves don't decay (the generator keeps `distance`/`persistent` and Minecraft's own leaf update runs, but I did not watch random ticks), palm trees in a real beach/tropical biome, and the launcher. A few trees (`coast_redwood`, `buried_maple`, `olive_large`, `bald_cypress`) only place on their own ground type, same as the originals.

## Open questions / watch for

1. **Decorators (above):** keep NS's extras, or leaf/wood swaps only? The maple ground ring changes the ground at the trunk base, so it is the one most likely to be unwanted.
2. **Joshua density:** NS's own tree on Still Life's spawn rule. If joshua trees look too rare or too common, that is the knob.
3. **Redwood decorators** (`redwood_branch_decorator`) assume NS's own trunk/crown layout; the stress test did not crash but I cannot judge how they look on Still Life's redwoods.
4. `coast_redwood_small` is not referenced anywhere in Still Life 0.3 (unused file); swapped anyway.
5. `/locate biome` on Still Life's noise is extremely slow (4.5 minutes for one biome in my test).

## Housekeeping

- Installed on this PC via `winget`: Git, Python 3.12 and Microsoft OpenJDK 21 (the Nature's Spirit repo pins its Gradle daemon to that vendor).
- During the first rebuild I stopped every running `java` process once, which would have closed a Minecraft or IDE if one was open.
- Dev work is in `C:\dev\still-life-spirit\` (outside OneDrive to avoid file-lock problems), with `naturespirit-src` (branch `notb`) and `still_life_spirit`.
- To regenerate: put the jars in `libs/` (`still_life.jar`, `natures_spirit.jar`, ...), run `gradlew runData`, then `python tools/generate.py trees` and `python tools/generate.py vegetation` (the latter just clears the vegetation files while disabled), then `gradlew build`.
