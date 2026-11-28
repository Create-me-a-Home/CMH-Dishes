package dev.cmh.dishes;

import java.io.StringReader;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.block.PistonBlock;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.ItemEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.state.property.Properties;
import net.minecraft.test.GameTest;
import net.minecraft.test.TestContext;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;

public class DishBlockTests implements FabricGameTest {
    private static void catalog() {
        CmhDishes.setCatalogForTests(DishCatalog.parse(new StringReader(
            "{\"minecraft:cookie\":\"cookies\",\"minecraft:mushroom_stew\":\"bowl_soup\"}")));
    }

    private static DishBlockEntity place(TestContext ctx, BlockPos p, net.minecraft.item.Item item, int n, Direction facing) {
        ctx.setBlockState(p.down(), Blocks.STONE);
        ctx.setBlockState(p, CmhDishes.DISH.getDefaultState().with(Properties.HORIZONTAL_FACING, facing));
        DishBlockEntity be = (DishBlockEntity) ctx.getBlockEntity(p);
        be.setStack(new ItemStack(item, n));
        return be;
    }

    private static int dropped(TestContext ctx, net.minecraft.item.Item item) {
        return ctx.getWorld().getEntitiesByType(EntityType.ITEM, new net.minecraft.util.math.Box(ctx.getAbsolutePos(new BlockPos(1, 2, 1))).expand(3), e -> true).stream().map(ItemEntity::getStack)
            .filter(s -> s.isOf(item)).mapToInt(ItemStack::getCount).sum();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void nbtRoundTripKeepsItemPortionsFacing(TestContext ctx) {
        catalog();
        BlockPos p = new BlockPos(1, 2, 1);
        DishBlockEntity be = place(ctx, p, Items.COOKIE, 3, Direction.EAST);
        NbtCompound nbt = be.createNbt();
        DishBlockEntity copy = new DishBlockEntity(ctx.getAbsolutePos(p), be.getCachedState());
        copy.readNbt(nbt);
        if (!copy.getStack().isOf(Items.COOKIE) || copy.portions() != 3)
            ctx.throwGameTestException("NBT round trip lost item/portions");
        if (copy.getCachedState().get(Properties.HORIZONTAL_FACING) != Direction.EAST)
            ctx.throwGameTestException("facing lost");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void dishDropsWhenSupportRemoved(TestContext ctx) {
        catalog();
        BlockPos p = new BlockPos(1, 2, 1);
        place(ctx, p, Items.COOKIE, 2, Direction.NORTH);
        ctx.setBlockState(p.down(), Blocks.AIR);
        ctx.runAtTick(3, () -> {
            if (!ctx.getBlockState(p).isAir()) ctx.throwGameTestException("dish still present");
            if (dropped(ctx, Items.COOKIE) != 2) ctx.throwGameTestException("expected 2 cookies on ground, got " + dropped(ctx, Items.COOKIE) + " items=" + ctx.getWorld().getEntitiesByType(EntityType.ITEM, new net.minecraft.util.math.Box(ctx.getAbsolutePos(new BlockPos(1, 2, 1))).expand(3), e -> true));
            ctx.complete();
        });
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void pistonDestroysDish(TestContext ctx) {
        catalog();
        BlockPos p = new BlockPos(1, 2, 1);
        place(ctx, p, Items.COOKIE, 1, Direction.NORTH);
        ctx.setBlockState(new BlockPos(0, 2, 1), Blocks.PISTON.getDefaultState().with(PistonBlock.FACING, Direction.EAST));
        ctx.setBlockState(new BlockPos(0, 3, 1), Blocks.REDSTONE_BLOCK);
        ctx.runAtTick(15, () -> {
            if (ctx.getBlockState(p).isOf(CmhDishes.DISH)) ctx.throwGameTestException("dish survived piston");
            if (dropped(ctx, Items.COOKIE) != 1) ctx.throwGameTestException("expected 1 cookie on ground");
            ctx.complete();
        });
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void outlineFollowsShape(TestContext ctx) {
        catalog();
        BlockPos p = new BlockPos(1, 2, 1);
        place(ctx, p, Items.MUSHROOM_STEW, 1, Direction.NORTH);
        var shape = ctx.getBlockState(p).getOutlineShape(ctx.getWorld(), ctx.getAbsolutePos(p));
        if (!shape.getBoundingBoxes().equals(Shape.BOWL_SOUP.outline().getBoundingBoxes())) ctx.throwGameTestException("outline differs from BOWL_SOUP");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void collisionMatchesOutline(TestContext ctx) {
        catalog();
        BlockPos p = new BlockPos(1, 2, 1);
        place(ctx, p, Items.MUSHROOM_STEW, 1, Direction.NORTH);
        var shape = ctx.getBlockState(p).getCollisionShape(ctx.getWorld(), ctx.getAbsolutePos(p));
        if (shape.isEmpty()) ctx.throwGameTestException("collision is empty");
        if (!shape.getBoundingBox().equals(Shape.BOWL_SOUP.outline().getBoundingBox()))
            ctx.throwGameTestException("collision differs from BOWL_SOUP outline");
        ctx.complete();
    }
}
