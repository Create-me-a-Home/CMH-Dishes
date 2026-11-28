package dev.cmh.dishes;

import net.fabricmc.fabric.api.rendering.data.v1.RenderAttachmentBlockEntity;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.listener.ClientPlayPacketListener;
import net.minecraft.network.packet.Packet;
import net.minecraft.network.packet.s2c.play.BlockEntityUpdateS2CPacket;
import net.minecraft.registry.Registries;
import net.minecraft.util.math.BlockPos;

public class DishBlockEntity extends BlockEntity implements RenderAttachmentBlockEntity {
    private ItemStack stack = ItemStack.EMPTY;

    public DishBlockEntity(BlockPos pos, BlockState state) { super(CmhDishes.DISH_ENTITY, pos, state); }

    public ItemStack getStack() { return stack; }

    public int portions() { return stack.getCount(); }

    public void setStack(ItemStack stack) {
        this.stack = stack;
        markDirty();
        if (world != null && !world.isClient) world.updateListeners(pos, getCachedState(), getCachedState(), 3);
    }

    @Override protected void writeNbt(NbtCompound nbt) {
        super.writeNbt(nbt);
        nbt.put("Item", stack.writeNbt(new NbtCompound()));
    }

    @Override public void readNbt(NbtCompound nbt) {
        super.readNbt(nbt);
        stack = ItemStack.fromNbt(nbt.getCompound("Item"));
        // Client side: rebuild the chunk section so the baked dish model follows the new item/portions.
        if (world != null && world.isClient) world.updateListeners(pos, getCachedState(), getCachedState(), Block.NOTIFY_LISTENERS);
    }

    @Override public Packet<ClientPlayPacketListener> toUpdatePacket() { return BlockEntityUpdateS2CPacket.create(this); }

    @Override public NbtCompound toInitialChunkDataNbt() { return createNbt(); }

    @Override public Object getRenderAttachmentData() {
        return new DishRenderData(Registries.ITEM.getId(stack.getItem()), stack.getCount());
    }
}
