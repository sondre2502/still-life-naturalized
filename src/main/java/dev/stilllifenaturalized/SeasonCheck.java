package dev.stilllifenaturalized;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.neoforged.fml.ModList;

/**
 * The one place that talks to Ecliptic Seasons. Its classes are only touched after SEASONS_LOADED is checked, so this mod still
 * loads without it (the inner class is not resolved until then).
 */
public final class SeasonCheck {
    public static final boolean SEASONS_LOADED = ModList.get().isLoaded(StillLifeNaturalized.SEASONS_MOD_ID);

    private SeasonCheck() {
    }

    /** Autumn-coloured leaf particles only fall in autumn (or where Ecliptic Seasons has seasons switched off). */
    public static boolean leafParticlesNow(Level level, BlockPos pos) {
        return !SEASONS_LOADED || Seasons.autumn(level, pos);
    }

    private static final class Seasons {
        static boolean autumn(Level level, BlockPos pos) {
            var api = com.teamtea.eclipticseasons.api.EclipticSeasonsApi.getInstance();
            if (!api.isSeasonEnabled(level)) {
                return true;
            }
            var season = api.getSeasonSignal(level, pos);
            return season == com.teamtea.eclipticseasons.api.constant.solar.Season.AUTUMN
                    || season == com.teamtea.eclipticseasons.api.constant.solar.Season.NONE;
        }
    }
}
