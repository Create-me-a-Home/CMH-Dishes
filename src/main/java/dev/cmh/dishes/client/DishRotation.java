package dev.cmh.dishes.client;

import net.minecraft.util.math.Direction;

/** Turns a model drawn facing SOUTH (+Z = presentation side) so that its front faces {@code facing}, around the Y axis. */
public final class DishRotation {
    private DishRotation() {}

    /** Block coordinates (0..1), rotated around the block centre. */
    public static float[] rotate(float x, float z, Direction facing) {
        float[] r = turn(x - 0.5f, z - 0.5f, facing);
        return new float[]{r[0] + 0.5f, r[1] + 0.5f};
    }

    /** Vector (normal) rotation: same turn, no translation. */
    public static float[] turn(float x, float z, Direction facing) {
        return switch (facing) {
            case NORTH -> new float[]{-x, -z};
            case EAST -> new float[]{z, -x};
            case WEST -> new float[]{-z, x};
            default -> new float[]{x, z};
        };
    }

    /** Face of a rotated quad; vertical faces are unchanged. */
    public static Direction face(Direction d, Direction facing) {
        if (d.getAxis() == Direction.Axis.Y) return d;
        return switch (facing) {
            case NORTH -> d.getOpposite();
            case EAST -> d.rotateYCounterclockwise();
            case WEST -> d.rotateYClockwise();
            default -> d;
        };
    }
}
