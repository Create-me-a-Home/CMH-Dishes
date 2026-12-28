package dev.cmh.dishes;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Predicate;
import net.minecraft.util.Identifier;

public final class DishCatalog {
    private final Map<Identifier, Shape> shapes;
    private final Map<Identifier, List<String>> replacedBy;

    private DishCatalog(Map<Identifier, Shape> shapes, Map<Identifier, List<String>> replacedBy) {
        this.shapes = shapes;
        this.replacedBy = replacedBy;
    }

    /** Entries are "item": "shape", or "item": {"shape": "...", "replaced_by": ["mod id", ...]}. */
    public static DishCatalog parse(Reader json) {
        Map<Identifier, Shape> m = new LinkedHashMap<>();
        Map<Identifier, List<String>> r = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(json).getAsJsonObject().entrySet()) {
            Identifier id = new Identifier(e.getKey());
            if (e.getValue().isJsonPrimitive()) {
                m.put(id, Shape.byId(e.getValue().getAsString()));
                continue;
            }
            JsonObject o = e.getValue().getAsJsonObject();
            if (!o.has("shape")) throw new IllegalArgumentException("Dish without a shape: " + id);
            m.put(id, Shape.byId(o.get("shape").getAsString()));
            if (o.has("replaced_by")) {
                List<String> mods = new ArrayList<>();
                o.getAsJsonArray("replaced_by").forEach(mod -> mods.add(mod.getAsString()));
                r.put(id, List.copyOf(mods));
            }
        }
        return new DishCatalog(m, r);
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

    /** The mods that place this dish themselves; the dish is left to them when one is loaded. */
    public List<String> replacedBy(Identifier item) { return replacedBy.getOrDefault(item, List.of()); }

    public DishCatalog onlyRegistered(Predicate<Identifier> isRegistered) { return keep(isRegistered); }

    public DishCatalog withoutReplaced(Predicate<String> isModLoaded) {
        return keep(item -> replacedBy(item).stream().noneMatch(isModLoaded));
    }

    private DishCatalog keep(Predicate<Identifier> keep) {
        Map<Identifier, Shape> m = new LinkedHashMap<>(shapes);
        m.keySet().removeIf(keep.negate());
        return new DishCatalog(m, replacedBy);
    }
}
