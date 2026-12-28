# Adding a dish

This guide makes another mod's food servable as a dish: placed on a table as a 3D block, and eaten portion by portion.

The examples use a made-up item, `examplemod:pumpkin_soup`.

## How it works

- `src/main/resources/cmh_dishes/dishes.json` lists the dishes, from item id to shape. The mod reads it from its own jar, so a new dish means a new build of the mod. The server and every client need that build.
- Items from mods that are not installed are skipped, with the warning `[cmh_dishes] unknown dish item <id>` in the log.
- A placed dish draws the model `cmh_dishes:block/dish/<namespace>/<item path>`. Shapes that stack use the models `_2`, `_3` and `_4` for 2 to 4 portions.
- A dish with no model can still be placed, but it is invisible.
- The outline and collision box come from the shape (`Shape.java`), not from the model. They do not turn with the dish, so each box is the same on all four sides.
- The item must be food to be eaten. Eating a portion gives back what the item leaves, such as a bowl.
- Some dishes come alive a little. A soup simmers and steams, a tea steams, Nether embers glow and give off the odd spark, and an icy pie sheds a cold mist. The glows are animated textures. The steam, mist and sparks are particles. The client spawns them now and then, near the player, from the areas that `assets/cmh_dishes/effects.json` lists for each model. The particle setting in the video options applies.

In game:

- **Place**: sneak and right-click the top of a block with the dish. The block needs a solid centre on top, as for a torch.
- **Add a portion**: sneak and right-click the dish with the same item, up to 4 for shapes that stack.
- **Eat**: right-click the dish to eat one portion, when you could eat the item itself.
- **Take back**: sneak and right-click with an empty main hand. You get every portion back.

## 1. Pick a shape

There are 17 shapes. Each example is a dish already in `dishes.json`.

| Shape | Portions | Example |
|---|---|---|
| `bowl_soup` | 1 | `candlelight:mushroom_soup` |
| `bowl_chunky` | 1 | `candlelight:beetroot_salad` |
| `plate_meat` | 1 | `candlelight:fillet_steak` |
| `plate_pasta` | 1 | `candlelight:bolognese` |
| `plate_fish` | 1 | `candlelight:salmon_on_white_wine` |
| `plate_flat` | 1 | `candlelight:omelet` |
| `whole_roast` | 1 | `farm_and_charm:roasted_chicken` |
| `whole_pie` | 1 | `biomeswevegone:blueberry_pie` |
| `cup` | 1 | `candlelight:chocolate_mousse` |
| `skewer` | 1 | `nethersdelight:nether_skewer` |
| `sandwich` | up to 4 | `bakery:sandwich` |
| `cake_slice` | up to 4 | `bakery:bundt_cake_slice` |
| `pie_slice` | up to 4 | `bakery:apple_pie_slice` |
| `cupcake` | up to 4 | `bakery:apple_cupcake` |
| `cookies` | up to 4 | `bakery:chocolate_glazed_cookie` |
| `pastry` | up to 4 | `bakery:bread_with_jam` |
| `sweets` | up to 4 | `bakery:chocolate_truffle` |

To see every shape, run the generator with `--preview` (step 3) and open `shapes_3d.png`.

## 2. Add the dish to the list

In `src/main/resources/cmh_dishes/dishes.json`, add one line:

```json
"examplemod:pumpkin_soup": "bowl_soup",
```

A shape name that does not exist fails with the error `Unknown dish shape: <name>` when the list loads.

If another mod can place the same food as a block of its own, name that mod in `replaced_by`. When one of these mods is loaded, this mod leaves the dish to it: it is neither placed nor drawn here, and the log says `[cmh_dishes] dish <id> left to [<mods>]`.

```json
"examplemod:pumpkin_soup": {"shape": "bowl_soup", "replaced_by": ["otherplacemod"]},
```

Then update the dish count, which the tests check:

- `bundledListHas114Dishes` in `src/test/java/dev/cmh/dishes/DishCatalogTest.java`;
- "The 114 listed dishes" in the [README](../README.md).

For a dish from a new mod, also:

- add the mod to "Supported mods" in the README;
- add it to `modrinth-dependencies.json` as an `optional` dependency, with its Modrinth project id.

## 3. Generate the model and texture

`gen_dishes.py` needs Python 3 and Pillow.

```
python gen_dishes.py --mods <folder with the mod jars> [--exclude <jar glob>]... [--preview <dir>]
```

- `--mods` (required): a folder of mod jars, such as the `mods` folder of a Minecraft profile. It must hold the jar of your dish's mod. The script reads the item's icon, `assets/<namespace>/textures/item/<path>.png`, or else the `layer0` texture of its item model. It only samples the icon's colours, and never copies the icon.
- `--exclude <jar glob>` (optional, repeatable): jars whose file name matches the glob, such as `'bigmod-*.jar'`, are skipped and never opened.
- `--preview <dir>` (optional): writes three sheets to `<dir>`. `dishes.png` holds every texture, `dishes_3d.png` every dish with one portion, and `shapes_3d.png` one dish of each shape at each portion count.

For each dish, the script writes, under `src/main/resources/assets/cmh_dishes/`:

- the texture `textures/block/dish/<namespace>/<path>.png`, 16×16;
- the model `models/block/dish/<namespace>/<path>.json`, plus `_2` to `_4` for shapes that stack.

A dish with a recipe in `dishgen/` (every dish listed today) gets its own model instead of the shape's generic one, and each of its models gets its own textures: `textures/block/dish/<namespace>/<model name>_0.png`, `_1.png` and so on.

- An animated face (`Anim` in `dishgen/engine.py`) goes on an animated sheet: its frames stacked top to bottom, 16×16 each, with a `.png.mcmeta` beside it.
- An element with an `emit` entry, made with `effects.emits()`, is a particle source: the particle rises from that area of its top. The dishes that steam and simmer are listed in `dishgen/effects.py`.
- The script writes every source to `effects.json`, and paints the particle sprites into `textures/particle/`.

It also rewrites the shared textures `plate_top`, `plate_side`, `bowl` and `cup`. At the end, it prints `N dishes generated, M skipped`, followed by the skipped ids. A dish is skipped when its icon is not in the jars; its existing files are left untouched.

The script runs over the whole list, not only your dish. With the same jars, the other files come out the same. Check `git status` and keep only the files of your dish: a different version of another mod can change that mod's textures.

## 4. Or make it by hand

Add `"cmh_hand_made": true` to a model's JSON, and the script never rewrites that model. On the one-portion model, the key also keeps the texture: the script no longer repaints it. For a shape that stacks, add the key to each `_2` to `_4` model you edit by hand. For a dish from `dishgen/`, the key keeps that model's own textures.

A generic shape's texture is a 16×16 sheet in nine zones, three by three: columns 0–5, 6–10 and 11–15, and the same for rows. The generic models take their faces from these zones. Keep that layout if you repaint such a texture. The sheets of a `dishgen/` dish are packed face by face instead: repaint a face where its model's `uv` points. Whatever you draw has to fit inside the shape's outline from `Shape.java`.

![A generic plate_meat texture, painted from the icon of candlelight:fillet_steak, enlarged 8 times: one colour per zone](images/fillet-steak-texture.png)

## 5. Check

```
python -I test_gen_dishes.py
./gradlew test
./gradlew runGametest
./gradlew build
```

`test_gen_dishes.py` also checks every model in `models/block/dish` against the outline of its shape in `Shape.java`. If a model sticks out, grow that shape's box, by the same amount on all four sides.

Then, in game, place the dish, add portions if its shape stacks, eat it, and take it back. To screenshot every dish at once, `tools/ingame_check.py` places them all in a test world of the Create Me a Home modpack (see the [README](../README.md)).

Add a line to `CHANGELOG.md`.
