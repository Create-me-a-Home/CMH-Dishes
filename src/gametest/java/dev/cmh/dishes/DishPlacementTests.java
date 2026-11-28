package dev.cmh.dishes;

import java.io.StringReader;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.block.Blocks;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.state.property.Properties;
import net.minecraft.test.GameTest;
import net.minecraft.test.TestContext;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;

public class DishPlacementTests implements FabricGameTest {
    private static final DishCatalog CAT = DishCatalog.parse(new StringReader(
        "{\"minecraft:cookie\":\"cookies\",\"minecraft:mushroom_stew\":\"bowl_soup\"}"));
    private static final BlockPos STONE = new BlockPos(1, 2, 1);
    private static final BlockPos TOP = STONE.up();

    private static PlayerEntity player(TestContext ctx, Item item, int n, boolean sneak) {
        ctx.setBlockState(STONE, Blocks.STONE);
        PlayerEntity p = ctx.createMockSurvivalPlayer();
        p.setSneaking(sneak);
        p.setStackInHand(Hand.MAIN_HAND, new ItemStack(item, n));
        return p;
    }

    private static ActionResult click(TestContext ctx, PlayerEntity p, BlockPos target, Direction side) {
        BlockPos abs = ctx.getAbsolutePos(target);
        return DishInteractions.place(p, ctx.getWorld(), Hand.MAIN_HAND,
            new BlockHitResult(Vec3d.ofCenter(abs), side, abs, false), CAT);
    }

    private static DishBlockEntity dish(TestContext ctx) {
        return ctx.getBlockState(TOP).isOf(CmhDishes.DISH) ? (DishBlockEntity) ctx.getBlockEntity(TOP) : null;
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void sneakPlacesOneCookie(TestContext ctx) {
        PlayerEntity p = player(ctx, Items.COOKIE, 5, true);
        if (click(ctx, p, STONE, Direction.UP) != ActionResult.SUCCESS) ctx.throwGameTestException("expected SUCCESS");
        DishBlockEntity be = dish(ctx);
        if (be == null || be.portions() != 1 || !be.getStack().isOf(Items.COOKIE)) ctx.throwGameTestException("no 1-cookie dish");
        if (p.getMainHandStack().getCount() != 4) ctx.throwGameTestException("hand count " + p.getMainHandStack().getCount());
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void stackingUpToFour(TestContext ctx) {
        PlayerEntity p = player(ctx, Items.COOKIE, 10, true);
        click(ctx, p, STONE, Direction.UP);
        for (int i = 0; i < 3; i++) click(ctx, p, TOP, Direction.UP);
        if (dish(ctx).portions() != 4) ctx.throwGameTestException("expected 4, got " + dish(ctx).portions());
        if (click(ctx, p, TOP, Direction.UP) != ActionResult.PASS) ctx.throwGameTestException("5th should PASS");
        if (dish(ctx).portions() != 4 || p.getMainHandStack().getCount() != 6) ctx.throwGameTestException("5th click changed state");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void differentItemDoesNotStack(TestContext ctx) {
        PlayerEntity p = player(ctx, Items.COOKIE, 2, true);
        click(ctx, p, STONE, Direction.UP);
        p.setStackInHand(Hand.MAIN_HAND, new ItemStack(Items.MUSHROOM_STEW, 1));
        click(ctx, p, TOP, Direction.UP);
        if (dish(ctx).portions() != 1 || !dish(ctx).getStack().isOf(Items.COOKIE)) ctx.throwGameTestException("dish changed");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void notSneakingDoesNothing(TestContext ctx) {
        PlayerEntity p = player(ctx, Items.COOKIE, 2, false);
        if (click(ctx, p, STONE, Direction.UP) != ActionResult.PASS) ctx.throwGameTestException("expected PASS");
        if (dish(ctx) != null) ctx.throwGameTestException("dish placed");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void facingIsTowardPlayer(TestContext ctx) {
        PlayerEntity p = player(ctx, Items.COOKIE, 2, true);
        p.setYaw(180f); // looking north
        click(ctx, p, STONE, Direction.UP);
        if (ctx.getBlockState(TOP).get(Properties.HORIZONTAL_FACING) != Direction.SOUTH) ctx.throwGameTestException("facing not SOUTH");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void unlistedFoodDoesNothing(TestContext ctx) {
        PlayerEntity p = player(ctx, Items.BREAD, 2, true);
        if (click(ctx, p, STONE, Direction.UP) != ActionResult.PASS) ctx.throwGameTestException("expected PASS");
        if (dish(ctx) != null) ctx.throwGameTestException("dish placed");
        ctx.complete();
    }
}
