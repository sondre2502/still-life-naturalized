package dev.stilllifenaturalized.mixin;

import dev.stilllifenaturalized.SeasonCheck;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Nature's Spirit's maple leaves drop red, orange or yellow leaf particles at a fixed random rate all year. With Ecliptic
 * Seasons their texture is green until autumn (season textures in assets/), so outside autumn the particle roll is made to
 * miss. Everything else about the block (and the vanilla drip particles from LeavesBlock) is untouched; without Ecliptic
 * Seasons nothing changes.
 */
@Mixin(targets = "net.hibiscus.naturespirit.blocks.ParticleLeavesBlock")
public abstract class MapleLeafParticlesMixin {
    @Redirect(method = "animateTick", at = @At(value = "INVOKE", target = "Lnet/minecraft/util/RandomSource;nextInt(I)I"))
    private int stillLifeNaturalized$autumnOnly(RandomSource random, int bound, BlockState state, Level level, BlockPos pos, RandomSource r) {
        int roll = random.nextInt(bound);
        if (roll != 0 || !SeasonCheck.SEASONS_LOADED
                || !BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath().contains("maple")) {
            return roll;
        }
        return SeasonCheck.leafParticlesNow(level, pos) ? 0 : 1;
    }
}
