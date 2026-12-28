package dev.cmh.dishes;

import java.util.Locale;
import net.minecraft.block.Block;
import net.minecraft.util.shape.VoxelShape;

public enum Shape {
    BOWL_SOUP, BOWL_CHUNKY, PLATE_MEAT, PLATE_PASTA, PLATE_FISH, PLATE_FLAT, WHOLE_ROAST, SANDWICH,
    CAKE_SLICE, PIE_SLICE, WHOLE_PIE, CUPCAKE, COOKIES, PASTRY, CUP, SKEWER, SWEETS;

    public int maxPortions() {
        return switch (this) {
            case COOKIES, CUPCAKE, SWEETS, CAKE_SLICE, PIE_SLICE, SANDWICH, PASTRY -> 4;
            default -> 1;
        };
    }

    // Computed on call, not cached: Block.createCuboidShape needs Minecraft classes the unit tests never touch.
    // Boxes = real extent of the generated models over all portion counts, the same under quarter turns because the
    // outline does not turn with the dish's facing. test_gen_dishes.py reads them here and checks every model against them.
    public VoxelShape outline() {
        return switch (this) {
            case BOWL_SOUP -> Block.createCuboidShape(3, 0, 3, 13, 6, 13);
            case BOWL_CHUNKY -> Block.createCuboidShape(2.5, 0, 2.5, 13.5, 7, 13.5);
            case CUP -> Block.createCuboidShape(3, 0, 3, 13, 9, 13);
            case PLATE_MEAT -> Block.createCuboidShape(1, 0, 1, 15, 6.5, 15);
            case SANDWICH, WHOLE_PIE -> Block.createCuboidShape(1, 0, 1, 15, 6, 15);
            case PLATE_PASTA, WHOLE_ROAST, CAKE_SLICE, CUPCAKE, COOKIES -> Block.createCuboidShape(1, 0, 1, 15, 7, 15);
            default -> Block.createCuboidShape(1, 0, 1, 15, 5, 15);
        };
    }

    public String id() { return name().toLowerCase(Locale.ROOT); }

    public static Shape byId(String id) {
        for (Shape s : values()) if (s.id().equals(id)) return s;
        throw new IllegalArgumentException("Unknown dish shape: " + id);
    }
}
