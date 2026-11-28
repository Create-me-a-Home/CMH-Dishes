package dev.cmh.dishes;

import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.block.Blocks;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.test.GameTest;
import net.minecraft.test.TestContext;
import net.minecraft.util.ActionResult;
import net.minecraft.util.math.BlockPos;

public class DishEatingTests implements FabricGameTest {
    private static final BlockPos STONE = new BlockPos(1, 2, 1);
    private static final BlockPos TOP = STONE.up();

    private static PlayerEntity setup(TestContext ctx, Item item, int portions, int hunger, boolean sneak) {
        ctx.setBlockState(STONE, Blocks.STONE);
        ctx.setBlockState(TOP, CmhDishes.DISH.getDefaultState());
        ((DishBlockEntity) ctx.getBlockEntity(TOP)).setStack(new ItemStack(item, portions));
        PlayerEntity p = ctx.createMockSurvivalPlayer();
        BlockPos at = ctx.getAbsolutePos(TOP.south());
        p.refreshPositionAndAngles(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0, 0);
        p.getHungerManager().setFoodLevel(hunger);
        p.setSneaking(sneak);
        return p;
    }

    private static ActionResult eat(TestContext ctx, PlayerEntity p) {
        return DishInteractions.eat(ctx.getWorld(), ctx.getAbsolutePos(TOP), p);
    }

    private static int count(PlayerEntity p, Item item) {
        int n = 0;
        for (int i = 0; i < p.getInventory().size(); i++)
            if (p.getInventory().getStack(i).isOf(item)) n += p.getInventory().getStack(i).getCount();
        return n;
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void eatingAddsHungerAndRemovesPortion(TestContext ctx) {
        PlayerEntity p = setup(ctx, Items.COOKIE, 2, 10, false);
        if (eat(ctx, p) != ActionResult.SUCCESS) ctx.throwGameTestException("expected SUCCESS");
        if (p.getHungerManager().getFoodLevel() != 12) ctx.throwGameTestException("hunger " + p.getHungerManager().getFoodLevel());
        if (((DishBlockEntity) ctx.getBlockEntity(TOP)).portions() != 1) ctx.throwGameTestException("portions not 1");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void stewReturnsBowl(TestContext ctx) {
        PlayerEntity p = setup(ctx, Items.MUSHROOM_STEW, 1, 10, false);
        eat(ctx, p);
        if (count(p, Items.BOWL) != 1) ctx.throwGameTestException("no bowl");
        if (!ctx.getBlockState(TOP).isAir()) ctx.throwGameTestException("block remains");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void eatRefusedWhenFull(TestContext ctx) {
        PlayerEntity p = setup(ctx, Items.COOKIE, 1, 20, false);
        if (eat(ctx, p) != ActionResult.PASS) ctx.throwGameTestException("expected PASS");
        if (p.getHungerManager().getFoodLevel() != 20) ctx.throwGameTestException("hunger changed");
        if (((DishBlockEntity) ctx.getBlockEntity(TOP)).portions() != 1) ctx.throwGameTestException("portion lost");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void bowlDroppedWhenInventoryFull(TestContext ctx) {
        // The mock player's dropItem never spawns the entity; only ServerPlayerEntity does, as in real play.
        setup(ctx, Items.MUSHROOM_STEW, 1, 10, false);
        BlockPos at = ctx.getAbsolutePos(TOP.south());
        net.minecraft.server.network.ServerPlayerEntity p = new net.minecraft.server.network.ServerPlayerEntity(
            ctx.getWorld().getServer(), ctx.getWorld(), new com.mojang.authlib.GameProfile(java.util.UUID.randomUUID(), "eater"));
        p.refreshPositionAndAngles(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0, 0);
        p.getHungerManager().setFoodLevel(10);
        for (int i = 0; i < p.getInventory().main.size(); i++) p.getInventory().main.set(i, new ItemStack(Items.STONE, 64));
        eat(ctx, p);
        ctx.waitAndRun(2, () -> {
            if (ctx.<net.minecraft.entity.ItemEntity>getEntitiesAround(EntityType.ITEM, TOP, 5).stream().noneMatch(e -> e.getStack().isOf(Items.BOWL)))
                ctx.throwGameTestException("no dropped bowl");
            ctx.complete();
        });
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void lastPortionRemovesBlock(TestContext ctx) {
        PlayerEntity p = setup(ctx, Items.COOKIE, 1, 10, false);
        eat(ctx, p);
        if (!ctx.getBlockState(TOP).isAir()) ctx.throwGameTestException("block remains");
        ctx.complete();
    }

    @GameTest(templateName = FabricGameTest.EMPTY_STRUCTURE)
    public void pickUpReturnsAllPortions(TestContext ctx) {
        PlayerEntity p = setup(ctx, Items.COOKIE, 3, 10, true);
        if (DishInteractions.pickUp(ctx.getWorld(), ctx.getAbsolutePos(TOP), p) != ActionResult.SUCCESS)
            ctx.throwGameTestException("expected SUCCESS");
        if (count(p, Items.COOKIE) != 3) ctx.throwGameTestException("cookies " + count(p, Items.COOKIE));
        if (!ctx.getBlockState(TOP).isAir()) ctx.throwGameTestException("block remains");
        ctx.complete();
    }
}
