# Metal stirrup

An adjustable forged stirrup for Blender, with an oval footplate and an eye for the strap.

![Four stirrups made from the same model](images/shapes.jpg)

- **Forged by hand:** uneven, dented and worn
- **Adjustable shape:** a round arch or squarer sides
- **Any size:** set the width inside, and the rest fits
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The adjustable file links to [Metal bar](https://github.com/StoryUniverseStudio/metal-bar) and [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet). This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/metal-stirrup
python3 asset-format/asset_tool.py fetch metal-stirrup
```

1. **For an adjustable one,** open `Metal stirrup.blend`, or append the **Metal stirrup** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder material. The pictures here show [Forged iron](https://github.com/StoryUniverseStudio/forged-iron).

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Width, Height | Inside, between the arms, and up to the arch |
| Bar width | Thickness of the arms |
| Shoulder | From a square top to a round arch |
| Arm spread | How much wider the arms get towards the bottom |
| Plate width, Plate thickness | The footplate |
| Plate opening | Width of the slot. 0 has none |
| Strap width, Eye height | The eye that the strap goes through |
| Seed | A different one for each number |
| Unevenness, Hammer marks | How rough the forging is |
| Edge wear | Brighter, rubbed edges |
| Pitting | Small rust pits. Hero only |
| Metal | The material |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "stirrup-118:Hero"
```

| Piece | Size | For |
|---|---|---|
| Stirrup 118 | 118 mm inside | Riding |
| Square stirrup 118 | 118 mm inside | A squarer top |
| Solid stirrup 125 | 125 mm inside | A footplate with no slot |
| Small stirrup 95 | 95 mm inside | Smaller riders |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Stirrup 118 |
||---|---|
| Hero | 39,676 |
| Standard | 6,140 |
| Background | 186 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own metal

- Two point attributes, from 0 to 1, are there for your materials to use: `wear` on rubbed edges and `cavity` in the pits.
- The UV map is called `UVMap`. One unit is 1 metre.

## Where the design comes from

By the late 1700s, stirrups had [straighter sides and oval footplates](https://apps.jefpat.maryland.gov/diagnostic/EquestrianArtifacts/Stirrups.aspx), and were made of iron or brass. This isn't a copy of a particular one, and its size is an estimate.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Iron, in the pictures | Metal 021 | [ambientCG](https://ambientcg.com/a/Metal021) | [CC0 Textures](https://cc0-textures.com/t/cc0t-metal-021) | [8K JPG](https://ambientcg.com/get?file=Metal021_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.2.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.1.0:** the adjustable file links to its parts instead of holding copies, so it needs their folders beside it. The shapes and settings are the same
- **1.0.0:** first version
