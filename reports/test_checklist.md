# Test checklist (version 0.5.1)

Everything here is for you to check in game. What's new since 0.5.0: the chalk bullet in section 5 and the river bullet in section 6; sections 5 and 6 as a whole are new since 0.4.0.

## 0. Set up the instance

NeoForge **21.1.255**. Put these jars in `mods/` and **remove every older `still_life_spirit` jar** (same mod id). No TerraBlender, no other biome/terrain mods.

| jar | where from |
|---|---|
| `natures_spirit-2.2.5-1.21.1-notb.jar` | `dist/` (the TerraBlender-free build) |
| `still_life_spirit-0.5.1.jar` | `dist/` |
| `still-life-0.3-1.21.1[UNOFFICIAL BACKPORT].jar` | your jar |
| `lithosphere-1.8.2.jar` | your jar |
| `VanillaBackport-neoforge-1.21.1-1.1.7.10.jar` + `Platform-neoforge-1.21.1-1.3.3.jar` | your jars |
| `moredensityfunctions-neoforge-1.21.1-2.3.0.jar` | your jar |

**Before creating the world**, set every key under `[datapack]` in `config/natures_spirit-common.toml` to `false` (11 of them) and use a **new world** (the surface rule and biome modifiers only apply to newly generated chunks).

## 1. Launch and datapack

- [ ] The game reaches the main menu and a new world loads.
- [ ] `/datapack list enabled` shows `mod/still_life_spirit:resourcepacks/still_life_spirit (built-in)`.
- [ ] `logs/latest.log` has no `Failed to parse`, `Unknown`, `Couldn't`, `feature order cycle` or crash report.
- [ ] Known and **not ours**: `Detected setBlock in a far chunk ... still_life:pf_foliage/groups/huge_red_mushrooms` and `.../ground/dry_grass_*`; `Found 0 weight` warnings; mixin "Error loading class" notices.

## 2. Trees: `/place feature still_life:cf_foliage/trees/<name>`

Stand on dirt or grass. Everything is **Nature's Spirit** wood and leaves in **Still Life's shape**.

| `<name>` | trunk / leaves | extra to look for |
|---|---|---|
| `aspen`, `aspen_large` | aspen log; aspen leaves, about 1 in 4 trees yellow | one colour per tree |
| `aspen_dead` | aspen log, no leaves | |
| `fir`, `fir_large`, `douglas_fir`, `douglas_fir_large` | fir | |
| `douglas_fir_dead` | fir wood | |
| `coast_redwood`, `coast_redwood_small` | redwood | NS redwood branches and shelf polypores (own ground type only) |
| `cypress` | cypress | the Mediterranean cypress |
| `larch` | larch | |
| `mahogany`, `mahogany_large` | mahogany | NS vines on the leaves |
| `olive`, `olive_large` | olive | NS olive branches |
| `willow`, `willow_dead` | willow | NS willow vines + hanging willow leaves |
| `cedar` | cedar | |
| `joshua_tree` | Nature's Spirit's own joshua tree (your earlier decision) | |
| `palm_trunk`, `palm_crown` | coconut | full crowns (see section 4) |
| `juniper` | sugi | (rough match) |
| `mopane` | ghaf | (rough match) |
| `pink_trumpet_tree` | wisteria log; **pink (2 in 5), white, purple or blue wisteria leaves, one colour per tree** | NS wisteria vines in the matching colour |

**Still Life's own, deliberately:** `maple`, `buried_maple`, `bald_cypress`. **Never used:** frosty leaf variants and Nature's Spirit's own tree shapes (except the joshua you asked for).

- [ ] Leaves don't decay (wait a minute, or `/gamerule randomTickSpeed 100`; F3 shows `distance` below 7).
- [ ] No leftover vanilla leaves/logs on the swapped trees.

## 3. New species on Still Life shapes (biome-scoped)

- [ ] **Aspen shrubs** (aspen leaves, some yellow) in aspen parkland, aspen prairie, aspen swamp, aspen taiga and aspen woods, where Still Life had birch bushes.
- [ ] **Palo verde** instead of acacia trees and shrubs in semi-arid deserts (and wooded semi-arid desert) and desert wetlands. Savanna acacias stay acacia.
- [ ] **Saxaul** wood on the dead trees in the desert biomes.

## 4. Palms, fallen logs, forest floor

- [ ] **Palms** in tropical beach, floodplain, monsoon forest, tropical wetlands, tropical rainforest, humid subtropical woodlands have complete crowns, also near chunk edges.
- [ ] **Fallen logs** are Nature's Spirit logs in 18 biomes (full table: `reports/fallen_logs.md`). Biomes with unreplaced trees keep their vanilla fallen logs.
- [ ] **Leaf litter and podzol / coarse dirt / rooted dirt patches** appear under the new trees.

## 5. Rock: the terracotta is gone (new, fresh chunks)

Walk or fly along cliffs, mountain sides and bare slopes. Still Life's terracotta, which used to show up in every biome, is now Nature's Spirit stone; nothing is added on top of the terrain.

- [ ] **No terracotta** on cliffs and slopes anywhere (a stray block of it somewhere would be worth a note with the biome).
- [ ] **Temperate and most other biomes (default):** grey-tan **travertine**, striped **chert**, and pale banded **light-gray / white kaolin**.
- [ ] **Deserts, shrublands, savannas, tropics (warm):** **kaolin** (terracotta-coloured) with **orange kaolin bands** at the same heights as before (y 75-80, 90-95, 102-109, 117-123, 128-133, 140-145), plus chert and travertine.
- [ ] **Painted badlands** (painted_arid_desert, painted_basin, painted_peaks, painted_xeric_shrubland, snowy_painted_peaks): kaolin banded in orange, white and yellow.
- [ ] **Mediterranean biomes:** travertine, chert, kaolin, no bands.
- [ ] **Boreal, alpine, arctic (cold):** grey kaolin, travertine, pale banded kaolin; no warm orange.
- [ ] Zones are big smooth regions (hundreds to thousands of blocks), not round splotches. Tell me if one rock dominates too much anywhere.
- [ ] **Caves and ravines** cut through the new rock normally (no walls of rock stopping them at a chert/kaolin/travertine boundary).
- [ ] **Boulders and cliff-side ground** continue the same rock (no terracotta boulders; a ground patch next to a chert cliff is chert, not stone).
- [ ] **Chalk cliffs, beach only and rare:** white chalk in the exposed rock of raised ground (y 72 and up) in the five beach biomes (temperate, dry temperate, humid temperate, warm temperate, Mediterranean): headlands and cliffs next to a beach, from the waterline up, with sand or grass on top. **No chalk inland, on forest or prairie slopes.** Most beaches are flat (ground y 62-68) and get none; the dev test coast had it in about 1 chunk in 90. If you never see any, lower `chalk.min_surface_y` in `tools/geology.json` (72 now, try 68); if it is too common, raise it.
- [ ] Snow does not settle wrongly on the new rock; seagrass still grows on the seabed where the rock is exposed.

## 6. Plants

- [ ] **Wetlands** (marsh, swamp, fen, bog, mangrove, bayou ...): cattails, sedge grass, azolla, lilies, lotus, now about 20-30% sparser than 0.4.0. Tell me if still too dense or now too thin.
- [ ] **Rivers** (any `*_river` biome): now **sparse**: a few scattered sedge tufts in the river bed and on the banks, an occasional cattail group, very little tall sedge; in temperate, warm temperate, Mediterranean, steppe, savanna and tropical-rainforest rivers also an odd azolla patch, some lily pads and a few bank flowers (lily of the valley, bleeding heart, anemone, hibiscus). Desert, boreal, tundra and arctic rivers: sedge and cattails only. Should read as "a bit of life", not as banks full of plants; tell me if it is still too much or now too little, and which plant.
- [ ] **Single-biome plants:** temperate rainforests (bluebells, irises), boreal forest (heather, alliums), tropical forests (bluets, gardenias), Mediterranean/arid shrubland (anemones, hibiscus), desert turnips in true deserts.
- [ ] **Gone on purpose:** no beach grass, no succulents, no red tundra plants, no sandy-soil or red-moss patches, no NS cliffs/rocks, nothing frosty.

## 7. Report back

Anything from section 1, any rock zone / chalk / river plant / tree / palm / fallen log that looks wrong, and in which biome.
