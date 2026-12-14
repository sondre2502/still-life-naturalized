# Still Life: Naturalized

Still Life's terrain and biomes, grown with Nature's Spirit wood, leaves, plants and stone. None of Nature's Spirit's own biomes are added. NeoForge 1.21.1.

![Still Life tree shapes with Nature's Spirit leaves](docs/img/maple_aspen_autumn.png)

## Versions

| | Lithosphere | FreeTerraForged |
|---|---|---|
| Jar | `-lithosphere.jar` | `-ftf.jar` |
| Still Life | Lithosphere | FTF edition 0.3.6-ftf ([Lifeforged](https://github.com/jhurdme/lifeforged)) |
| Also needs | | Still Life x FTF bridge 5.0+, FreeTerraForged 1.0.0027+ |

Both need Nature's Spirit 2.3.2+ and VanillaBackport 1.2+.

Download from [Releases](https://github.com/sondre2502/still-life-naturalized/releases).

## Setup

1. Use only one of the two jars.
2. In `config/natures_spirit-common.toml`, set everything under `[datapack]` to `false`.
3. Create a new world. Only new chunks are affected.

Works with Lithostitched. Not compatible with TerraBlender.

## Bugs and suggestions

[Open an issue](https://github.com/sondre2502/still-life-naturalized/issues/new/choose).

## Building

```
./gradlew build -Pedition=lithosphere
./gradlew build -Pedition=ftf
```
