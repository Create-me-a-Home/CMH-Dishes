package dev.cmh.dishes;

import static org.junit.jupiter.api.Assertions.*;

import java.io.StringReader;
import java.util.List;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Direction;
import org.junit.jupiter.api.Test;

class DishEffectsTest {
    private static final String SOUP = "{\"a:soup\": [[{\"particle\": \"steam\", \"from\": [4, 3.25, 6], \"to\": [8, 3.25, 10]}]]}";

    @Test void sourcesAreListedPerPortionCount() {
        var fx = DishEffects.parse(new StringReader(SOUP));
        assertEquals(List.of(new DishEffects.Source("steam", 4, 3.25f, 6, 8, 10)), fx.of(new Identifier("a", "soup"), 1));
        assertEquals(List.of(), fx.of(new Identifier("a", "soup"), 2));
        assertEquals(List.of(), fx.of(new Identifier("a", "soup"), 0));
        assertEquals(List.of(), fx.of(new Identifier("a", "other"), 1));
    }

    @Test void unknownParticleIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> DishEffects.parse(new StringReader(SOUP.replace("steam", "smoke"))));
    }

    @Test void pointTurnsWithTheDish() {
        var s = new DishEffects.Source("steam", 4, 3.25f, 6, 8, 10);
        assertArrayEquals(new double[]{0.25, 3.25 / 16, 0.375}, DishEffects.point(s, 0, 0, Direction.SOUTH), 1e-6);
        assertArrayEquals(new double[]{0.75, 3.25 / 16, 0.625}, DishEffects.point(s, 0, 0, Direction.NORTH), 1e-6);
        assertArrayEquals(new double[]{0.5, 3.25 / 16, 0.625}, DishEffects.point(s, 1, 1, Direction.SOUTH), 1e-6);
    }

    @Test void bundledSourcesMatchTheHotAndGlowingDishes() {
        var fx = DishEffects.load();
        assertEquals("steam", fx.of(new Identifier("candlelight", "tomato_soup"), 1).get(0).particle());
        assertEquals(3, fx.of(new Identifier("nethersdelight", "grilled_strider"), 1).stream().filter(s -> s.particle().equals("spark")).count());
        assertEquals("cold_mist", fx.of(new Identifier("hexalia", "chillberry_pie"), 1).get(0).particle());
        assertEquals(List.of(), fx.of(new Identifier("candlelight", "bolognese"), 1));
    }
}
