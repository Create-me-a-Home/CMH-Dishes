package dev.cmh.dishes.client;

import static org.junit.jupiter.api.Assertions.*;

import net.minecraft.util.math.Direction;
import org.junit.jupiter.api.Test;

class DishRotationTest {
    @Test void southIsIdentity() { assertArrayEquals(new float[]{0.25f, 0.75f}, DishRotation.rotate(0.25f, 0.75f, Direction.SOUTH)); }
    @Test void northIsHalfTurn() { assertArrayEquals(new float[]{0.75f, 0.25f}, DishRotation.rotate(0.25f, 0.75f, Direction.NORTH)); }
    @Test void eastSendsFrontToEastEdge() { assertArrayEquals(new float[]{1f, 0.5f}, DishRotation.rotate(0.5f, 1f, Direction.EAST)); }
    @Test void westSendsFrontToWestEdge() { assertArrayEquals(new float[]{0f, 0.5f}, DishRotation.rotate(0.5f, 1f, Direction.WEST)); }
}
