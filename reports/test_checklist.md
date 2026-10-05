# Test checklist

Everything here is for you to check in game. Nothing in it needs the dev tools.

## 0. Set up the instance

NeoForge **21.1.255**. Put these jars in `mods/` and nothing else that touches worldgen (no TerraBlender, no other biome/terrain mods):

| jar | where from |
|---|---|
| `natures_spirit-2.2.5-1.21.1-notb.jar` | `dist/` (the TerraBlender-free build) |
| `still_life_spirit-0.1.0.jar` | `dist/` |
| `still-life-0.3-1.21.1[UNOFFICIAL BACKPORT].jar` | your jar |
| `lithosphere-1.8.2.jar` | your jar |
| `VanillaBackport-neoforge-1.21.1-1.1.7.10.jar` + `Platform-neoforge-1.21.1-1.3.3.jar` | your jars |
| `moredensityfunctions-neoforge-1.21.1-2.3.0.jar` | your jar |

**Before creating the world**, switch off Nature's Spirit's modified-vanilla datapacks. Launch once so the config exists, quit, then in `config/natures_spirit-common.toml` set every key under `[datapack]` to `false` (11 of them: `vanilla_trees_toggle`, `birch_forest_toggle`, `flower_forest_toggle`, `jungle_toggle`, `swamp_toggle`, `desert_toggle`, `badlands_toggle`, `mountain_biomes_toggle`, `savanna_toggle`, `dark_forest_toggle`, `windswept_hills_toggle`). Those packs are chosen when a world is created, so use a **new world** (an existing world keeps whatever it already generated).

## 1. Launch and datapack

- [ ] Game reaches the main menu and a new world loads (default world type; Still Life replaces the overworld by itself).
- [ ] `/datapack list enabled` shows `mod/still_life_spirit:resourcepacks/still_life_spirit (built-in)`.
- [ ] `logs/latest.log` has no `Failed to parse`, `Unknown`, `Couldn't`, `feature order cycle` or a crash report. (Our dev server run, 2,304 chunks plus about 3,300 tree placements, had none.)
- [ ] Known and **not** ours: `Detected setBlock in a far chunk ... currently generating: still_life:pf_foliage/groups/huge_red_mushrooms` and `.../ground/dry_grass_*`. These come from Still Life's own features (the dry-grass ones use VanillaBackport's blocks) and appear without this mod too.

## 2. Biomes (careful: `/locate biome` is very slow here)

On Still Life's noise, `/locate biome` took **4.5 minutes** in my test for `temperate_marsh` and freezes the server while it runs. Better: fly around in creative and check where you are with

`/execute if biome ~ ~ ~ #still_life_spirit:sets/wetland_temperate`

(`Test passed` = you are in that set). The sets exist as tags: `wetland_temperate`, `wetland_cold`, `wetland_warm`, `tropical_forest`, `savanna`, `desert_core`, `shrub_arid`, `mediterranean`, `arid_highlands`, `temperate_forest`, `temperate_rainforest`, `boreal_forest`, `snowy_forest`, `grassland_temperate`, `tundra`, `alpine_meadow`, `beach_warm`. Their members are listed in `reports/vegetation_plan.md`, appendix A. If you do want `/locate`, pick a common biome (`still_life:temperate_forest`, `still_life:prairie`) and wait.

## 3. Trees: `/place feature still_life:cf_foliage/trees/<name>`

Stand on dirt or grass and run it for each name. Everything should be **Nature's Spirit** wood and leaves in **Still Life's shape**. Repeat the colour-varying ones 6 to 10 times.

| `<name>` | trunk / leaves | extra to look for |
|---|---|---|
| `aspen`, `aspen_large` | aspen log; **aspen leaves, about 1 in 4 trees yellow aspen** | colour differs per tree, never speckled |
| `aspen_dead` | aspen log, no leaves | |
| `fir`, `fir_large`, `douglas_fir`, `douglas_fir_large` | fir log, fir leaves | |
| `douglas_fir_dead` | fir wood, no leaves | |
| `coast_redwood`, `coast_redwood_small` | redwood log/wood, redwood leaves | NS redwood branches and shelf polypores. These two only grow on their own ground type; if `/place` says it could not place, that is Still Life's rule, same as before (0 of 120 for `coast_redwood` with or without this mod) |
| `cypress`, `bald_cypress` | cypress log/wood, cypress leaves | `bald_cypress` is picky about ground too |
| `larch` | larch | |
| `maple`, `buried_maple` | maple log; **red, orange or yellow maple leaves, equal mix, one colour per tree** | podzol/coarse-dirt ring at the base. `buried_maple` needs its own ground type |
| `mahogany`, `mahogany_large` | mahogany log, mahogany leaves (also hanging) | NS vines on the leaves |
| `olive`, `olive_large` | olive wood, olive leaves | NS olive branches (`olive_large` needs its own ground type) |
| `willow`, `willow_dead` | willow log, willow leaves | **NS willow vines** hanging down, plus the hanging willow leaves from Still Life's shape |
| `cedar` | cedar | trees keep their spacing (the crowding check now follows cedar logs) |
| `joshua_tree` | **Nature's Spirit's own joshua tree** (not Still Life's shape, by your decision) | works on sand, red sand, dirt and grass in my test |
| `palm_trunk` then `palm_crown` | coconut log/wood, coconut leaves | coconuts under the crown. Palms are two-step in Still Life; check them in a real beach/tropical biome rather than with `/place` |
| `juniper` | sugi log, sugi leaves | (rough match) |
| `mopane` | ghaf log, ghaf leaves | (rough match) |
| `pink_trumpet_tree` | wisteria log, pink wisteria leaves | NS wisteria vines |

- [ ] **Leaves don't decay.** After placing, wait a minute or two (or use `/gamerule randomTickSpeed 100`). Leaves should stay. F3 on a leaf shows `distance` below 7 and `persistent: false`.
- [ ] No vanilla oak/spruce/jungle/etc. leaves or logs left on these trees (apart from `fallen/` and `snowy/` trees and unlisted species, which are intentionally untouched).
- [ ] Tell me anything that looks wrong: floating blocks, vines inside the crown, odd colours, trees that look cut off.

## 4. Vegetation in fresh chunks

Fly to **newly generated** chunks (already generated chunks keep their old content). In each biome set look for the new plants. Full list per feature: `reports/vegetation_plan.md`.

- [ ] **Wetlands** (marsh, fen, bog, mire, swamp, wetlands, flooded grassland): cattails at the water edge, sedge grass (also in shallow water), azolla on mud, extra lily pads. **Warm wetlands / tropical forest ponds**: lotus. **Warm beaches**: beach grass.
- [ ] **Mediterranean**: lavender, carnations and poppies. **Alpine meadows / grassland / alpine heath**: heather and golden-wilds flowers.
- [ ] **Temperate and temperate rain forests**: gardenias, bluebells, flaxen ferns, lush ferns. **Boreal, snowy forest, tundra**: heather, alliums, frigid grass.
- [ ] **Savanna, shrub, desert, arid highlands**: scorched/xeric/oat grass, desert wildflowers, **desert turnips**, alluaudia (desert/savanna), silverbush (mediterranean/shrub).
- [ ] Grass patches are everywhere on top of Still Life's own grass (as you wanted). Tell me where it looks overgrown: `reports/vegetation_plan.md` ("Overgrowth notes") lists the broadest ones.
- [ ] **Not added, on purpose:** succulents and tundra red vegetation (need NS-only ground), cactus patches, polypore/shiitake mushrooms (NS has no placed features for them).

## 5. Report back

Anything from section 1 (crash, error lines other than the known two), plus any tree or plant that looks wrong, and where.
