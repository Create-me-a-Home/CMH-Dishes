# ![CMH Served Dishes](docs/images/title.png)

A Fabric mod for Minecraft 1.20.1 that lets you serve the finished dishes of food mods: place a dish on a table as a 3D block, and eat it portion by portion. Small items such as cookies and slices stack up to four on one block. Hot soups simmer and steam, and Nether embers glow.

- Requires Fabric Loader 0.15+ and Fabric API. Needed on both the client and the server.
- The 114 listed dishes are defined in `src/main/resources/cmh_dishes/dishes.json`. Dishes from mods that are not installed are ignored.

## Supported mods

Selected dishes are supported from:

- [Let's Do] Bakery, Brewery, Candlelight, Farm & Charm, and Meadow
- Farmer's Delight, Nature's Delight, Nether's Delight, Ocean's Delight, and Ender's Delight
- Aquamirae, The Aether, Clutter, Create, Hexalia, Oh The Biomes We've Gone, and Spawn

Only the items listed in `dishes.json` can be served; not every food item from these mods is included. To add one, see [Adding a dish](docs/adding-a-dish.md).

## Building

Requires Java 17.

```
./gradlew build
```

The jar is written to `build/libs/`.

GameTests: `./gradlew runGametest`.

## Models and textures

`gen_dishes.py` generates the block models and their 16x16 textures from `dishes.json`. It samples the colours of each dish's item icon from the mod jars, without copying the icon. Every listed dish has its own models, built by the recipes in `dishgen/`; a dish added without a recipe gets the generic model of its shape. Hot dishes and a few others also get animated textures and particle sources (`dishgen/effects.py`); the script writes the sources to `effects.json`. A model that contains `"cmh_hand_made": true` is never overwritten. It needs Python 3 with Pillow:

```
python gen_dishes.py --mods <folder with the food mod jars> [--exclude <jar glob>]... [--preview <dir>]
python test_gen_dishes.py
```

`tools/ingame_check.py` places every dish in a test world of the modpack and takes a screenshot. It uses the modpack's test tools: set `CMH_PACK_DIR` to the `CreateMeAHome` folder of the [pack repository](https://github.com/Create-me-a-Home/cmh-modpack), or keep its `CMH Modpack` checkout next to the folder that holds this repository.

## AI notice

Across Create Me a Home, AI assistants were first used only for automation: the build, release and test scripts, and the checks run before each release. Their role has since grown to speed up development.

This project is written with AI coding assistants, mainly Claude (Anthropic): the Java code, the build, release and test scripts, and the text of this README and of the Modrinth page.

It stays human-curated: Peyrlac decides what is made and how it looks, tests every change in game and validates it before release. The design and the artistic direction are Peyrlac's.

No image-generation AI is used: the dish textures are painted by `gen_dishes.py` and `dishgen/`, scripts written with the assistant, from the colours of each dish's item icon.

## License

GNU GPL v3, see [LICENSE](LICENSE), with additional terms in [NOTICE](NOTICE): forks must keep the credit and a link to the original, be marked as modified, and never be presented as someone else's work. Made by Peyrlac for the [Create Me a Home](https://modrinth.com/modpack/create-me-a-home) modpack.
