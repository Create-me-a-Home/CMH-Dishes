package dev.cmh.dishes;

import static org.junit.jupiter.api.Assertions.*;

import java.io.StringReader;
import java.util.Set;
import net.minecraft.util.Identifier;
import org.junit.jupiter.api.Test;

class DishCatalogTest {
    @Test void bundledListHas116Dishes() { assertEquals(116, DishCatalog.load().ids().size()); }
    @Test void stackableShapesAllowFourPortions() {
        var c = DishCatalog.load();
        assertEquals(4, c.maxPortions(new Identifier("bakery", "strawberry_cupcake")));
        assertEquals(1, c.maxPortions(new Identifier("candlelight", "bolognese")));
    }
    @Test void unknownShapeIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> DishCatalog.parse(new StringReader("{\"a:b\":\"tray\"}")));
    }
    @Test void unknownItemsAreSkippedByRegistryFilter() {
        var c = DishCatalog.parse(new StringReader("{\"a:b\":\"cup\",\"c:d\":\"cup\"}")).onlyRegistered(id -> id.getNamespace().equals("a"));
        assertEquals(Set.of(new Identifier("a", "b")), c.ids());
    }
    @Test void nonListedItemHasNoShape() { assertTrue(DishCatalog.load().shapeOf(new Identifier("minecraft", "stone")).isEmpty()); }
}
