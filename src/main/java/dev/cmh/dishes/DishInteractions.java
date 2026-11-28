package dev.cmh.dishes;

import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.FoodComponent;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ItemStackParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.registry.Registries;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.state.property.Properties;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;

public final class DishInteractions {
    private DishInteractions() {}

    public static ActionResult place(PlayerEntity player, World world, Hand hand, BlockHitResult hit, DishCatalog catalog) {
        ItemStack held = player.getStackInHand(hand);
        int max = catalog.maxPortions(Registries.ITEM.getId(held.getItem()));
        if (!player.isSneaking() || held.isEmpty() || max == 0) return ActionResult.PASS;

        BlockPos target = hit.getBlockPos();
        if (world.getBlockEntity(target) instanceof DishBlockEntity be) {
            if (!be.getStack().isOf(held.getItem()) || be.portions() >= max
                || !world.canPlayerModifyAt(player, target)) return ActionResult.PASS;
            if (!world.isClient) {
                be.setStack(be.getStack().copyWithCount(be.portions() + 1));
                finish(player, world, target, held);
            }
            return ActionResult.SUCCESS;
        }

        BlockPos pos = target.up();
        BlockState state = CmhDishes.DISH.getDefaultState()
            .with(Properties.HORIZONTAL_FACING, player.getHorizontalFacing().getOpposite());
        if (hit.getSide() != Direction.UP || !world.getBlockState(pos).isReplaceable()
            || !state.canPlaceAt(world, pos) || !player.canPlaceOn(pos, Direction.UP, held)
            || !world.canPlayerModifyAt(player, pos)) return ActionResult.PASS;
        if (!world.isClient) {
            world.setBlockState(pos, state);
            if (world.getBlockEntity(pos) instanceof DishBlockEntity be) be.setStack(held.copyWithCount(1));
            finish(player, world, pos, held);
        }
        return ActionResult.SUCCESS;
    }

    private static void finish(PlayerEntity player, World world, BlockPos pos, ItemStack held) {
        world.playSound(null, pos, SoundEvents.BLOCK_WOOD_PLACE, SoundCategory.BLOCKS, 1f, 1f);
        if (!player.getAbilities().creativeMode) held.decrement(1);
    }

    public static ActionResult eat(World world, BlockPos pos, PlayerEntity player) {
        if (!(world.getBlockEntity(pos) instanceof DishBlockEntity be) || be.getStack().isEmpty()) return ActionResult.PASS;
        FoodComponent food = be.getStack().getItem().getFoodComponent();
        if (food == null || !player.canConsume(food.isAlwaysEdible())) return ActionResult.PASS;
        if (world.isClient) return ActionResult.SUCCESS;
        ItemStack stack = be.getStack();
        ItemStack rest = stack.copyWithCount(1).finishUsing(world, player);
        if (!rest.isEmpty() && !rest.isOf(stack.getItem())) player.getInventory().offerOrDrop(rest);
        world.playSound(null, pos, SoundEvents.ENTITY_GENERIC_EAT, SoundCategory.PLAYERS, 1f, 1f);
        if (world instanceof ServerWorld sw)
            sw.spawnParticles(new ItemStackParticleEffect(ParticleTypes.ITEM, stack.copyWithCount(1)),
                pos.getX() + 0.5, pos.getY() + 0.2, pos.getZ() + 0.5, 8, 0.15, 0.05, 0.15, 0.05);
        if (stack.getCount() > 1) be.setStack(stack.copyWithCount(stack.getCount() - 1));
        else remove(world, pos, be);
        return ActionResult.SUCCESS;
    }

    public static ActionResult pickUp(World world, BlockPos pos, PlayerEntity player) {
        if (!(world.getBlockEntity(pos) instanceof DishBlockEntity be) || be.getStack().isEmpty()) return ActionResult.PASS;
        if (!world.isClient) {
            player.getInventory().offerOrDrop(be.getStack().copy());
            remove(world, pos, be);
        }
        return ActionResult.SUCCESS;
    }

    // Clear first: DishBlock.onStateReplaced drops whatever the entity still holds.
    private static void remove(World world, BlockPos pos, DishBlockEntity be) {
        be.setStack(ItemStack.EMPTY);
        world.removeBlock(pos, false);
    }
}
