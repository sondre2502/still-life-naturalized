# Still Life: Naturalized

Still Life's terrain and biomes, grown with Nature's Spirit wood, leaves, plants and stone. None of Nature's Spirit's own biomes are added. NeoForge 1.21.1.

Built for the 1.21.1 backport of Still Life from [Jayzet's Discord](https://discord.gg/cba3Bpjyc7). The Modrinth release is for newer Minecraft versions.

## The mods

- **[Still Life](https://modrinth.com/datapack/still-life)**: by Jayzet. A worldgen datapack that replaces the Overworld with realistic terrain, biomes and trees, using vanilla blocks.
- **[Lithosphere](https://modrinth.com/datapack/lithosphere)**: by Jayzet. A worldgen datapack for more cinematic terrain. Version 1.9+ needs [Lithostitched](https://modrinth.com/mod/lithostitched).
- **[FreeTerraForged](https://modrinth.com/mod/freeterraforged)**: highly customizable terrain generation, the TerraForged lineage.
- **Still Life FTF edition + bridge**: an unofficial Still Life edition for FreeTerraForged, with the Still Life x FTF bridge placing its biomes on that terrain. Part of [Lifeforged](https://github.com/jhurdme/lifeforged).
- **[Nature's Spirit](https://modrinth.com/mod/natures-spirit)**: by Team Hibiscus. Adds a lot of new wood, leaves, plants and stone, and its own biomes.
- **[VanillaBackport](https://modrinth.com/mod/vanillabackport)**: by BlackGear. Backports newer vanilla content; the poplars come from here.

## How it works

- Still Life still makes the world: terrain, biomes, and where every tree and plant goes.
- Naturalized rewrites Still Life's own tree, plant and rock features to use Nature's Spirit (and VanillaBackport) blocks that fit each biome, and adds a few patches of plants, fallen logs and ores.
- Nature's Spirit's own biomes are kept out of the world, so it only supplies the blocks.
- Naturalized adds no blocks or items itself; it's worldgen data loaded on top of Still Life.

## What it does

- **Trees.** Still Life's tree shapes grow Nature's Spirit wood and leaves: fir, redwood, aspen, larch, cypress, olive, willow, cedar, mahogany, wisteria and more, with matching fallen logs.
- **Bark.** Pines get redwood bark, gumbo limbo red peeling bark, teak mahogany, maples maple bark. Black and balsam poplars (VanillaBackport) in prairies, birch woods and along rivers.
- **Plants.** Lavender, heather, foxglove, bluebells, carnations, tiger lilies, marigolds, bearberries, oat and melic grass, beach grass, shiitake and succulents, in natural patches.
- **Tundra and savanna.** Red moss with bitter sprouts and bearberries; the odd alluaudia.
- **Rivers.** Reeds, cattails, river flowers and the odd willow or poplar on the banks.
- **Mushrooms.** Shelf mushrooms and polypores on old and dead trees.
- **Stone.** Still Life's terracotta rock becomes kaolin, chert and travertine, with chalk on coastal cliffs. Chert has its own ores.

## Differences

Trees, plants and stone are the same in both. Each version is built from its own Still Life, so it only differs in what fits that terrain:

- **Lithosphere:** for Still Life on Lithosphere terrain. Keeps Nature's Spirit's biomes out even with Lithostitched installed.
- **FreeTerraForged:** for the Still Life FTF edition (Lifeforged). Keeps that edition's salt lakes, aspen swamps, river beds and snow fixes, and fits the rock layers to FTF's terrain heights.

## Versions

| | Lithosphere | FreeTerraForged |
|---|---|---|
| Latest | 1.3.0 | 1.3.2 |
| Still Life | 1.21.1 backport ([Jayzet's Discord](https://discord.gg/cba3Bpjyc7)) | FTF edition ([Lifeforged](https://github.com/jhurdme/lifeforged)) |
| Also needs | [Lithosphere](https://modrinth.com/datapack/lithosphere) 1.8+ ([Lithostitched](https://modrinth.com/mod/lithostitched) for 1.9+) | Still Life x FTF bridge 3.0+, [FreeTerraForged](https://modrinth.com/mod/freeterraforged) 1.0.0014+ |

Both need [Nature's Spirit](https://modrinth.com/mod/natures-spirit) 2.3.2+ and [VanillaBackport](https://modrinth.com/mod/vanillabackport) 1.2+.

Download from [Releases](https://github.com/sondre2502/still-life-naturalized/releases).

## Setup

1. Use only one of the two jars.
2. In `config/natures_spirit-common.toml`, set everything under `[datapack]` to `false`.
3. Create a new world. Only new chunks are affected.

Works with [Lithostitched](https://modrinth.com/mod/lithostitched). Not compatible with [TerraBlender](https://modrinth.com/mod/terrablender).

## Bugs and suggestions

[Open an issue](https://github.com/sondre2502/still-life-naturalized/issues/new/choose).

## Building

```
./gradlew build -Pedition=lithosphere
./gradlew build -Pedition=ftf
```
