package dev.cmh.dishes;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.fabricmc.fabric.api.particle.v1.FabricParticleTypes;
import java.util.Map;
import net.minecraft.block.Block;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.particle.DefaultParticleType;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class CmhDishes implements ModInitializer {
    public static final String ID = "cmh_dishes";
    private static final Logger LOG = LoggerFactory.getLogger(ID);

    public static final Block DISH = Registry.register(Registries.BLOCK, new Identifier(ID, "dish"), new DishBlock());
    public static final BlockEntityType<DishBlockEntity> DISH_ENTITY = Registry.register(
        Registries.BLOCK_ENTITY_TYPE, new Identifier(ID, "dish"),
        FabricBlockEntityTypeBuilder.create(DishBlockEntity::new, DISH).build());
    /** The particles named in effects.json (DishEffects.PARTICLES), by name. */
    public static final Map<String, DefaultParticleType> PARTICLE_TYPES = Map.of(
        "steam", particle("steam"), "cold_mist", particle("cold_mist"), "spark", particle("spark"));

    private static DefaultParticleType particle(String name) {
        return Registry.register(Registries.PARTICLE_TYPE, new Identifier(ID, name), FabricParticleTypes.simple());
    }

    private static DishCatalog catalog;

    // Lazy: first call happens after every mod has registered its items. A dish that a loaded mod places itself
    // ("replaced_by" in dishes.json) is dropped, so this mod neither places nor draws it.
    public static synchronized DishCatalog catalog() {
        if (catalog == null) {
            DishCatalog all = DishCatalog.load();
            all.ids().stream().filter(i -> !Registries.ITEM.containsId(i))
                .forEach(i -> LOG.warn("[cmh_dishes] unknown dish item {}", i));
            DishCatalog registered = all.onlyRegistered(Registries.ITEM::containsId);
            FabricLoader loader = FabricLoader.getInstance();
            registered.ids().stream().filter(i -> registered.replacedBy(i).stream().anyMatch(loader::isModLoaded))
                .forEach(i -> LOG.info("[cmh_dishes] dish {} left to {}", i, registered.replacedBy(i)));
            catalog = registered.withoutReplaced(loader::isModLoaded);
        }
        return catalog;
    }

    static synchronized void setCatalogForTests(DishCatalog c) { catalog = c; }

    @Override public void onInitialize() {
        // Touch the static registrations.
        Registries.BLOCK.getId(DISH);
        UseBlockCallback.EVENT.register((p, w, h, hit) -> DishInteractions.place(p, w, h, hit, catalog()));
    }
}
