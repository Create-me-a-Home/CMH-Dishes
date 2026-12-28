package dev.cmh.dishes.client;

import net.minecraft.client.particle.ParticleTextureSheet;
import net.minecraft.client.particle.SpriteBillboardParticle;
import net.minecraft.client.particle.SpriteProvider;
import net.minecraft.client.render.LightmapTextureManager;
import net.minecraft.client.world.ClientWorld;

/** The dishes' particles, translucent, drawn texel for texel like the models (a sprite texel is a model pixel).
 *  Steam: a pale curl that fades in, winds up in a spiral, grows a little and fades out. Cold mist: the same curl,
 *  bluish, sinking and spreading outward (out = the direction away from the dish's middle). Spark: one hot speck
 *  rising off an ember, at full brightness. No collision: they start on the dish and stay over it. */
final class DishParticle extends SpriteBillboardParticle {
    enum Kind { STEAM, COLD_MIST, SPARK }

    private static final double PX = 1 / 16.0;
    private final SpriteProvider sprites;
    private final Kind kind;
    private final double x0, y0, z0, outX, outZ, phi0;

    DishParticle(ClientWorld world, double x, double y, double z, double outX, double outZ, SpriteProvider sprites, Kind kind) {
        super(world, x, y, z);
        this.sprites = sprites;
        this.kind = kind;
        this.x0 = x; this.y0 = y; this.z0 = z; this.outX = outX; this.outZ = outZ;
        this.phi0 = random.nextDouble() * 2 * Math.PI;
        this.maxAge = switch (kind) {
            case STEAM -> 52 + random.nextInt(9);
            case COLD_MIST -> 60 + random.nextInt(9);
            case SPARK -> 20 + random.nextInt(9);
        };
        this.collidesWithWorld = false;
        this.gravityStrength = 0;
        this.velocityX = this.velocityY = this.velocityZ = 0;
        if (kind == Kind.COLD_MIST) setColor(0.86f, 0.95f, 1f);
        curl();
        place(0);
        this.prevPosX = this.x; this.prevPosY = this.y; this.prevPosZ = this.z;
    }

    @Override public void tick() {
        prevPosX = x; prevPosY = y; prevPosZ = z;
        if (age++ >= maxAge) { markDead(); return; }
        place((float) age / maxAge);
        curl();
    }

    /** steam_0..4 a fifth of the life each (setSpriteForAge would show the last one for a single tick); one sprite for a spark. */
    private void curl() {
        setSprite(kind == Kind.SPARK ? sprites.getSprite(0, 1) : sprites.getSprite(Math.min(4, age * 5 / maxAge), 4));
    }

    /** Position, size and opacity at u, 0..1 of the particle's life. */
    private void place(float u) {
        switch (kind) {
            case STEAM -> {
                double r = (0.5 + u) * PX, a = phi0 + 2 * Math.PI * age / 40.0;          // a turn every 2 s, widening
                setPos(x0 + r * Math.cos(a), y0 + 6.5 * PX * (1 - Math.pow(1 - u, 1.6)), z0 + r * Math.sin(a));
                scale = 0.25f * (0.85f + 0.3f * u);
                alpha = 0.5f * fade(u, 0.2f, 0.45f);
            }
            case COLD_MIST -> {
                double d = 3 * PX * (1 - Math.pow(1 - u, 1.5)), r = 0.4 * PX, a = phi0 + 2 * Math.PI * age / 80.0;
                setPos(x0 + outX * d + r * Math.cos(a), y0 + (0.5 - 2.5 * (1 - Math.pow(1 - u, 1.4))) * PX, z0 + outZ * d + r * Math.sin(a));
                scale = 0.25f * (0.9f + 0.4f * u);
                alpha = 0.35f * fade(u, 0.25f, 0.5f);
            }
            case SPARK -> {
                double side = 0.4 * PX * u;
                setPos(x0 + side * Math.cos(phi0), y0 + (0.05 + 3 * (1 - (1 - u) * (1 - u))) * PX, z0 + side * Math.sin(phi0));
                scale = 0.5f / 16;
                alpha = (float) Math.pow(1 - u, 1.5);
            }
        }
    }

    /** Opacity over life: up to 1 until in, held until hold, then down to 0. */
    private static float fade(float u, float in, float hold) {
        return u < in ? u / in : u < hold ? 1 : 1 - (float) Math.pow((u - hold) / (1 - hold), 0.8);
    }

    @Override public ParticleTextureSheet getType() { return ParticleTextureSheet.PARTICLE_SHEET_TRANSLUCENT; }

    @Override protected int getBrightness(float tint) {
        return kind == Kind.SPARK ? LightmapTextureManager.MAX_LIGHT_COORDINATE : super.getBrightness(tint);
    }
}
