# Changelog

## 1.1.0

- Every dish has its own models, each drawn for its dish, with its own textures.
- Hot soups and stews simmer, with slow bubbles, and steam; the teas steam. The steam is a new particle, `cmh_dishes:steam`, a pale curl that winds up and fades.
- The embers of the Nether's Delight slates glow, warm the stone round them, and now and then let a spark fly (`cmh_dishes:spark`). The magma under the magma gelatin glows. The chillberry pie glints with frost and sheds a cold mist (`cmh_dishes:cold_mist`).
- `effects.json` lists where each model's particles come from; `gen_dishes.py` writes it, with the animated sheets and the particle sprites.
- Stacked portions sit at varied spots and headings that stay the same; adding a portion never moves the others.
- Bowls, cups, meat plates and pasta plates have larger outlines that fit the new models, the same for every facing.
- A dish in `dishes.json` can name the mods that place that food themselves (`replaced_by`); when one is loaded, the dish is left to it.
- Khinkali use the `cupcake` shape.
- Removed the raw Ocean's Delight items `stuffed_cod` and `tentacle_on_a_stick`: only cooked dishes are served.
- Fixed: Poseidon's Breakfast uses its real id, `aquamirae:poseidon_breakfast`, and is served in a bowl.
- `gen_dishes.py --exclude` skips mod jars by file name.

## 1.0.0

- First release: serve the finished dishes of food mods on a table as 3D blocks, and eat them portion by portion.
