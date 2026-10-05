# Test checklist (version 0.3.0)

Everything here is for you to check in game.

What 0.3.0 changes compared with 0.2.0:
- **Maple and buried maple are back to Still Life's own trees**, and **`bald_cypress` is Still Life's own too** (the NS cypress stays only on the Mediterranean `cypress`).
- **Palms are fixed** (see section 3).
- **Fallen logs** that match the replaced trees (section 4).
- **Forest-floor effects** (leaf litter, podzol/coarse-dirt/rooted-dirt patches) work under the new trees again (section 5).
- **A small set of Nature's Spirit plants**: wetland plants plus five flowers/plants that each stay in one biome family (section 6). No grass or fern patches.

## 0. Set up the instance

NeoForge **21.1.255**. Put these jars in `mods/` and **remove `still_life_spirit-0.2.0.jar` / `0.1.0`** (same mod id). No TerraBlender, no other biome/terrain mods.

| jar | where from |
|---|---|
| `natures_spirit-2.2.5-1.21.1-notb.jar` | `dist/` (the TerraBlender-free build) |
| `still_life_spirit-0.3.0.jar` | `dist/` |
| `still-life-0.3-1.21.1[UNOFFICIAL BACKPORT].jar` | your jar |
| `lithosphere-1.8.2.jar` | your jar |
| `VanillaBackport-neoforge-1.21.1-1.1.7.10.jar` + `Platform-neoforge-1.21.1-1.3.3.jar` | your jars |
| `moredensityfunctions-neoforge-1.21.1-2.3.0.jar` | your jar |

**Before creating the world**, set every key under `[datapack]` in `config/natures_spirit-common.toml` to `false` (11 of them: `vanilla_trees_toggle`, `birch_forest_toggle`, `flower_forest_toggle`, `jungle_toggle`, `swamp_toggle`, `desert_toggle`, `badlands_toggle`, `mountain_biomes_toggle`, `savanna_toggle`, `dark_forest_toggle`, `windswept_hills_toggle`) and use a **new world**.

## 1. Launch and datapack

- [ ] The game reaches the main menu and a new world loads.
- [ ] `/datapack list enabled` shows `mod/still_life_spirit:resourcepacks/still_life_spirit (built-in)`.
- [ ] `logs/latest.log` has no `Failed to parse`, `Unknown`, `Couldn't`, `feature order cycle` or crash report.
- [ ] Known and **not ours**: `Detected setBlock in a far chunk ... still_life:pf_foliage/groups/huge_red_mushrooms` and `.../ground/dry_grass_*` (Still Life's own features).

## 2. Trees: `/place feature still_life:cf_foliage/trees/<name>`

Stand on dirt or grass. Everything should be **Nature's Spirit** wood and leaves in **Still Life's shape**. Repeat `aspen` 6 to 10 times for the yellow variant.

| `<name>` | trunk / leaves | extra to look for |
|---|---|---|
| `aspen`, `aspen_large` | aspen log; **aspen leaves, about 1 in 4 trees yellow aspen** | colour differs per tree, never speckled |
| `aspen_dead` | aspen log, no leaves | |
| `fir`, `fir_large`, `douglas_fir`, `douglas_fir_large` | fir log, fir leaves | |
| `douglas_fir_dead` | fir wood, no leaves | |
| `coast_redwood`, `coast_redwood_small` | redwood log/wood, redwood leaves | NS redwood branches and shelf polypores. They only grow on their own ground type (`/place` may say it could not place; same as before) |
| `cypress` | cypress log/wood, cypress leaves | the Mediterranean cypress |
| `larch` | larch | |
| `mahogany`, `mahogany_large` | mahogany log, mahogany leaves (also hanging) | NS vines on the leaves |
| `olive`, `olive_large` | olive wood, olive leaves | NS olive branches (`olive_large` needs its own ground type) |
| `willow`, `willow_dead` | willow log, willow leaves | **NS willow vines** hanging down, plus hanging willow leaves |
| `cedar` | cedar | trees keep their spacing |
| `joshua_tree` | **Nature's Spirit's own joshua tree** | |
| `palm_trunk`, `palm_crown` | coconut log/wood, coconut leaves | see section 3 |
| `juniper` | sugi log, sugi leaves | (rough match) |
| `mopane` | ghaf log, ghaf leaves | (rough match) |
| `pink_trumpet_tree` | wisteria log, pink wisteria leaves | NS wisteria vines |

**Back to Still Life's own in this version:** `maple`, `buried_maple`, `bald_cypress`.

- [ ] **Leaves don't decay.** Wait a minute or two (or `/gamerule randomTickSpeed 100`). F3 on a leaf shows `distance` below 7 and `persistent: false`.
- [ ] No leftover vanilla oak/spruce/jungle/etc. leaves or logs on the swapped trees.

## 3. Palms

Find a palm biome (tropical beach, floodplain, monsoon forest, tropical wetlands, tropical rainforest, humid subtropical woodlands, savanna beach) in **fresh chunks**.

- [ ] Every palm has a full crown. Before this version, palms near chunk edges could have no crown or half of one. Still Life finishes crowns with a second pass that looks for marker blocks by id, and that pass was still looking for the old `oak_wood`.
- [ ] Tell me if you still see an incomplete palm, and roughly where (chunk edge or not).

## 4. Fallen logs

Still Life's fallen logs copy the bark stand-in of the trees around them, so they were still the vanilla woods. In 18 biomes they are now Nature's Spirit logs (full list in `reports/fallen_logs.md`).

- [ ] **Coastal / old-growth coastal / temperate / sparse temperate rainforest and their highlands/wetlands, and humid temperate beach:** fallen **fir** logs instead of pale oak and stripped dark oak.
- [ ] **Aspen woodlands and aspen taiga:** fallen **aspen** logs. **Cold taiga (and clearings), larch woodlands, wooded highlands:** fallen **larch** logs. **Tropical rainforest and old-growth tropical rainforest:** fallen **mahogany** logs. **Coniferous woodlands, mediterranean wooded highlands:** fallen **fir** logs.
- [ ] Mushrooms/moss on top of them as before.
- [ ] Biomes that still have vanilla trees using a wood (spruce, oak, acacia, birch, and now maple) keep their vanilla fallen logs on purpose.

## 5. Forest floor

- [ ] Under the new fir/redwood/aspen/larch/etc. trees you see **leaf litter** and **podzol / coarse dirt / rooted dirt patches** like under Still Life's own trees. (They only triggered on vanilla logs/leaves before.)
- [ ] Left alone on purpose: vines, spanish moss, hanging vines, beehives, boulders, creaking hearts (they depend on specific vanilla woods). Tell me if one of them should follow the new trees too.

## 6. Plants (in fresh chunks)

- [ ] **Wetlands** (marshes, fens, bogs, mires, swamps, wetlands, flooded grassland, muskeg and the tropical/Mediterranean wetlands): cattails at the water's edge, sedge grass (also in shallow water), azolla on mud, extra lily pads, **lotus** in the warm/temperate wetlands. **Warm beaches:** beach grass.
- [ ] Five single-biome plants, at Nature's Spirit's own density:

| plant | only in |
|---|---|
| bluebells / irises / yellow wildflowers (`flower_redwood`) | temperate rainforests |
| heather, alliums, lily of the valley (`flower_fir`) | boreal forest / taiga |
| azure bluets, gardenias, ruby blossoms (`flower_tropical_woods`) | tropical forests |
| anemones, irises, hibiscus (`flower_xeric`) | Mediterranean and arid shrubland |
| desert turnips (`rooted_desert_turnip`) | true deserts |

- [ ] **Nothing else new on the ground**: no extra grass or fern patches anywhere.
- [ ] Tell me if any of it looks too dense, and where. Each plant is one line in `tools/vegetation.json` (`allow`), so trimming is easy.

## 7. Report back

Anything from section 1, any tree/palm/fallen log that looks wrong, and where.
