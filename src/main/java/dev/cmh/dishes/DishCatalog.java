package dev.cmh.dishes;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Predicate;
import net.minecraft.util.Identifier;

public final class DishCatalog {
    private final Map<Identifier, Shape> shapes;

    private DishCatalog(Map<Identifier, Shape> shapes) { this.shapes = shapes; }

    public static DishCatalog parse(Reader json) {
        Map<Identifier, Shape> m = new LinkedHashMap<>();
        JsonParser.parseReader(json).getAsJsonObject().entrySet()
            .forEach(e -> m.put(new Identifier(e.getKey()), Shape.byId(e.getValue().getAsString())));
        return new DishCatalog(m);
    }

    public static DishCatalog load() {
        try (var in = DishCatalog.class.getResourceAsStream("/cmh_dishes/dishes.json")) {
            if (in == null) throw new IllegalStateException("cmh_dishes/dishes.json missing from classpath");
            return parse(new InputStreamReader(in, StandardCharsets.UTF_8));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public Optional<Shape> shapeOf(Identifier item) { return Optional.ofNullable(shapes.get(item)); }

    public int maxPortions(Identifier item) { return shapeOf(item).map(Shape::maxPortions).orElse(0); }

    public Set<Identifier> ids() { return Collections.unmodifiableSet(shapes.keySet()); }

    public DishCatalog onlyRegistered(Predicate<Identifier> isRegistered) {
        Map<Identifier, Shape> m = new LinkedHashMap<>(shapes);
        m.keySet().removeIf(isRegistered.negate());
        return new DishCatalog(m);
    }
}
