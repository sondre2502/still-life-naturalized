package dev.stilllifenaturalized;

import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.data.event.GatherDataEvent;
import net.neoforged.neoforge.event.AddPackFindersEvent;

/**
 * Registers one always-enabled built-in data pack at the top of the pack stack. Still Life ships as a mod, so its
 * data lives in the mod resources pack; a TOP built-in pack is what lets the generated overrides win over Still
 * Life's own files. Mirrors Nature's Spirit's addPackFinders.
 * <p>
 * A second pack holds the trees and plants whose autumn colours are baked into their textures (maple, red shrub).
 * They only look right with Ecliptic Seasons, which swaps in the season textures under assets/, so that pack is
 * only registered when Ecliptic Seasons is installed.
 */
@Mod(StillLifeNaturalized.MOD_ID)
public class StillLifeNaturalized {
    public static final String MOD_ID = "still_life_naturalized";
    public static final String SEASONS_MOD_ID = "eclipticseasons";

    public StillLifeNaturalized(IEventBus modEventBus) {
        modEventBus.addListener(this::addPackFinders);
        modEventBus.addListener(this::gatherData); // only fires in `gradlew runData`
    }

    private void addPackFinders(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.SERVER_DATA) {
            return;
        }
        event.addPackFinders(
                ResourceLocation.fromNamespaceAndPath(MOD_ID, "resourcepacks/still_life_naturalized"),
                PackType.SERVER_DATA,
                Component.literal("Still Life: Naturalized"),
                PackSource.BUILT_IN,
                true,
                Pack.Position.TOP);
        if (ModList.get().isLoaded(SEASONS_MOD_ID)) {
            event.addPackFinders(
                    ResourceLocation.fromNamespaceAndPath(MOD_ID, "resourcepacks/still_life_naturalized_seasonal"),
                    PackType.SERVER_DATA,
                    Component.literal("Still Life: Naturalized (seasonal)"),
                    PackSource.BUILT_IN,
                    true,
                    Pack.Position.TOP);
        }
    }

    private void gatherData(GatherDataEvent event) {
        event.getGenerator().addProvider(true, new BlockReportProvider(event.getGenerator().getPackOutput()));
    }
}
