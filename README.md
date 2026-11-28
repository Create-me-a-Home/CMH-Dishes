# CMH Served Dishes

A Fabric mod for Minecraft 1.20.1 that lets you serve the finished dishes of food mods: place a dish on a table as a 3D block, and eat it portion by portion. Small items such as cookies and slices stack up to four on one block.

- Requires Fabric Loader 0.15+ and Fabric API. Needed on both the client and the server.
- About 115 dishes from Candlelight, Farm & Charm, Bakery, Meadow, Nature's Delight, Nether's Delight and other food mods are listed in `src/main/resources/cmh_dishes/dishes.json`. Dishes from mods that are not installed are ignored.

## Building

Requires Java 17.

```
./gradlew build
```

The jar is written to `build/libs/`.

GameTests: `./gradlew runGametest`.

## Models and textures

`gen_dishes.py` generates the block models and their 16x16 textures from `dishes.json`. It samples the colours of each dish's item icon from the mod jars, without copying the icon. A model that contains `"cmh_hand_made": true` is never overwritten. It needs Python 3 with Pillow:

```
python gen_dishes.py --mods <folder with the food mod jars> [--preview <dir>]
python test_gen_dishes.py
```

`tools/ingame_check.py` places every dish in a test world of the modpack and takes a screenshot. It uses the modpack's test tools: set `CMH_PACK_DIR` to the `CreateMeAHome` folder of the [pack repository](https://github.com/Create-me-a-Home/cmh-modpack), or keep its `CMH Modpack` checkout next to the folder that holds this repository.

## AI notice

This project is developed with the help of AI coding assistants (Claude, Codex, Mistral). They help write and review the code, scripts, configuration and documentation, under Peyrlac's direction: Peyrlac decides what is made, tests it and validates every change before it is released. The design and the artistic direction are Peyrlac's. No image-generation AI is used: the dish textures are painted by `gen_dishes.py` from the colours of the item icons.

## License

GNU GPL v3, see [LICENSE](LICENSE), with additional terms in [NOTICE](NOTICE): forks must keep the credit and a link to the original, be marked as modified, and never be presented as someone else's work. Made by Peyrlac for the [Create Me a Home](https://modrinth.com/modpack/create-me-a-home) modpack.
