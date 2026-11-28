package dev.cmh.dishes.client;

import dev.cmh.dishes.DishRenderData;
import java.util.function.Supplier;
import net.fabricmc.fabric.api.renderer.v1.model.ForwardingBakedModel;
import net.fabricmc.fabric.api.renderer.v1.render.RenderContext;
import net.minecraft.block.BlockState;
import net.minecraft.client.render.model.BakedModel;
import net.minecraft.state.property.Properties;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.BlockRenderView;

/** Wraps the empty dish_base model (particle, transforms, AO...) and emits the served dish, turned to the block's facing, into the chunk mesh. */
public class DishBakedModel extends ForwardingBakedModel {
    public DishBakedModel(BakedModel base) { wrapped = base; }

    @Override public boolean isVanillaAdapter() { return false; }

    @Override public void emitBlockQuads(BlockRenderView view, BlockState state, BlockPos pos, Supplier<Random> random, RenderContext ctx) {
        if (!(view.getBlockEntityRenderData(pos) instanceof DishRenderData data)) return;
        BakedModel dish = CmhDishesClient.dishModel(data);
        if (dish == null) return;
        Direction facing = state.get(Properties.HORIZONTAL_FACING);
        ctx.pushTransform(q -> {
            for (int i = 0; i < 4; i++) {
                float[] p = DishRotation.rotate(q.x(i), q.z(i), facing);
                q.pos(i, p[0], q.y(i), p[1]);
                if (q.hasNormal(i)) {
                    float[] n = DishRotation.turn(q.normalX(i), q.normalZ(i), facing);
                    q.normal(i, n[0], q.normalY(i), n[1]);
                }
            }
            Direction nominal = q.nominalFace();
            Direction cull = q.cullFace();
            q.cullFace(cull == null ? null : DishRotation.face(cull, facing)); // also resets nominalFace, so set it after
            q.nominalFace(nominal == null ? null : DishRotation.face(nominal, facing));
            return true;
        });
        dish.emitBlockQuads(view, state, pos, random, ctx);
        ctx.popTransform();
    }
}
