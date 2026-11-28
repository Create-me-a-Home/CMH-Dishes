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
    // Boxes = real extent of the generated models over all portion counts (keep in sync with OUTLINES in test_gen_dishes.py).
    public VoxelShape outline() {
        return switch (this) {
            case BOWL_SOUP -> Block.createCuboidShape(4, 0, 4, 12, 4, 12);
            case BOWL_CHUNKY -> Block.createCuboidShape(4, 0, 4, 12, 6, 12);
            case CUP -> Block.createCuboidShape(5, 0, 5, 13, 6, 11);
            case PLATE_PASTA, SANDWICH, WHOLE_PIE -> Block.createCuboidShape(1, 0, 1, 15, 6, 15);
            case WHOLE_ROAST, CAKE_SLICE, CUPCAKE, COOKIES -> Block.createCuboidShape(1, 0, 1, 15, 7, 15);
            default -> Block.createCuboidShape(1, 0, 1, 15, 5, 15);
        };
    }

    public String id() { return name().toLowerCase(Locale.ROOT); }

    public static Shape byId(String id) {
        for (Shape s : values()) if (s.id().equals(id)) return s;
        throw new IllegalArgumentException("Unknown dish shape: " + id);
    }
}
