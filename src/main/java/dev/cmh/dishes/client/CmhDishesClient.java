package dev.cmh.dishes.client;

import dev.cmh.dishes.CmhDishes;
import dev.cmh.dishes.DishCatalog;
import dev.cmh.dishes.DishRenderData;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.model.BakedModel;
import net.minecraft.client.render.model.BakedModelManager;
import net.minecraft.client.util.ModelIdentifier;
import net.minecraft.util.Identifier;

public class CmhDishesClient implements ClientModInitializer {
    @Override public void onInitializeClient() {
        // The models' "render_type" key is Forge-only; Fabric takes the layer from the block.
        BlockRenderLayerMap.INSTANCE.putBlock(CmhDishes.DISH, RenderLayer.getCutout());
        ModelLoadingPlugin.register(ctx -> {
            DishCatalog catalog = CmhDishes.catalog();
            for (Identifier item : catalog.ids())
                for (int p = 1; p <= catalog.maxPortions(item); p++) ctx.addModels(modelId(item, p));
            ctx.modifyModelAfterBake().register((model, c) ->
                c.id() instanceof ModelIdentifier id && id.getNamespace().equals(CmhDishes.ID)
                    && id.getPath().equals("dish") && !id.getVariant().equals("inventory")
                    ? new DishBakedModel(model) : model);
        });
    }

    /** Same convention as model_id in gen_dishes.py. */
    static Identifier modelId(Identifier item, int portions) {
        return new Identifier(CmhDishes.ID, "block/dish/" + item.getNamespace() + "/" + item.getPath() + (portions > 1 ? "_" + portions : ""));
    }

    /** Baked dish model, or null when it was not registered (unknown item, empty stack, bad count) or failed to load. */
    static BakedModel dishModel(DishRenderData data) {
        BakedModelManager models = MinecraftClient.getInstance().getBakedModelManager();
        BakedModel model = models.getModel(modelId(data.item(), data.portions()));
        return model == null || model == models.getMissingModel() ? null : model;
    }
}
