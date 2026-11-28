package dev.cmh.dishes;

import net.minecraft.block.*;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.ShapeContext;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.registry.Registries;
import net.minecraft.state.StateManager;
import net.minecraft.state.property.Properties;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.world.BlockView;
import net.minecraft.world.WorldAccess;
import net.minecraft.world.WorldView;
import net.minecraft.world.World;
import net.minecraft.util.ItemScatterer;
import net.minecraft.block.piston.PistonBehavior;

public class DishBlock extends BlockWithEntity {
    private static final VoxelShape FALLBACK = Block.createCuboidShape(1, 0, 1, 15, 2, 15);

    public DishBlock() {
        super(AbstractBlock.Settings.create().nonOpaque().dynamicBounds().strength(0.5f)
            .pistonBehavior(PistonBehavior.DESTROY));
        setDefaultState(getStateManager().getDefaultState().with(Properties.HORIZONTAL_FACING, Direction.NORTH));
    }

    @Override protected void appendProperties(StateManager.Builder<Block, BlockState> b) { b.add(Properties.HORIZONTAL_FACING); }

    @Override public BlockEntity createBlockEntity(BlockPos pos, BlockState state) { return new DishBlockEntity(pos, state); }

    @Override public BlockRenderType getRenderType(BlockState state) { return BlockRenderType.MODEL; }

    @Override public boolean canPlaceAt(BlockState state, WorldView world, BlockPos pos) {
        return Block.sideCoversSmallSquare(world, pos.down(), Direction.UP);
    }

    @Override public BlockState getStateForNeighborUpdate(BlockState state, Direction dir, BlockState neighbor,
            WorldAccess world, BlockPos pos, BlockPos neighborPos) {
        return dir == Direction.DOWN && !state.canPlaceAt(world, pos) ? Blocks.AIR.getDefaultState() : state;
    }

    @Override public VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext ctx) {
        if (world.getBlockEntity(pos) instanceof DishBlockEntity be)
            return CmhDishes.catalog().shapeOf(Registries.ITEM.getId(be.getStack().getItem()))
                .map(Shape::outline).orElse(FALLBACK);
        return FALLBACK;
    }

    @Override public VoxelShape getCollisionShape(BlockState state, BlockView world, BlockPos pos, ShapeContext ctx) {
        return getOutlineShape(state, world, pos, ctx);
    }

    @Override public ItemStack getPickStack(BlockView world, BlockPos pos, BlockState state) {
        return world.getBlockEntity(pos) instanceof DishBlockEntity be ? be.getStack().copyWithCount(1) : ItemStack.EMPTY;
    }

    @Override public ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (!player.isSneaking()) return DishInteractions.eat(world, pos, player);
        return player.getMainHandStack().isEmpty() && hand == Hand.MAIN_HAND
            ? DishInteractions.pickUp(world, pos, player) : ActionResult.PASS;
    }

    // Every removal path (support lost, piston, break) returns all portions.
    @Override public void onStateReplaced(BlockState state, World world, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.isOf(newState.getBlock()) && world.getBlockEntity(pos) instanceof DishBlockEntity be && !world.isClient)
            ItemScatterer.spawn(world, pos, net.minecraft.util.collection.DefaultedList.ofSize(1, be.getStack()));
        super.onStateReplaced(state, world, pos, newState, moved);
    }
}
