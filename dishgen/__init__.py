"""Hand-designed dish models: item id -> make(portions), which returns the model's elements (engine format)."""
from . import bakery, biomeswevegone, candlelight, effects, farm_and_charm, hexalia, meadow, natures_delight, nethersdelight, seas_end, strays

RECIPES = {k: effects.apply(k, v) for m in (candlelight, farm_and_charm, bakery, meadow, natures_delight, nethersdelight, biomeswevegone, hexalia,
                          seas_end, strays) for k, v in m.RECIPES.items()}
