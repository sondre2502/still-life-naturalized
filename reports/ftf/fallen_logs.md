# Fallen logs

Still Life's fallen logs copy the bark stand-in of the trees around them (it uses pale oak logs for douglas fir, stripped dark oak for fir, stripped pale oak for aspen, and so on), so after the tree swap a `fallen_pale_oak_log` lay next to a Nature's Spirit fir. This swaps, **per biome**, every fallen-log feature whose bark block is used *only* by replaced trees in that biome for a fallen log made of the species' Nature's Spirit log. Same `fallen_tree` config (length, mushroom/moss decorators) and same placement as Still Life's; only the log block changes. Several species share a bark block => a random pick between them.

Mechanism: one `neoforge:remove_features` (Still Life's fallen log) and one `neoforge:add_features` (ours) per feature and biome group.

- Fallen-log placements in Still Life biomes: **93**; swapped to Nature's Spirit: **25**; left as Still Life's own: **68**.
- Generated: 5 configured features, 6 placed features, 12 biome modifiers.

## Swapped

| biome | Still Life fallen log | bark block | trees there using it | becomes |
|---|---|---|---|---|
| aspen_taiga | `fallen_stripped_pale_oak_log` | `stripped_pale_oak_log` | aspen, aspen_large | aspen log |
| aspen_woodlands | `fallen_pale_oak_log` | `pale_oak_log` | douglas_fir | fir log |
| aspen_woodlands | `fallen_stripped_pale_oak_log` | `stripped_pale_oak_log` | aspen, aspen_large | aspen log |
| coastal_temperate_rainforest | `fallen_pale_oak_log_common` | `pale_oak_log` | douglas_fir, douglas_fir_large | fir log |
| coastal_temperate_rainforest | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir_large | fir log |
| cold_taiga | `fallen_dark_oak_log` | `dark_oak_log` | larch | larch log |
| cold_taiga_clearings | `fallen_dark_oak_log` | `dark_oak_log` | larch | larch log |
| coniferous_woodlands | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir, fir_large | fir log |
| humid_temperate_beach | `fallen_pale_oak_log_common` | `pale_oak_log` | douglas_fir | fir log |
| humid_temperate_beach | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir | fir log |
| larch_woodlands | `fallen_dark_oak_log` | `dark_oak_log` | larch | larch log |
| mediterranean_wooded_highlands | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir | fir log |
| old_growth_coastal_temperate_rainforest | `fallen_pale_oak_log_common` | `pale_oak_log` | douglas_fir, douglas_fir_large | fir log |
| old_growth_coastal_temperate_rainforest | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir_large | fir log |
| old_growth_tropical_rainforest | `fallen_mangrove_log_common` | `mangrove_log` | mahogany, mahogany_large | mahogany log |
| sparse_temperate_rainforest | `fallen_pale_oak_log` | `pale_oak_log` | douglas_fir, douglas_fir_large | fir log |
| sparse_temperate_rainforest | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir, fir_large | fir log |
| temperate_rainforest | `fallen_pale_oak_log_common` | `pale_oak_log` | douglas_fir, douglas_fir_large | fir log |
| temperate_rainforest | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir_large | fir log |
| temperate_rainforest_highlands | `fallen_pale_oak_log` | `pale_oak_log` | douglas_fir | fir log |
| temperate_rainforest_highlands | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir, fir_large | fir log |
| temperate_rainforest_wetlands | `fallen_pale_oak_log_common` | `pale_oak_log` | douglas_fir, douglas_fir_large | fir log |
| temperate_rainforest_wetlands | `fallen_stripped_dark_oak_log` | `stripped_dark_oak_log` | fir_large | fir log |
| tropical_rainforest | `fallen_mangrove_log_common` | `mangrove_log` | mahogany, mahogany_large | mahogany log |
| wooded_highlands | `fallen_dark_oak_log` | `dark_oak_log` | larch | larch log |

## Left as Still Life's own

| biome | Still Life fallen log | why |
|---|---|---|
| aspen_taiga | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large |
| aspen_taiga | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| bayou | `fallen_oak_log` | also used by unreplaced trees: live_oak, oak, oak_old |
| birch_forest | `fallen_birch_log` | also used by unreplaced trees: birch, birch_large |
| birch_forest | `fallen_spruce_log` | also used by unreplaced trees: spruce |
| birch_forest | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech |
| cold_taiga | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large |
| cold_taiga_clearings | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large |
| coniferous_woodlands | `fallen_stripped_spruce_log` | also used by unreplaced trees: ponderosa_pine |
| evergreen_taiga | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large |
| evergreen_taiga | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| fen | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| fen | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| flooded_savanna | `fallen_acacia_log` | also used by unreplaced trees: acacia, acacia_large |
| flooded_tropical_deciduous_rainforest | `fallen_dark_oak_log` | also used by unreplaced trees: brazil_nut, brazil_nut_small |
| floodplain | `fallen_pale_oak_log` | also used by unreplaced trees: balsa, balsa_small |
| frozen_muskeg | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| frozen_muskeg | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| frozen_taiga | `fallen_spruce_log` | also used by unreplaced trees: snowy/spruce, snowy/spruce_large, snowy/spruce_small |
| frozen_taiga_clearings | `fallen_spruce_log` | also used by unreplaced trees: snowy/spruce, snowy/spruce_small |
| humid_subtropical_woodlands | `fallen_dark_oak_log` | also used by unreplaced trees: maple |
| humid_subtropical_woodlands | `fallen_oak_log` | also used by unreplaced trees: live_oak, oak |
| larch_woodlands | `fallen_spruce_log` | also used by unreplaced trees: spruce |
| mediterranean_forest | `fallen_oak_log` | also used by unreplaced trees: oak, oak_old |
| mediterranean_swamp | `fallen_oak_log` | also used by unreplaced trees: oak, oak_old |
| mire | `fallen_birch_log` | also used by unreplaced trees: birch, birch_dead, birch_large |
| mixed_wood_forest | `fallen_dark_oak_log` | also used by unreplaced trees: maple |
| mixed_wood_forest | `fallen_oak_log` | also used by unreplaced trees: oak, oak_old |
| monsoon_forest | `fallen_acacia_log` | also used by unreplaced trees: acacia, acacia_large |
| monsoon_forest | `fallen_jungle_log` | no tree in this biome uses that bark block |
| muskeg | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| old_growth_temperate_forest | `fallen_oak_log` | also used by unreplaced trees: oak, oak_ancient, oak_large, oak_old, oak_old_large |
| old_growth_temperate_forest | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech, beech_large |
| old_growth_tropical_deciduous_rainforest | `fallen_dark_oak_log` | also used by unreplaced trees: brazil_nut, brazil_nut_small |
| pine_woods | `fallen_oak_log` | no tree in this biome uses that bark block |
| pine_woods | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech |
| pine_woods | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| pinelands | `fallen_stripped_spruce_log` | also used by unreplaced trees: slash_pine, slash_pine_dead |
| scorched_taiga | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large |
| scorched_taiga | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| snowy_muskeg | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| snowy_muskeg | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| snowy_taiga | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large, spruce_small |
| snowy_taiga_clearings | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| spruce_fir_forest | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| taiga_shield | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_large, spruce_small |
| temperate_forest | `fallen_oak_log` | also used by unreplaced trees: oak, oak_old |
| temperate_forest | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech |
| temperate_mixed_forest | `fallen_oak_log` | also used by unreplaced trees: oak, oak_old |
| temperate_mixed_forest | `fallen_spruce_log` | also used by unreplaced trees: spruce |
| temperate_mixed_forest | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech |
| temperate_mixed_forest | `fallen_stripped_spruce_log` | also used by unreplaced trees: pine |
| temperate_swamp | `fallen_oak_log` | also used by unreplaced trees: oak_old |
| temperate_swamp | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech |
| tropical_broadleaf_forest | `fallen_pale_oak_log` | also used by unreplaced trees: balsa, balsa_large, balsa_small |
| tropical_deciduous_rainforest | `fallen_dark_oak_log` | also used by unreplaced trees: brazil_nut, brazil_nut_small |
| tropical_dry_forest | `fallen_acacia_log` | also used by unreplaced trees: acacia |
| tropical_dry_forest | `fallen_jungle_log` | no tree in this biome uses that bark block |
| tropical_thorn_clearings | `fallen_stripped_jungle_log` | also used by unreplaced trees: gumbo_limbo |
| tropical_thorn_forest | `fallen_pale_oak_log` | also used by unreplaced trees: balsa, balsa_small |
| tropical_thorn_forest | `fallen_stripped_jungle_log` | also used by unreplaced trees: gumbo_limbo |
| tropical_wetlands | `fallen_acacia_log` | also used by unreplaced trees: acacia, acacia_large |
| tropical_wetlands | `fallen_jungle_log` | no tree in this biome uses that bark block |
| warm_temperate_woodlands | `fallen_oak_log` | also used by unreplaced trees: oak, oak_old |
| warm_temperate_woodlands | `fallen_stripped_dark_oak_log` | also used by unreplaced trees: beech |
| wooded_boreal_fields | `fallen_spruce_log` | also used by unreplaced trees: spruce, spruce_small |
| wooded_highlands | `fallen_spruce_log` | also used by unreplaced trees: spruce |
| wooded_savanna | `fallen_acacia_log` | also used by unreplaced trees: acacia, acacia_large |

