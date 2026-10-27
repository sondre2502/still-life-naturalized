# Summary

Personal-use only. Nature's Spirit is "All Rights Reserved" (its `mods.toml` says so, and the upstream repo has no LICENSE file, so the "MIT" in the brief could not be confirmed). Nothing here should be published or shared.

## Delivered

| file | what |
|---|---|
| `still_life_spirit/build/libs/still_life_naturalized-0.8.0-ftf.jar` and `...-0.8.0-lithosphere.jar` | Part B, **current**, two editions (see 'Editions'): 0.7.0 + beach grass, Ecliptic Seasons season textures and a seasonal pack (maple, cottonwood, wisteria, red shrub, resting flowers, willow), willow shape mix, shelf mushrooms; renamed to **Still Life: Naturalized** (modid `still_life_naturalized`), for the FreeTerraForged edition of Still Life and stock Nature's Spirit 2.3.2 |
| `dist/still_life_spirit-0.5.1.jar` | superseded: the last Lithosphere-edition build (modid `still_life_spirit`) |
| `dist/natures_spirit-2.2.5-1.21.1-notb.jar` | Part A: Nature's Spirit without TerraBlender. **No longer needed** from 0.6.0 on (see Part A) |
| `dist/older/` | superseded: `0.1.0` ... `0.5.0` |
| `dist/natures_spirit-notb.patch` | the exact source change behind the Part A jar |
| `still_life_spirit/` | Part B source, generator (`tools/`), reports, git history (0.6.0 is on branch `0.6-naturalized-ftf`) |
| `reports/` | `tree_swaps.md`, `fallen_logs.md`, `geology.md`, `vegetation_plan.md`, `test_checklist.md`, this file |

## Editions (0.7.0)

One project, two jars, same modid (so only one can be installed):

| jar | for | needs | noise settings (rock rule) | bands |
|---|---|---|---|---|
| `still_life_naturalized-0.7.0-ftf.jar` | Still Life FTF edition (`still_life-0.3-ftf`) + FreeTerraForged + the bridge (your test 52) | FreeTerraForged (required) | mod's own data, under FTF's per-world preset | moved to FTF heights |
| `still_life_naturalized-0.7.0-lithosphere.jar` | Still Life 0.3 backport + Lithosphere (your tests 42, 43, 50) | Lithosphere (required); refuses to load with FreeTerraForged | TOP built-in pack (as in 0.5.1) | Still Life's own heights |

Everything else (trees, fallen logs, plants, swaps, saplings, sandy soil, chalk and flint) is generated the same way from each edition's own Still Life jar; the two outputs differ only in the noise settings and the pack description. Both need stock Nature's Spirit 2.3.2 (the notb fork is no longer needed). VanillaBackport: your Lithosphere instances run 1.1.7.10, which the Lithosphere-era Still Life accepts; the dev tests used 1.2.2.

How it is wired: `tools/editions.json` (per-edition settings), `libs/common` + `libs/<edition>` (test-instance jars, git-ignored), `python tools/generate.py all --edition <edition>` writes `src/generated/<edition>/` and `reports/<edition>/`, `gradlew build -Pedition=<edition>` packs it (`runServer -Pedition=...` runs it), `tools/dev/verify_modjar.py --edition <edition>` and `tools/dev/geology_check.py --edition <edition>` check it.

## Version history

- **0.1.0:** replaced trees, joshua, NS tree decorators, plus 51 Nature's Spirit plant features.
- **0.2.0:** trees only (all vegetation removed).
- **0.3.0:** maple and bald_cypress removed from the swap, palm crowns fixed, forest-floor effects repaired, matching fallen logs, a small set of wetland/flower plants.
- **0.4.0:** wisteria colours, aspen shrubs, palo verde, saxaul on Still Life shapes (biome-scoped); added sandy-soil and red-moss disks, NS stone cliffs, rocks and blocks; removed beach grass. (The additive ground/stone part was dropped again in 0.5.0.)
- **0.8.0 (current):** beach grass back, maple done the seasonal way, and two VanillaBackport 1.2 blocks, all made for Ecliptic Seasons (your instances run it).
  - **Beach grass:** half the dry grass on temperate, warm, dry and Mediterranean dune tops is beach grass (short and tall); 3 in 10 grass tufts on those beaches plus humid temperate and taiga beaches. Not on arctic, snowy, tundra or tropical beaches. Same patches and places as Still Life's grass (`tools/swaps.json`).
  - **Season textures (client assets, read only by Ecliptic Seasons):** `tools/seasons.json` / `tools/seasons.py` make green spring and summer textures and a bare winter texture (dark twig specks plus a few dry leaves, nothing white) from the originals, and keep the original colour for autumn, with Ecliptic Seasons' blends at the start of each season. Done for the three Nature's Spirit maple leaves, the yellow aspen leaves (1 in 4 aspens since 0.7: no longer yellow all summer) and VanillaBackport's red shrub. The greens are taken from Nature's Spirit's grey aspen leaf times a forest foliage colour, so they sit next to tinted leaves. Report: `reports/<edition>/seasons.md`.
  - **More season textures:** willow leaves and vines (yellow in autumn, bare in winter); bluebell (flowers in spring), foxglove and lavender (summer), heather (autumn, which in Ecliptic Seasons starts in early August) show only their leaves and stems outside their flowering season; wisteria leaves and vines flower in spring, are green in summer and autumn, bare in winter (this also applies to the wisteria-skinned pink trumpet trees in the floodplain); the two poplar leaf colours.
  - **Seasonal pack:** a second built-in pack (`resourcepacks/still_life_naturalized_seasonal`) that the mod only registers when Ecliptic Seasons is installed. It holds what only looks right with the season textures: Still Life's `maple` shape with Nature's Spirit maple bark and leaves (red 2 : orange 2 : yellow 1 per tree; no Nature's Spirit ground ring; fallen logs unchanged); **cottonwood** (VanillaBackport poplar bark and leaves on Still Life's oak shape, 1 in 4 oaks in the lush prairie, mixed forest steppe and bayou groups; mostly yellow in autumn); **wisteria** (Nature's Spirit's own wisteria trees, purple 3 : white 2 : blue 1 : pink 1, as 1 in 6 oaks in the warm-temperate and humid subtropical woodland groups); and the red shrub, 1 in 5 bushes in 9 temperate broadleaf and mixed woods. Without Ecliptic Seasons Still Life's dark-oak maples, oaks and plain bushes stay.
  - **Nature's Spirit tree shapes (reviewed, your picks):** all 25 Nature's Spirit trees were placed next to the Still Life tree each would stand in for (`previews/ns_vs_sl_trees_A/B.png`, `ns_candidates_*.png`). Most come out smaller and blockier than Still Life's and were left out (redwoods, cypress, larch, cedar, fir, sugi, ghaf, palo verde, saxaul, bushes; maple and aspen mixes were offered and not picked). Used: 1 in 3 willows are Nature's Spirit's denser weeping dome (`mix_ns` in `tools/mapping.json`), and the wisteria above. Both are copies of Nature's Spirit's tree configs in this mod's namespace (`ns_shapes/`, main pack), because Nature's Spirit's own ids are re-pointed for saplings. Willow and wisteria saplings now grow the same mix as the wild trees.
  - **Maple particles (client mixin):** Nature's Spirit maple leaves drop coloured leaf particles at random all year; `MapleLeafParticlesMixin` makes that roll miss outside Ecliptic Seasons' autumn (only maple leaves, only when Ecliptic Seasons is installed; `SeasonCheck` is the only class that touches its API). Compiles; **not tested in a client yet** (the dev server does not load client mixins).
  - **Forest floor:** the leaf-litter / podzol "tree overhead" lists now also know the biome-scoped species (palo verde, saxaul, cottonwood, wisteria).
  - **Shelf mushrooms:** VanillaBackport's bracket fungus (decorator, probability 0.5) on the sides of Still Life's damp fallen logs (the 16 that already grow mushrooms or moss, and this pack's 5 Nature's Spirit copies of them) and on the old-growth forest's giant oaks and beeches. Same in every season.
  - **Tooling:** `tools/pngio.py` (PNG read/write without an image library), `tools/dev/render_tree.py` (textured side view of placed trees with the season textures, for previews). `libs/common/eclipticseasons.jar` so the dev server registers the seasonal pack.
- **0.7.0:** your picks from the 0.6 options, all "Still Life first": Still Life's own patches, places and densities, only the block changes, and only a share of it (`tools/swaps.json`, report `reports/<edition>/swaps.md`).
  - **Flowers (whole clumps, Still Life's flower stays in the rest):** lavender for half of the rose-bush clumps (5 Mediterranean biomes), heather for half of the bluet clumps (11 taiga/tundra biomes; purple 3 : red 1 : white 1), foxglove for 2 in 5 peony clumps (12 temperate forests/rainforests), bluebells for 2 in 5 lily-of-the-valley clumps (4 woodlands).
  - **Ground cover:** bearberries for half of the sweet-berry bushes (20 boreal/tundra/bog biomes); 1 in 4 grass tufts become frigid grass (14 tundra/alpine biomes), oat grass (12 prairie/steppe) or scorched grass (17 savanna/dry scrub), tall grass likewise; 1 in 3 ferns and large ferns become lush ferns in the 6 temperate rainforests. Shared patches are swapped per biome (remove Still Life's placed feature, add ours), like the fallen logs.
  - **Desert floor:** the coarse dirt Still Life's surface rule paints in 14 desert biomes is sandy soil (same noise patches); every Still Life "grows on" list that names coarse dirt also lists sandy soil (147 lists in 93 files), so cacti, dead bushes and grass still grow there. About 1 in 3 dead bushes there are now one of seven succulents.
  - **Saplings:** 18 Nature's Spirit sapling features point at the Still Life-shaped trees (aspen green/yellow, fir/douglas fir, redwood small and 2x2 large, cypress, larch, mahogany, olive, willow, cedar, the four wisteria colours, sugi = juniper shape, ghaf = mopane shape, palo verde). Coconut, joshua, maple and saxaul keep Nature's Spirit's own.
  - **Rock:** Still Life's six band heights (y 75-145, a column-surface-height test) moved through the bridge's height curve to the same part of FTF's taller terrain (y 75-118, 160-175, 197-219, 242-259, 273-288, 307-320; `band_remap` in geology.json). Chalk cliffs get one-block flint (chert) lines every 6 blocks, broken up by noise.
  - **Two editions:** FreeTerraForged and Lithosphere jars from the same project (see 'Editions').
  - **Tooling:** `tools/dev/render_map.py` (top and side views straight from region files), census by surface biome with `--states`/`--where`, `tools/dev/level_packs.py` (pack order of a world).
- **0.6.0: Still Life: Naturalized.** Same trees, plants and rock as 0.5.1, moved to the FreeTerraForged edition of Still Life (`still_life-0.3-ftf`) and stock Nature's Spirit 2.3.2.
  - **Renamed** from Still Life: Spirit (a naturalized species is one that came from elsewhere and now grows wild like a native: what this mod does to Nature's Spirit). New modid and data namespace `still_life_naturalized`; the old `still_life_spirit` is declared incompatible so the two can't be installed together.
  - **No Nature's Spirit fork:** 2.3.x only adds its biomes when TerraBlender or Lithostitched is installed, so the stock jar is a pure block library. Both are declared `discouraged` (the game warns). Blocks and tree/plant features are identical between 2.2.5 and 2.3.2 (773 blocks, 171 configured features, same ids).
  - **Requires FreeTerraForged; Lithosphere dropped.** Regenerating against the FTF edition changed exactly one output file: the noise settings (Still Life's FTF router and surface rule instead of the Lithosphere one). Every tree, plant, fallen-log and rock-feature override is byte-identical to 0.5.1.
  - **Noise settings moved out of the pack** into the mod's own `data/` (NeoForge `mod_data`). FTF bakes a per-world preset pack with its own `noise_settings/overworld.json` (world height 1088, its own router) whose surface rule is an `inherited_surface` marker, filled at load time from the layer beneath it. In a client-created world the preset sits above `mod_data` but below a TOP built-in pack, so a copy in our TOP pack would have shadowed FTF's whole file (world cut to 576 blocks high, FTF terrain shaping gone). Found on the dev server before release; the shipped build has it in `mod_data`.
- **0.5.1:** your feedback on 0.5.0.
  - **River plants much sparser:** about 4-7x fewer than 0.5.0, in smaller, more scattered patches (own copies of the Nature's Spirit features with fewer attempts per patch and a wider spread, plus a lower chance per chunk). See 'Plants'.
  - **Chalk only on beach cliffs.** Chalk is now limited to the five beach biomes and to raised ground (surface at y 72 or higher) there. The 0.5.0 version (21 temperate biomes, "steep" slopes) was also broken: Still Life's terrain almost never satisfies vanilla's `steep` test, so it would have produced no chalk at all (found by generating a test world with the noise gate off: zero chalk anywhere).
- **0.5.0:** your feedback on 0.4.0.
  - **Ground and stone: replace, don't add.** All disks (sandy soil, red moss), NS cliffs, rocks and block features are gone. Instead Still Life's own terracotta rock is replaced in place by Nature's Spirit stone (see 'Geology').
  - **Wetlands thinned** to about 70-80% of Nature's Spirit's density (own copies of the features with a run-chance in front).
  - **River plants added:** sedge, cattails, tall sedge, azolla, lilies and bank flowers in Still Life's 10 river biomes.
  - Unchanged from 0.4.0: trees on Still Life shapes (joshua stays NS's own), wisteria colours, scoped species, fallen logs, no beach grass, no maple, no frosty variants, no snow/ice features.

## Geology (0.5.0): terracotta replaced in place

Details, tables and every changed file: `reports/<edition>/geology.md`. In short:

- **What Still Life does:** its surface rule paints the rock under the surface by noise "regimes"; about 36% of the rock is sedimentary and 56% of that was plain terracotta with six orange-terracotta bands at fixed heights, plus light-gray terracotta in light plutons. That is roughly **one fifth of all exposed rock, in every biome**. Its cliff, boulder and slope features copy or test for it.
- **What this does:** rewrites that rule (a full copy of Still Life's `noise_settings/overworld.json`, generated from the jar) so the terracotta region becomes Nature's Spirit stone, in the same places and at the same heights, with a palette per biome class:
  - **warm** (deserts, shrublands, savannas, tropics): kaolin banded with orange kaolin at Still Life's heights, chert and travertine;
  - **painted** (Still Life's painted badlands): kaolin in orange/white/yellow bands, a little chert;
  - **mediterranean**: travertine, chert, terra-rossa kaolin (no bands);
  - **cold** (boreal, alpine, arctic): grey kaolin, travertine, pale banded kaolin (no warm colours);
  - **default** (temperate and the rest): travertine, chert, pale banded kaolin.
  The light-gray terracotta plutons become light-gray kaolin, the buried-woods floor brown kaolin.
- **Chalk cliffs, beach only (0.5.1):** white chalk in columns whose surface is at y 72 or higher (beach ground is normally y 62-68, so this is a headland or cliff), only in the five beach biomes (temperate, dry temperate, humid temperate, warm temperate, Mediterranean), only where the rock is not igneous and in half of the noise provinces. Measured on a generated coast: about 3% of temperate-beach columns reach y 72, and chalk showed up in 31 of 2,704 chunks, about 2,000 exposed blocks. `min_surface_y` (taller cliffs, fewer) and `min` (rarer provinces) in `tools/geology.json` tune it; the sand/grass cap stays on top and the white rock shows in the exposed face.
- **Kept consistent:** the 17 Still Life features that place or test for terracotta (cliff painter, boulders, slope patches, snow/seagrass/calcite/magma/cocoon lists) were extended to the new blocks, and the carver tags now include them so caves and ravines cut through the new rock.
- **Not done:** the legacy `overworld_old` preset, and vanilla's built-in badlands bands that `scorched_caves` uses (they are code, not data).
- **Consequence:** this overrides Still Life's `noise_settings/overworld.json`, so after a Still Life update the generator must be re-run (`python tools/generate.py all`); it stops with a message if Still Life's rule no longer has the expected shape.

## Fallen logs

Still Life's fallen logs copy the bark stand-in of the trees around them (pale oak log = douglas fir, stripped dark oak = fir, stripped pale oak = aspen, dark oak = larch, mangrove = mahogany, ...). Per biome, a fallen log whose bark block is used **only by replaced trees** in that biome is swapped for a fallen log made of that species' NS log; same `fallen_tree` config and placement, only the block changes (several species sharing a bark block: random pick). Where an unreplaced tree (spruce, oak, acacia, birch, beech, pine, balsa, maple) uses the same bark, Still Life's own fallen log stays. Result: **25 of 93** fallen-log placements swapped, in 18 biomes. Mechanism: `neoforge:remove_features` (Still Life's feature) plus `neoforge:add_features` (ours). Biome by biome table: `reports/<edition>/fallen_logs.md`. There are no fallen redwood, sugi, cedar or olive logs because Still Life's bark stand-ins for those are shared with unreplaced trees in the same biomes.

## Plants (curated)

`tools/vegetation.json` has an `allow` list instead of everything:
- **Wetland (6 features, thinned):** cattails and sedge grass in water (70% of chunks run them), sedge grass (70%), azolla and extra water lilies (75%), tall sedge (80%), lotus (unchanged, already rare), in the three wetland sets.
- **Rivers (10 river biomes), sparse since 0.5.1:** each entry is a copy of the Nature's Spirit feature with fewer attempts per patch (30-35%) and a wider spread (7-9 blocks), so plants come as scattered singles and small groups rather than clumps: sedge in the river bed (1 run per chunk), cattails (1.5), sedge grass (1), tall sedge (1); mild-climate rivers (temperate, warm temperate, Mediterranean, steppe, savanna, tropical rainforest) also get azolla (5% of chunks), water lilies (20%) and Nature's Spirit's own river-bank flowers (2 runs: lily of the valley, bleeding heart, anemone, hibiscus). Same test river as 0.5.0: sedge 287 -> 41, cattails 92 -> 22, tall sedge 48 -> 8, azolla 408 -> 164 (before the last azolla cut to 5%), per 70 river chunks. Numbers are in `rivers` of `tools/vegetation.json`; one line each to tune.
- **Five single-biome plants:** bluebell/iris flowers in temperate rainforests, heather/allium flowers in boreal forest, bluet/gardenia flowers in tropical forests, anemone/iris/hibiscus in Mediterranean and arid shrubland, desert turnips in true deserts. At Nature's Spirit's own density.
- **Gone since 0.4.0:** succulents and the red tundra plants (they only grow on sandy soil / red moss, whose disks were removed), all NS cliffs/rocks/blocks. No beach grass, no grass or fern patches.

## Part A: Nature's Spirit without TerraBlender

Built from Team Hibiscus's `1.21.1` branch (commit `7934d93`, version `2.2.5-1.21.1`). Changes: the five `Regions.register` calls and the one `SurfaceRuleManager.addSurfaceRules` call, the `terrablender` package (10 classes), the TerraBlender dependency in `build.gradle`/`gradle.properties`/`neoforge.mods.toml`, version `2.2.5-1.21.1-notb`. Nothing else: modid and registry ids unchanged, `NSSurfaceRules` and `SurfaceBuilderMixin` kept.

Verified: against your original jar only the 10 removed classes, `NatureSpirit.class`, `neoforge.mods.toml` and the manifest differ (the other 7,381 entries are byte-identical); no `terrablender` string anywhere in the jar; a NeoForge 21.1.255 run with the full mod set and no TerraBlender loaded 1,902 blocks (771 Nature's Spirit) and ran a dedicated server.

## Part B: how it works

One built-in data pack, always on, at `Position.TOP` (modelled on Nature's Spirit's `addPackFinders`), plus one file in the mod's own `data/` (the noise settings with the rock rule, which must sit below FreeTerraForged's per-world preset; see 0.6.0). Everything in them is produced by `python tools/generate.py all` (stages `trees`, `vegetation`, `geology`) from the Still Life and Nature's Spirit jars plus `tools/mapping.json`, `tools/vegetation.json` and `tools/geology.json`; never hand-edit. Block states are checked against a registry dump of the real game (`gradlew runData`).

Trees: vanilla logs/wood/leaves become the species' NS blocks (stripped variants become the plain NS log), hanging-leaf decorators included; colour mixes are separate per-tree copies; the NS tree decorators (willow/wisteria vines, redwood branches and polypores, olive branches, coconuts, mahogany vines) are added on Still Life's shapes; joshua is NS's own tree; cedar's crowding check and the palm markers follow the renamed blocks. 25 tree files are overridden; the exact list and every block substitution are in `reports/<edition>/tree_swaps.md`.

## Not done / skipped

New trees or bushes in Nature's Spirit's own shapes (never, by your instruction), sapling growth, NS biomes, other addons; grass and fern patches, other flowers, cacti, mushrooms; sandy soil / red moss and anything that needs them; NS ores. Not adapted to the new trees (they tie to specific vanilla woods): vines, spanish moss, hanging vines, beehives, boulders, creaking hearts.

## Testing (honest status)

**0.7.0** (dev server, same setup and pack order as 0.6.0, eight sites of 576 chunks plus the spawn coast, about 10,000 chunks):
- Every swap shows up in its biomes at the configured share: frigid grass 25% of the tundra grass, oat and scorched grass likewise, lush ferns a third, succulents about a third of the desert bushes (all seven kinds), lavender/heather/foxglove/bluebell/bearberry clumps next to Still Life's own. Every double-tall Nature's Spirit plant (lavender, foxglove, tall oat/scorched grass, large lush fern) has exactly as many upper as lower halves. Sandy soil covers the desert floors (12,485 blocks in the xeric site).
- All 18 sapling features place (`/place feature natures_spirit:...`); willow and the 2x2 redwood need real ground, like Nature's Spirit's own.
- Offline rock check: 0 problems over 167 biomes; flint is about 6% of the chalk. Side view of the rainforest hills: the rock coat changes colour by surface height in large smooth zones at the remapped heights.
- Log: 0 problem lines. 2,252 "setBlock in a far chunk" lines, all from Still Life's own tree groups (`aspen_taiga` 1,563, `taiga_shield` 192, `dry_grass_*`, `mud_patch`, ...). `taiga_shield` is not touched by this mod and shows the same, and the blocked writes are tall trunks, so this is Still Life on FTF terrain, not ours (those trees lose blocks at chunk edges).
- Terracotta still exists deep underground (y -75 to 25, never at the surface): the scorched caves, whose badlands bands are code (unchanged since 0.5).
- **Look and feel, honest:** lavender is rare because Still Life itself places few rose bushes in the Mediterranean (31 rose-bush blocks in 449 chunks); heather is now more common than bluets in taiga shield because 0.5's boreal flower feature already adds heather there; the chalk only forms in the beach biome, which on the test coast is a thin strip, so it shows as a narrow white seam in the slope rather than a wide cliff (you asked for beach-only after 0.5; widening it is an open question below). Previews: `C:\dev\still-life-spirit\previews\`.

**0.6.0** (dev server, NeoForge 21.1.255, the jar set in the checklist plus your test 52 FTF preset `freeterraforged-preset.zip` and bridge config, seed 7):
- Generator against the FTF edition: all three stages pass Still Life's shape checks; offline surface-rule check 0 problems; registry report regenerated with Nature's Spirit 2.3.2 and VanillaBackport 1.2.2 (771 Nature's Spirit blocks, every substituted state valid). Built jar verified byte for byte against the generated files.
- **First build (noise settings in the TOP pack): rejected.** On a world with your client's pack order (vanilla, mod_data, FTF preset, ours) our copy shadowed FTF's preset: world height 576 instead of 1088.
- **Shipped build (noise settings in mod_data), same pack order:** 1,345 chunks around spawn (temperate rainforest coast): **no terracotta**, light-gray kaolin, travertine, chert in place, white chalk on the humid temperate beach; Nature's Spirit fir in Still Life's tree shapes, bluebells in the rainforest; `setblock` at y 1000 works (FTF height intact); 0 problem lines in the log (the one far-chunk line is Still Life's `huge_red_mushrooms`, pre-existing).
- **Not done:** a client-created world (the dev server can only emulate your client's pack order), and anything beyond the spawn region (other palettes, wetlands, palms, fallen logs). Same checklist as before applies.

**0.5.1** (same method, same 2,304 chunks around spawn, seed 7; the spawn region is temperate with a lot of coast):
- **Chalk, found broken in 0.5.0:** with the noise gate removed, the 0.5.0 rule produced no chalk anywhere, including 1,032 forest chunks. Removing only the `steep` requirement made chalk appear everywhere it was allowed, so `steep` was the culprit: Still Life's terrain basically never has a 4-block step within 2 blocks, and vanilla's test also only flags cliffs facing one direction. Replaced by "column surface at least y 72, beach biomes only".
- **Chalk now:** 31,487 chalk blocks in 31 of 2,704 chunks; 92% of them are in beach-biome columns (the rest are within a block or two of the biome border, where the surface rule's biome lookup is fuzzy); about 2,000 blocks have an exposed face. Not looked at visually.
- **Rivers (70 river chunks):** sedge 287 -> 41, cattails 92 -> 22, tall sedge 48 -> 8, azolla 408 -> 164 (then cut further to 5% of chunks in the final build, not re-measured), lilies 31 -> 27, bank flowers 4-8. 0 problem lines in the log.

**0.5.0**, dev server with exactly the jar set in the checklist (no TerraBlender), seed 7:
- Boots with the pack enabled and **0** problem lines in the log (the zero-weight warnings and mixin notices are pre-existing and unchanged).
- Two fresh worlds, each generating the same 2,304 chunks around spawn (a temperate region: mixed wood forest, coniferous woodlands, temperate and sparse rainforest, beaches, a river): **no terracotta anywhere**; chert, light-gray kaolin and travertine in the expected places. First pass, rivers: azolla 665 vs cattails 6 blocks, so the river entries were retuned; second pass: sedge 287, cattails 92, tall sedge 48, azolla 408, lilies 31 in the 70 river chunks, plus bank flowers.
- Offline check of the generated surface rule (`tools/dev/geology_check.py`, 3,000 random cases for each of the 167 biomes): always returns a block, never terracotta, each class only uses its own palette, chalk only where the rule allows it (re-run for 0.5.1 with the beach-only rule: 0 problems).
- **Not seen by me in a generated world (0.5.0 and 0.5.1):** the warm, painted, Mediterranean and cold palettes, the thinned wetlands (no wetland biome in the area), scoped species, fallen logs in real biomes. Per your instruction I did not hunt for them; `reports/test_checklist.md` lists what to look for.
- Earlier versions: 0.3.0 generated 9,216 chunks with 0 problem lines (almost all ocean); about 3,300 tree placements without a crash.

## Open questions / watch for

0. **(0.7)** Chalk: keep beach-only (narrow seams on thin beaches), or let it continue one biome inland in coastal biomes (coastal temperate rainforest) at low heights so it forms whole white headlands? Lavender: leave rare (Still Life's rose-bush rate) or raise it? Heather in taiga shield: drop the swap there, since 0.5's flower feature already adds heather?

1. **Palette taste:** are chert (striped orange-brown) and light-gray kaolin too frequent in temperate hills? Each palette is five lines in `tools/geology.json` (zone boundaries and blocks).
2. **Chalk frequency:** `chalk.min_surface_y` (72 now: beach ground is y 62-68; raise for fewer, taller cliffs, lower for more) and `chalk.min` (0.0 now: half of the noise provinces; raise for rarer). If your beaches turn out to have almost no raised ground, lowering `min_surface_y` to about 68 is the first thing to try.
3. **Sandy soil / succulents:** to get them back without disks, Still Life's own desert surface patches (coarse dirt, packed mud) could be re-skinned as sandy soil the same replace-in-place way. Not done; say if you want it.
4. **Wetland and river density** are config lines (`keep`, `runs`); tell me which feature in which biome.
5. **Joshua density**, **redwood decorators** and **palo verde / saxaul looks** are untested visually.
6. `/locate biome` on Still Life's noise is extremely slow (4.5 minutes for one biome).

## Housekeeping

- Installed via `winget`: Git, Python 3.12, Microsoft OpenJDK 21 (the Nature's Spirit repo pins its Gradle daemon to that vendor).
- During the first rebuild I stopped every running `java` process once, which would have closed a Minecraft or IDE if one was open. Later cleanups only touched my own test processes.
- Dev work is in `C:\dev\still-life-spirit\` (outside OneDrive), with `naturespirit-src` (branch `notb`) and `still_life_spirit`.
- To regenerate (per edition, `ftf` or `lithosphere`): jars in `libs/common` and `libs/<edition>`, `gradlew runData`, `python tools/generate.py all --edition <edition>`, `gradlew build -Pedition=<edition>`, `python tools/dev/verify_modjar.py --edition <edition>`. Generated reports are in `reports/<edition>/`.
