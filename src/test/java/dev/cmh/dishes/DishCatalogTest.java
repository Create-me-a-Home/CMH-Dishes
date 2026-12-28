package dev.cmh.dishes;

import static org.junit.jupiter.api.Assertions.*;

import java.io.StringReader;
import java.util.List;
import java.util.Set;
import net.minecraft.util.Identifier;
import org.junit.jupiter.api.Test;

class DishCatalogTest {
    @Test void bundledListHas114Dishes() { assertEquals(114, DishCatalog.load().ids().size()); }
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
    @Test void objectEntryKeepsShapeAndReplacingMods() {
        var c = DishCatalog.parse(new StringReader("{\"a:b\":{\"shape\":\"cup\",\"replaced_by\":[\"m1\",\"m2\"]},\"c:d\":\"cookies\"}"));
        assertEquals(Shape.CUP, c.shapeOf(new Identifier("a", "b")).orElseThrow());
        assertEquals(List.of("m1", "m2"), c.replacedBy(new Identifier("a", "b")));
        assertEquals(List.of(), c.replacedBy(new Identifier("c", "d")));
    }
    @Test void dishIsDroppedWhenAReplacingModIsLoaded() {
        var c = DishCatalog.parse(new StringReader("{\"a:b\":{\"shape\":\"cup\",\"replaced_by\":[\"m1\",\"m2\"]},\"c:d\":\"cup\"}"));
        assertEquals(Set.of(new Identifier("c", "d")), c.onlyRegistered(id -> true).withoutReplaced("m2"::equals).ids());
        assertEquals(2, c.withoutReplaced(mod -> false).ids().size());
    }
    @Test void objectEntryWithoutShapeIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> DishCatalog.parse(new StringReader("{\"a:b\":{\"replaced_by\":[\"m\"]}}")));
    }
}
