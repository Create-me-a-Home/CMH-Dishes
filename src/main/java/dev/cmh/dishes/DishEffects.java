package dev.cmh.dishes;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.cmh.dishes.client.DishRotation;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Direction;

/** Where each dish's particles come from, read from effects.json (written by gen_dishes.py): per model, areas on top of
 *  its elements, in model pixels of the dish facing south. DishBlock spawns them from randomDisplayTick. */
public final class DishEffects {
    public static final Set<String> PARTICLES = Set.of("steam", "cold_mist", "spark");

    public record Source(String particle, float x0, float y, float z0, float x1, float z1) {}

    private final Map<Identifier, List<List<Source>>> sources;

    private DishEffects(Map<Identifier, List<List<Source>>> sources) { this.sources = sources; }

    /** {"item": [[{"particle": "steam", "from": [x, y, z], "to": [x, y, z]}, ...] for 1, 2... portions]}. */
    public static DishEffects parse(Reader json) {
        Map<Identifier, List<List<Source>>> m = new HashMap<>();
        for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(json).getAsJsonObject().entrySet()) {
            List<List<Source>> perCount = new ArrayList<>();
            for (JsonElement count : e.getValue().getAsJsonArray()) {
                List<Source> list = new ArrayList<>();
                for (JsonElement s : count.getAsJsonArray()) {
                    JsonObject o = s.getAsJsonObject();
                    String particle = o.get("particle").getAsString();
                    if (!PARTICLES.contains(particle)) throw new IllegalArgumentException("Unknown dish particle: " + particle);
                    JsonArray f = o.getAsJsonArray("from"), t = o.getAsJsonArray("to");
                    list.add(new Source(particle, f.get(0).getAsFloat(), f.get(1).getAsFloat(), f.get(2).getAsFloat(),
                        t.get(0).getAsFloat(), t.get(2).getAsFloat()));
                }
                perCount.add(List.copyOf(list));
            }
            m.put(new Identifier(e.getKey()), List.copyOf(perCount));
        }
        return new DishEffects(m);
    }

    public static DishEffects load() {
        try (var in = DishEffects.class.getResourceAsStream("/assets/cmh_dishes/effects.json")) {
            if (in == null) throw new IllegalStateException("assets/cmh_dishes/effects.json missing from classpath");
            return parse(new InputStreamReader(in, StandardCharsets.UTF_8));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static final class Bundled { static final DishEffects INSTANCE = load(); }

    public static DishEffects bundled() { return Bundled.INSTANCE; }

    /** The sources of the model with that many portions; none for other dishes. */
    public List<Source> of(Identifier item, int portions) {
        List<List<Source>> perCount = sources.get(item);
        return perCount == null || portions < 1 || portions > perCount.size() ? List.of() : perCount.get(portions - 1);
    }

    /** Block coordinates (0..1) of the point at (a, b), each 0..1, across the source, for a dish facing that way. */
    public static double[] point(Source s, float a, float b, Direction facing) {
        float[] r = DishRotation.rotate((s.x0() + (s.x1() - s.x0()) * a) / 16f, (s.z0() + (s.z1() - s.z0()) * b) / 16f, facing);
        return new double[]{r[0], s.y() / 16.0, r[1]};
    }

    /** One display tick in this many lets a particle of this kind out, from one of the dish's sources of it. */
    public static int chance(String particle) {
        return switch (particle) {
            case "spark" -> 30;
            case "cold_mist" -> 6;
            default -> 5;
        };
    }
}
