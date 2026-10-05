# Test checklist (version 0.4.0)

Everything here is for you to check in game. What's new since 0.3.0 is in sections 3, 6 and 7.

## 0. Set up the instance

NeoForge **21.1.255**. Put these jars in `mods/` and **remove every older `still_life_spirit` jar** (same mod id). No TerraBlender, no other biome/terrain mods.

| jar | where from |
|---|---|
| `natures_spirit-2.2.5-1.21.1-notb.jar` | `dist/` (the TerraBlender-free build) |
| `still_life_spirit-0.4.0.jar` | `dist/` |
| `still-life-0.3-1.21.1[UNOFFICIAL BACKPORT].jar` | your jar |
| `lithosphere-1.8.2.jar` | your jar |
| `VanillaBackport-neoforge-1.21.1-1.1.7.10.jar` + `Platform-neoforge-1.21.1-1.3.3.jar` | your jars |
| `moredensityfunctions-neoforge-1.21.1-2.3.0.jar` | your jar |

**Before creating the world**, set every key under `[datapack]` in `config/natures_spirit-common.toml` to `false` (11 of them) and use a **new world**.

## 1. Launch and datapack

- [ ] The game reaches the main menu and a new world loads.
- [ ] `/datapack list enabled` shows `mod/still_life_spirit:resourcepacks/still_life_spirit (built-in)`.
- [ ] `logs/latest.log` has no `Failed to parse`, `Unknown`, `Couldn't`, `feature order cycle` or crash report.
- [ ] Known and **not ours**: `Detected setBlock in a far chunk ... still_life:pf_foliage/groups/huge_red_mushrooms` and `.../ground/dry_grass_*`.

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

These are not swapped globally (Still Life uses the same bush in 110 biomes); only specific biome groups.

- [ ] **Aspen shrubs** (aspen leaves, some yellow) in aspen parkland, aspen prairie, aspen swamp, aspen taiga and aspen woods, where Still Life had birch bushes. Other biomes keep their birch/oak bushes.
- [ ] **Palo verde** instead of acacia trees and acacia shrubs in semi-arid deserts (and wooded semi-arid desert) and desert wetlands. Savanna acacias stay acacia.
- [ ] **Saxaul** wood on the dead trees in the desert biomes (leafless gnarled trees). Dead trees in mires and marl prairie stay as they were.
- [ ] Tell me if any of these looks wrong for the biome.

## 4. Palms, fallen logs, forest floor (as in 0.3.0)

- [ ] **Palms** in tropical beach, floodplain, monsoon forest, tropical wetlands, tropical rainforest, humid subtropical woodlands have complete crowns, also near chunk edges.
- [ ] **Fallen logs** are Nature's Spirit logs in 18 biomes (fir in the temperate rainforests, coniferous woodlands and the humid temperate beach; aspen in aspen woodlands/taiga; larch in cold taiga, larch woodlands, wooded highlands; mahogany in the tropical rainforests). Full table: `reports/fallen_logs.md`. Biomes with unreplaced trees keep their vanilla fallen logs.
- [ ] **Leaf litter and podzol / coarse dirt / rooted dirt patches** appear under the new trees.

## 5. Plants (fresh chunks)

- [ ] **Wetlands:** cattails, sedge grass, azolla, extra lily pads, lotus. **No beach grass** any more.
- [ ] **Single-biome flowers:** temperate rainforests (bluebells, irises), boreal forest (heather, alliums), tropical forests (bluets, gardenias), Mediterranean/arid shrubland (anemones, hibiscus), desert turnips in true deserts.
- [ ] **Nothing else new** on the ground: no grass or fern patches.

## 6. Ground and stone (new, all in fresh chunks)

- [ ] **Sandy soil patches** (small disks, radius 3 to 6, roughly one per 4 chunks) in deserts, arid shrubland and arid highlands, with **succulents** growing on them (they only grow on sandy soil).
- [ ] **Red moss patches** in tundra and snowy taiga, with **red/green/purple bearberries and bitter sprouts** on them.
- [ ] **Stone, andesite and granite surface cliffs, rocks and boulders** on arid highlands and alpine meadows.
- [ ] **Kaolin, chert and travertine cliffs** on arid shrubland and arid highlands; **travertine blocks** in deserts and arid shrubland.
- [ ] **Mossy tuff rocks** (`redwood_rock`) in temperate rainforests.
- [ ] Nothing here changes the shape of the terrain; the 'cliffs' paint stone onto grass/dirt faces. Tell me if any looks too heavy, and where.
- [ ] **Deliberately not added:** snow patches, ice fixers and anything frosty (you use a frost mod), the kaolin/terracotta layers, chalk/pink sandstone/terracotta cliffs, ores, water deltas/ponds/springs.

## 7. Report back

Anything from section 1, any tree/palm/fallen log/plant/ground feature that looks wrong, and where.
