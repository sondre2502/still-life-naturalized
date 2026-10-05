# Summary

Personal-use only. Nature's Spirit is "All Rights Reserved" (its `mods.toml` says so, and the upstream repo has no LICENSE file, so the "MIT" in the brief could not be confirmed). Nothing here should be published or shared.

## Delivered

| file | what |
|---|---|
| `dist/natures_spirit-2.2.5-1.21.1-notb.jar` | Part A: Nature's Spirit without TerraBlender |
| `dist/still_life_spirit-0.3.0.jar` | Part B, **current** (modid `still_life_spirit`) |
| `dist/older/` | superseded: `0.1.0` (trees + 51 ground plants), `0.2.0` (trees only). Do not install alongside 0.3.0 |
| `dist/natures_spirit-notb.patch` | the exact source change behind the Part A jar |
| `still_life_spirit/` | Part B source, generator (`tools/`), reports, git history |
| `reports/` | `tree_swaps.md`, `fallen_logs.md`, `vegetation_plan.md`, `test_checklist.md`, this file |

## Version history

- **0.1.0:** replaced trees, joshua, NS tree decorators, plus 51 Nature's Spirit plant features.
- **0.2.0:** trees only (all vegetation removed).
- **0.3.0 (current):** your latest requests.
  - **Maple and buried maple removed** from the swap (Still Life's own trees again).
  - **`bald_cypress` removed** from the swap (Still Life's own again); the NS cypress stays only on the Mediterranean `cypress`.
  - **Palm crowns fixed.** Cause: Still Life finishes palm crowns with a *separate* placed feature (`palm_crown`, plus `palm_crown_additional`) whose placement scans upward for the `oak_wood` markers that `palm_trunk` places. I had renamed the markers to `coconut_wood` in the tree files but not in those two placement files, so the finishing pass never found a palm (palms near chunk edges: no crown, or half a crown). Both files now look for the renamed marker. In a sky-platform test (80 runs of Still Life's palm group), runs where the crown pass succeeded went from 40 (original placement restored) to 63 with the fix.
  - **Forest-floor effects repaired** (not asked for, but the same kind of breakage): leaf litter and the podzol / coarse dirt / rooted dirt patches only fire where *vanilla* logs/leaves are overhead, so they had stopped appearing under every replaced tree. The 5 files now also accept the NS logs/wood/leaves of the replaced species (originals kept).
  - **Fallen logs** (see below).
  - **A small set of Nature's Spirit plants** (see below).

## Fallen logs (new)

Still Life's fallen logs copy the bark stand-in of the trees around them (pale oak log = douglas fir, stripped dark oak = fir, stripped pale oak = aspen, dark oak = larch, mangrove = mahogany, ...). Per biome, a fallen log whose bark block is used **only by replaced trees** in that biome is swapped for a fallen log made of that species' NS log; same `fallen_tree` config and placement, only the block changes (several species sharing a bark block: random pick). Where an unreplaced tree (spruce, oak, acacia, birch, beech, pine, balsa, and now maple) uses the same bark, Still Life's own fallen log stays. Result: **25 of 93** fallen-log placements swapped, in 18 biomes (coastal/old-growth/sparse/plain temperate rainforest, their highlands and wetlands, humid temperate beach, coniferous woodlands, aspen woodlands/taiga, cold taiga and clearings, larch woodlands, wooded highlands, Mediterranean wooded highlands, tropical and old-growth tropical rainforest). Mechanism: `neoforge:remove_features` (Still Life's feature) plus `neoforge:add_features` (ours). Biome by biome table: `reports/fallen_logs.md`. There are no fallen redwood, sugi, cedar or olive logs because Still Life's bark stand-ins for those are shared with unreplaced trees in the same biomes.

## Plants (new, curated)

`tools/vegetation.json` now has an `allow` list instead of everything:
- **Wetland (8 features):** cattails, sedge grass, tall sedge grass, sedge grass in water, azolla, extra water lilies, lotus (lotus limited to the three wetland sets), and beach grass on warm beaches. Targets: the 22 marsh/fen/bog/mire/swamp/wetland/flooded biomes (+ 9 warm beaches for beach grass).
- **Five single-biome plants:** bluebell/iris flowers in temperate rainforests, heather/allium flowers in boreal forest, bluet/gardenia flowers in tropical forests, anemone/iris/hibiscus in Mediterranean and arid shrubland, desert turnips in true deserts. All at Nature's Spirit's own density.
- **Nothing else:** no grass or fern patches, no other flowers. 7 biome modifiers. To trim: delete a line from `allow`; to add one, add it with the biome sets you want.

## Part A: Nature's Spirit without TerraBlender

Built from Team Hibiscus's `1.21.1` branch (commit `7934d93`, version `2.2.5-1.21.1`). Changes: the five `Regions.register` calls and the one `SurfaceRuleManager.addSurfaceRules` call, the `terrablender` package (10 classes), the TerraBlender dependency in `build.gradle`/`gradle.properties`/`neoforge.mods.toml`, version `2.2.5-1.21.1-notb`. Nothing else: modid and registry ids unchanged, `NSSurfaceRules` and `SurfaceBuilderMixin` kept.

Verified: against your original jar only the 10 removed classes, `NatureSpirit.class`, `neoforge.mods.toml` and the manifest differ (the other 7,381 entries are byte-identical); no `terrablender` string anywhere in the jar; a NeoForge 21.1.255 run with the full mod set and no TerraBlender loaded 1,902 blocks (771 Nature's Spirit) and ran a dedicated server.

## Part B: how it works

One built-in data pack, always on, at `Position.TOP` (modelled on Nature's Spirit's `addPackFinders`). Everything in it is produced by `python tools/generate.py trees` and `... vegetation` from the Still Life and Nature's Spirit jars plus `tools/mapping.json` and `tools/vegetation.json`; never hand-edit. Block states are checked against a registry dump of the real game (`gradlew runData`).

Trees: vanilla logs/wood/leaves become the species' NS blocks (stripped variants become the plain NS log), hanging-leaf decorators included; colour mixes are separate per-tree copies; the NS tree decorators (willow/wisteria vines, redwood branches and polypores, olive branches, coconuts, mahogany vines) are added on Still Life's shapes (`ns_decorators` to turn off); joshua is NS's own tree; cedar's crowding check and the palm markers follow the renamed blocks. 25 tree files are overridden (`aspen` and `aspen_large` each pick between two colour copies, 4 generated copies in total); the exact list and every block substitution are in `reports/tree_swaps.md`.

## Not done / skipped

Ground/surface rules, new trees or bushes, sapling growth, NS biomes, other addons; all grass and fern patches, the other flowers, succulents, cacti, mushrooms (no NS placed features exist for them). Not adapted to the new trees (they tie to specific vanilla woods): vines, spanish moss, hanging vines, beehives, boulders, creaking hearts.

## Testing (honest status)

On a NeoForge 21.1.255 dev server with exactly the jar set above (no TerraBlender):
- **0.3.0 loads cleanly:** fresh world, the pack enabled, **0** problem lines in the log, including the `remove_features`/`add_features` modifiers and all generated features; 9,216 chunks generated with 0 problem lines. **But that area was almost entirely ocean for the test seed**, so it proves loading and no crashes, not what appears on land.
- Palm second pass: see above (sky-platform test).
- Earlier versions (same tree pack): about 3,300 tree placements with no crash; 67 far-chunk messages all from Still Life's own `huge_red_mushrooms` / `dry_grass_*` features.
- **Not observed by me, so yours to check:** fallen logs in real rainforest/taiga chunks, leaf litter and podzol under the new trees, the wetland and flower plants in their biomes, palms in real beach/tropical chunks, leaf decay, and how everything looks. Per your instruction I stopped pregenerating and testing and left that to you; the checklist says what to look for.

## Open questions / watch for

1. **Decorators** (maple's ring is gone with maple): keep NS's extras on the remaining trees, or leaf/wood swaps only?
2. **Plant density:** wetland features run at Nature's Spirit's marsh density in all 22 Still Life wetland biomes; if cattails/lotus feel heavy, say which and I will trim the `allow` list or biome sets.
3. **Fallen logs:** all douglas-fir and fir logs become the same NS fir log; no redwood fallen logs (see above). Tell me if you want some of the "left alone" biomes swapped anyway.
4. **Joshua density** and **redwood decorators** (they assume NS's own trunk layout) are untested visually.
5. `/locate biome` on Still Life's noise is extremely slow (4.5 minutes for one biome).

## Housekeeping

- Installed via `winget`: Git, Python 3.12, Microsoft OpenJDK 21 (the Nature's Spirit repo pins its Gradle daemon to that vendor).
- During the first rebuild I stopped every running `java` process once, which would have closed a Minecraft or IDE if one was open. Later cleanups only touched my own test processes.
- Dev work is in `C:\dev\still-life-spirit\` (outside OneDrive), with `naturespirit-src` (branch `notb`) and `still_life_spirit`.
- To regenerate: jars in `libs/`, `gradlew runData`, `python tools/generate.py trees`, `python tools/generate.py vegetation`, `gradlew build`.
