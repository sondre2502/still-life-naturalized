# Summary

Personal-use only. Nature's Spirit is "All Rights Reserved" (its `mods.toml` says so, and the upstream repo has no LICENSE file, so the "MIT" in the brief could not be confirmed). Nothing here should be published or shared.

## Delivered

| file | what |
|---|---|
| `dist/natures_spirit-2.2.5-1.21.1-notb.jar` | Part A: Nature's Spirit without TerraBlender |
| `dist/still_life_spirit-0.5.0.jar` | Part B, **current** (modid `still_life_spirit`) |
| `dist/older/` | superseded: `0.1.0`, `0.2.0`, `0.3.0`, `0.4.0`. Do not install alongside 0.5.0 |
| `dist/natures_spirit-notb.patch` | the exact source change behind the Part A jar |
| `still_life_spirit/` | Part B source, generator (`tools/`), reports, git history |
| `reports/` | `tree_swaps.md`, `fallen_logs.md`, `geology.md`, `vegetation_plan.md`, `test_checklist.md`, this file |

## Version history

- **0.1.0:** replaced trees, joshua, NS tree decorators, plus 51 Nature's Spirit plant features.
- **0.2.0:** trees only (all vegetation removed).
- **0.3.0:** maple and bald_cypress removed from the swap, palm crowns fixed, forest-floor effects repaired, matching fallen logs, a small set of wetland/flower plants.
- **0.4.0:** wisteria colours, aspen shrubs, palo verde, saxaul on Still Life shapes (biome-scoped); added sandy-soil and red-moss disks, NS stone cliffs, rocks and blocks; removed beach grass. (The additive ground/stone part was dropped again in 0.5.0.)
- **0.5.0 (current):** your feedback on 0.4.0.
  - **Ground and stone: replace, don't add.** All disks (sandy soil, red moss), NS cliffs, rocks and block features are gone. Instead Still Life's own terracotta rock is replaced in place by Nature's Spirit stone (see 'Geology').
  - **Wetlands thinned** to about 70-80% of Nature's Spirit's density (own copies of the features with a run-chance in front).
  - **River plants added:** sedge, cattails, tall sedge, azolla, lilies and bank flowers in Still Life's 10 river biomes.
  - Unchanged from 0.4.0: trees on Still Life shapes (joshua stays NS's own), wisteria colours, scoped species, fallen logs, no beach grass, no maple, no frosty variants, no snow/ice features.

## Geology (0.5.0): terracotta replaced in place

Details, tables and every changed file: `reports/geology.md`. In short:

- **What Still Life does:** its surface rule paints the rock under the surface by noise "regimes"; about 36% of the rock is sedimentary and 56% of that was plain terracotta with six orange-terracotta bands at fixed heights, plus light-gray terracotta in light plutons. That is roughly **one fifth of all exposed rock, in every biome**. Its cliff, boulder and slope features copy or test for it.
- **What this does:** rewrites that rule (a full copy of Still Life's `noise_settings/overworld.json`, generated from the jar) so the terracotta region becomes Nature's Spirit stone, in the same places and at the same heights, with a palette per biome class:
  - **warm** (deserts, shrublands, savannas, tropics): kaolin banded with orange kaolin at Still Life's heights, chert and travertine;
  - **painted** (Still Life's painted badlands): kaolin in orange/white/yellow bands, a little chert;
  - **mediterranean**: travertine, chert, terra-rossa kaolin (no bands);
  - **cold** (boreal, alpine, arctic): grey kaolin, travertine, pale banded kaolin (no warm colours);
  - **default** (temperate and the rest): travertine, chert, pale banded kaolin.
  The light-gray terracotta plutons become light-gray kaolin, the buried-woods floor brown kaolin.
- **Chalk cliffs, rare:** white chalk on steep columns (cliffs and steep slopes), only in 21 temperate biomes (forests, prairies, wooded highlands, temperate beaches, Mediterranean steppe) and only in noise "provinces" a few hundred blocks wide (about 22% of the map before the biome and steepness filters). Grass still caps the slopes, so you see white faces under green. `chalk.min` in `tools/geology.json` makes them rarer or more common.
- **Kept consistent:** the 17 Still Life features that place or test for terracotta (cliff painter, boulders, slope patches, snow/seagrass/calcite/magma/cocoon lists) were extended to the new blocks, and the carver tags now include them so caves and ravines cut through the new rock.
- **Not done:** the legacy `overworld_old` preset, and vanilla's built-in badlands bands that `scorched_caves` uses (they are code, not data).
- **Consequence:** this overrides Still Life's `noise_settings/overworld.json`, so after a Still Life update the generator must be re-run (`python tools/generate.py all`); it stops with a message if Still Life's rule no longer has the expected shape.

## Fallen logs

Still Life's fallen logs copy the bark stand-in of the trees around them (pale oak log = douglas fir, stripped dark oak = fir, stripped pale oak = aspen, dark oak = larch, mangrove = mahogany, ...). Per biome, a fallen log whose bark block is used **only by replaced trees** in that biome is swapped for a fallen log made of that species' NS log; same `fallen_tree` config and placement, only the block changes (several species sharing a bark block: random pick). Where an unreplaced tree (spruce, oak, acacia, birch, beech, pine, balsa, maple) uses the same bark, Still Life's own fallen log stays. Result: **25 of 93** fallen-log placements swapped, in 18 biomes. Mechanism: `neoforge:remove_features` (Still Life's feature) plus `neoforge:add_features` (ours). Biome by biome table: `reports/fallen_logs.md`. There are no fallen redwood, sugi, cedar or olive logs because Still Life's bark stand-ins for those are shared with unreplaced trees in the same biomes.

## Plants (curated)

`tools/vegetation.json` has an `allow` list instead of everything:
- **Wetland (6 features, thinned):** cattails and sedge grass in water (70% of chunks run them), sedge grass (70%), azolla and extra water lilies (75%), tall sedge (80%), lotus (unchanged, already rare), in the three wetland sets.
- **Rivers (new, 10 river biomes):** sedge in the river bed (3 runs per chunk; only origins inside a river survive), cattails (3), sedge grass (2), tall sedge (2); mild-climate rivers (temperate, warm temperate, Mediterranean, steppe, savanna, tropical rainforest) also get azolla (20% of chunks), water lilies (35%) and Nature's Spirit's own river-bank flowers (4 runs: lily of the valley, bleeding heart, anemone, hibiscus). Numbers are in `rivers` of the config; one line each to tune.
- **Five single-biome plants:** bluebell/iris flowers in temperate rainforests, heather/allium flowers in boreal forest, bluet/gardenia flowers in tropical forests, anemone/iris/hibiscus in Mediterranean and arid shrubland, desert turnips in true deserts. At Nature's Spirit's own density.
- **Gone since 0.4.0:** succulents and the red tundra plants (they only grow on sandy soil / red moss, whose disks were removed), all NS cliffs/rocks/blocks. No beach grass, no grass or fern patches.

## Part A: Nature's Spirit without TerraBlender

Built from Team Hibiscus's `1.21.1` branch (commit `7934d93`, version `2.2.5-1.21.1`). Changes: the five `Regions.register` calls and the one `SurfaceRuleManager.addSurfaceRules` call, the `terrablender` package (10 classes), the TerraBlender dependency in `build.gradle`/`gradle.properties`/`neoforge.mods.toml`, version `2.2.5-1.21.1-notb`. Nothing else: modid and registry ids unchanged, `NSSurfaceRules` and `SurfaceBuilderMixin` kept.

Verified: against your original jar only the 10 removed classes, `NatureSpirit.class`, `neoforge.mods.toml` and the manifest differ (the other 7,381 entries are byte-identical); no `terrablender` string anywhere in the jar; a NeoForge 21.1.255 run with the full mod set and no TerraBlender loaded 1,902 blocks (771 Nature's Spirit) and ran a dedicated server.

## Part B: how it works

One built-in data pack, always on, at `Position.TOP` (modelled on Nature's Spirit's `addPackFinders`). Everything in it is produced by `python tools/generate.py all` (stages `trees`, `vegetation`, `geology`) from the Still Life and Nature's Spirit jars plus `tools/mapping.json`, `tools/vegetation.json` and `tools/geology.json`; never hand-edit. Block states are checked against a registry dump of the real game (`gradlew runData`).

Trees: vanilla logs/wood/leaves become the species' NS blocks (stripped variants become the plain NS log), hanging-leaf decorators included; colour mixes are separate per-tree copies; the NS tree decorators (willow/wisteria vines, redwood branches and polypores, olive branches, coconuts, mahogany vines) are added on Still Life's shapes; joshua is NS's own tree; cedar's crowding check and the palm markers follow the renamed blocks. 25 tree files are overridden; the exact list and every block substitution are in `reports/tree_swaps.md`.

## Not done / skipped

New trees or bushes in Nature's Spirit's own shapes (never, by your instruction), sapling growth, NS biomes, other addons; grass and fern patches, other flowers, cacti, mushrooms; sandy soil / red moss and anything that needs them; NS ores. Not adapted to the new trees (they tie to specific vanilla woods): vines, spanish moss, hanging vines, beehives, boulders, creaking hearts.

## Testing (honest status)

**0.5.0**, dev server with exactly the jar set in the checklist (no TerraBlender), seed 7:
- Boots with the pack enabled and **0** problem lines in the log (the zero-weight warnings and mixin notices are pre-existing and unchanged).
- Two fresh worlds, each generating the same 2,304 chunks around spawn (a temperate region: mixed wood forest, coniferous woodlands, temperate and sparse rainforest, beaches, a river): **no terracotta anywhere**; chert, light-gray kaolin and travertine in the expected places. First pass, rivers: azolla 665 vs cattails 6 blocks, so the river entries were retuned; second pass: sedge 287, cattails 92, tall sedge 48, azolla 408, lilies 31 in the 70 river chunks, plus bank flowers.
- Offline check of the generated surface rule (`tools/dev/geology_check.py`, 3,000 random cases for each of the 167 biomes): always returns a block, never terracotta, each class only uses its own palette, chalk only in the 21 allowed biomes on steep columns above the noise threshold.
- **Not seen by me in a generated world:** the warm, painted, Mediterranean and cold palettes, chalk cliffs (none in that region), the thinned wetlands (no wetland biome in the area), scoped species, fallen logs in real biomes. Per your instruction I did not hunt for them; `reports/test_checklist.md` lists what to look for.
- Earlier versions: 0.3.0 generated 9,216 chunks with 0 problem lines (almost all ocean); about 3,300 tree placements without a crash.

## Open questions / watch for

1. **Palette taste:** are chert (striped orange-brown) and light-gray kaolin too frequent in temperate hills? Each palette is five lines in `tools/geology.json` (zone boundaries and blocks).
2. **Chalk frequency:** `chalk.min` (0.45 now); raise to 0.7 for much rarer, lower for more.
3. **Sandy soil / succulents:** to get them back without disks, Still Life's own desert surface patches (coarse dirt, packed mud) could be re-skinned as sandy soil the same replace-in-place way. Not done; say if you want it.
4. **Wetland and river density** are config lines (`keep`, `runs`); tell me which feature in which biome.
5. **Joshua density**, **redwood decorators** and **palo verde / saxaul looks** are untested visually.
6. `/locate biome` on Still Life's noise is extremely slow (4.5 minutes for one biome).

## Housekeeping

- Installed via `winget`: Git, Python 3.12, Microsoft OpenJDK 21 (the Nature's Spirit repo pins its Gradle daemon to that vendor).
- During the first rebuild I stopped every running `java` process once, which would have closed a Minecraft or IDE if one was open. Later cleanups only touched my own test processes.
- Dev work is in `C:\dev\still-life-spirit\` (outside OneDrive), with `naturespirit-src` (branch `notb`) and `still_life_spirit`.
- To regenerate: jars in `libs/`, `gradlew runData`, `python tools/generate.py all`, `gradlew build`, `python tools/dev/verify_modjar.py`.
