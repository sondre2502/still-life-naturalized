# Test checklist (version 0.8.0, Still Life: Naturalized)

Everything here is for you to check in game. 0.6.0 was 0.5.1 renamed and moved to the FreeTerraForged edition of Still Life and stock Nature's Spirit 2.3.2 (sections 0 and 1). New in 0.7.0: section 8 (plant swaps, desert floor, saplings), the band and flint bullets in section 5, and two editions (section 0). New in 0.8.0: section 9 (beach grass, season textures, seasonal maple and red shrub, shelf mushrooms); Ecliptic Seasons in both instances.

## 0. Set up the instance

NeoForge **21.1.255 or newer** (your test 52 runs 21.1.262). Put these jars in `mods/` and **remove every `still_life_spirit` jar and the `natures_spirit-...-notb` jar** (the game refuses to start with the old one next to this). No TerraBlender, no Lithostitched (with either of them Nature's Spirit adds its own biomes again; the game warns), no other biome/terrain mods.

Pick the edition that matches the instance (only one can be installed; both are in your desktop `mods` folder and in `build/libs/`):

**FreeTerraForged instance (like test 52)**

| jar | where from |
|---|---|
| `natures_spirit-2.3.2-1.21.1.jar` | the normal Nature's Spirit download (no fork needed any more) |
| `still_life_naturalized-0.8.0-ftf.jar` | this project |
| `still_life-0.3-ftf-1.21.1.jar` + `stilllife_ftf_bridge-1.0.0.jar` | your jars |
| `freeterraforged-1.0.0014.jar` | your jar |
| `VanillaBackport-neoforge-1.21.1-1.2.2.jar` + `Platform-neoforge-1.21.1-1.4.2.jar` | your jars |

**Lithosphere instance (like tests 42, 43, 50)**

| jar | where from |
|---|---|
| `natures_spirit-2.3.2-1.21.1.jar` | replaces `natures_spirit-2.2.5-1.21.1-notb.jar` |
| `still_life_naturalized-0.8.0-lithosphere.jar` | this project; replaces `still_life_spirit-0.5.1.jar` |
| `still-life-0.3-1.21.1[UNOFFICIAL BACKPORT].jar` + `lithosphere-1.8.2.jar` + `moredensityfunctions-neoforge-1.21.1-2.3.0.jar` | your jars |
| `VanillaBackport` + `Platform` | your jars (1.1.7.10 + 1.3.3/1.4.x as in those instances) |

**Before creating the world**, set every key under `[datapack]` in `config/natures_spirit-common.toml` to `false` (13 of them in 2.3.2: the 11 from before plus `taiga_toggle` and `plains_toggle`) and use a **new world** (the surface rule and biome modifiers only apply to newly generated chunks). Create it with the FreeTerraForged world type as usual.

## 1. Launch and datapack

- [ ] The game reaches the main menu and a new world loads.
- [ ] `/datapack list enabled` shows `mod/still_life_naturalized:resourcepacks/still_life_naturalized (built-in)` (with FTF: also `file/freeterraforged-preset.zip`) and, with Ecliptic Seasons, `.../still_life_naturalized_seasonal (built-in)`.
- [ ] **FTF edition only:** mountains still reach FreeTerraForged heights (well above y 512). If the world looks cut off at y 511, the rock rule ended up shadowing FTF's preset: tell me.
- [ ] **Lithosphere edition only:** the terrain looks like your Lithosphere worlds did with 0.5.1 (same noise settings, only the rock blocks differ).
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
- [ ] **Fallen logs** are Nature's Spirit logs in 18 biomes (full table: `reports/<edition>/fallen_logs.md`). Biomes with unreplaced trees keep their vanilla fallen logs.
- [ ] **Leaf litter and podzol / coarse dirt / rooted dirt patches** appear under the new trees.

## 5. Rock: the terracotta is gone (new, fresh chunks)

Walk or fly along cliffs, mountain sides and bare slopes. Still Life's terracotta, which used to show up in every biome, is now Nature's Spirit stone; nothing is added on top of the terrain.

- [ ] **No terracotta** on cliffs and slopes anywhere (a stray block of it somewhere would be worth a note with the biome).
- [ ] **Temperate and most other biomes (default):** grey-tan **travertine**, striped **chert**, and pale banded **light-gray / white kaolin**.
- [ ] **Deserts, shrublands, savannas, tropics (warm):** **kaolin** (terracotta-coloured) with **orange kaolin bands** at the same heights as before (y 75-80, 90-95, 102-109, 117-123, 128-133, 140-145), plus chert and travertine. These are Still Life's own band heights, which the FTF edition did not change; FTF mountains above y 145 show the plain base rock without bands, exactly where Still Life's terracotta would have been unbanded too.
- [ ] **Painted badlands** (painted_arid_desert, painted_basin, painted_peaks, painted_xeric_shrubland, snowy_painted_peaks): kaolin banded in orange, white and yellow.
- [ ] **Mediterranean biomes:** travertine, chert, kaolin, no bands.
- [ ] **Boreal, alpine, arctic (cold):** grey kaolin, travertine, pale banded kaolin; no warm orange.
- [ ] Zones are big smooth regions (hundreds to thousands of blocks), not round splotches. Tell me if one rock dominates too much anywhere.
- [ ] **Caves and ravines** cut through the new rock normally (no walls of rock stopping them at a chert/kaolin/travertine boundary).
- [ ] **Boulders and cliff-side ground** continue the same rock (no terracotta boulders; a ground patch next to a chert cliff is chert, not stone).
- [ ] **Chalk cliffs, beach only and rare:** white chalk in the exposed rock of raised ground (y 72 and up) in the five beach biomes (temperate, dry temperate, humid temperate, warm temperate, Mediterranean): headlands and cliffs next to a beach, from the waterline up, with sand or grass on top. **No chalk inland, on forest or prairie slopes.** Most beaches are flat (ground y 62-68) and get none; the dev test coast had it in about 1 chunk in 90. If you never see any, lower `chalk.min_surface_y` in `tools/geology.json` (72 now, try 68); if it is too common, raise it.
- [ ] Snow does not settle wrongly on the new rock; seagrass still grows on the seabed where the rock is exposed.
- [ ] **(0.7, FTF edition) Bands on FTF terrain:** the banded zones (orange kaolin in warm biomes, white kaolin in temperate/cold) now reach up the mountains to about y 320 instead of stopping at y 145. The lowest band (y 75-118) is the widest because FTF stretches Still Life's coastal lowlands most. Tell me if a band looks too heavy anywhere.
- [ ] **(0.7) Flint in the chalk:** thin darker chert lines across the white chalk faces every 6 blocks, broken up in places.

## 6. Plants

- [ ] **Wetlands** (marsh, swamp, fen, bog, mangrove, bayou ...): cattails, sedge grass, azolla, lilies, lotus, now about 20-30% sparser than 0.4.0. Tell me if still too dense or now too thin.
- [ ] **Rivers** (any `*_river` biome): now **sparse**: a few scattered sedge tufts in the river bed and on the banks, an occasional cattail group, very little tall sedge; in temperate, warm temperate, Mediterranean, steppe, savanna and tropical-rainforest rivers also an odd azolla patch, some lily pads and a few bank flowers (lily of the valley, bleeding heart, anemone, hibiscus). Desert, boreal, tundra and arctic rivers: sedge and cattails only. Should read as "a bit of life", not as banks full of plants; tell me if it is still too much or now too little, and which plant.
- [ ] **Single-biome plants:** temperate rainforests (bluebells, irises), boreal forest (heather, alliums), tropical forests (bluets, gardenias), Mediterranean/arid shrubland (anemones, hibiscus), desert turnips in true deserts.
- [ ] **Gone on purpose:** no succulents outside deserts, no red tundra plants, no sandy-soil or red-moss patches, no NS cliffs/rocks, nothing frosty.

## 8. Plant swaps, desert floor, saplings (new in 0.7.0)

Everything here replaces part of Still Life's own plants in the same spots; nothing is added on top. The rest stays Still Life's.

- [ ] **Mediterranean:** some rose-bush clumps are lavender instead (rare, because Still Life places few rose bushes).
- [ ] **Taiga, tundra, bog:** heather clumps (mostly purple, some red and white) where bluets were; bearberry mats (red, some purple and green) where sweet berry bushes were.
- [ ] **Temperate forests and rainforests:** some peony clumps are foxglove; some lily-of-the-valley clumps are bluebells; in the rainforests a third of the ferns are the broader lush fern (same green tint).
- [ ] **Grass:** about 1 in 4 tufts are frigid grass (tundra, alpine, arctic), oat grass (prairie, steppe) or scorched grass (savanna, dry scrub); they keep their own colour, so they read as mixed tufts. Forest and wetland grass is untouched.
- [ ] **Deserts and desert scrub:** the darker desert-floor patches are sandy soil instead of coarse dirt; cacti, dead bushes and grass still grow on them; about a third of the dead bushes are now succulents.
- [ ] **Saplings:** plant a Nature's Spirit aspen, fir, larch, cypress, olive, willow, cedar, mahogany, wisteria, sugi, ghaf or palo verde sapling and bonemeal it: it grows the same Still Life shape as the wild trees. 2x2 redwood saplings grow the big coast redwood. Coconut, joshua, maple and saxaul still grow Nature's Spirit's own trees.
- [ ] **Too much or too little:** each swap is one line in `tools/swaps.json` (the share); tell me which.

## 9. Beach grass, seasons, shelf mushrooms (new in 0.8.0)

Needs Ecliptic Seasons (to jump between seasons use Ecliptic Seasons' `/ecliptic solar set ...` command; it is listed by tab-completion). Set graphics to Fancy for the leaf looks.

- [ ] **Beach grass:** on temperate, warm, dry, Mediterranean, humid temperate and taiga beaches, part of the grass on the dune tops is beach grass (short and some tall). None on arctic, snowy, tundra or tropical beaches.
- [ ] **Maple (rainforest edges, coniferous and mixed woods, lush prairie, bayou: wherever Still Life grows its maple shape):** maple bark; leaves fresh green in spring, green in summer, red, orange or yellow (one colour per tree) in autumn, bare twigs in winter. They should not stand out against the oaks in summer. Tell me if the summer green is too light or too dark next to the tinted leaves.
- [ ] **Maple leaf particles:** coloured leaf particles fall from maples only in autumn (new client mixin, untested so far). If they still fall in summer, or the game logs a mixin error for `still_life_naturalized.mixins.json`, tell me.
- [ ] **Yellow aspen (aspen biomes):** the yellow ones are green like the rest until autumn, then yellow, bare in winter.
- [ ] **Red shrub (temperate broadleaf and mixed woods):** about 1 in 5 bushes, green in summer, red in autumn, bare in winter.
- [ ] **Shelf mushrooms:** brown brackets on the side of mossy/mushroomy fallen logs and on the giant old-growth oaks and beeches.
- [ ] **Cottonwood (lush prairie, mixed forest steppe, bayou):** about 1 in 4 oaks have dark furrowed poplar bark; green in summer, mostly gold (some orange) in autumn, bare in winter.
- [ ] **Wisteria (warm-temperate and humid subtropical woodlands):** about 1 in 6 oaks are twisted wisteria trees with hanging clusters: purple, white, blue or pink flowers in spring, green leaves and green hanging shoots in summer and autumn, bare in winter. Tell me if some look too low and sprawling.
- [ ] **Willow (swamps, rivers):** about 1 in 3 willows are the denser Nature's Spirit dome; all willows go yellow in autumn.
- [ ] **Flowers off-season:** bluebells flower in spring, foxglove and lavender in summer, heather in autumn; the rest of the year they are green clumps (heather grey-green).
- [ ] **Saplings:** a willow or wisteria sapling grows either the Still Life-shaped tree or Nature's Spirit's own, at random.
- [ ] **Without Ecliptic Seasons** (optional): `/datapack list` has no seasonal pack; maples are Still Life's dark-oak ones, no cottonwood, wisteria trees or red shrubs; beach grass, the willow mix, yellow aspen and shelf mushrooms are still there (flowers bloom and yellow aspen stays yellow all year, as in 0.7).

## 7. Report back

Anything from section 1, any rock zone / chalk / river plant / tree / palm / fallen log that looks wrong, and in which biome.
