package dev.stilllifenaturalized;

import com.mojang.logging.LogUtils;
import java.lang.reflect.Field;
import java.util.List;
import net.neoforged.fml.ModList;
import org.slf4j.Logger;

/**
 * Keeps Nature's Spirit's biomes out of the world when Lithostitched is installed (Lithosphere 1.9+ requires it).
 *
 * With Lithostitched present, Nature's Spirit registers listeners on three Lithostitched API events in its common setup:
 * AddRegionsEvent (its five terra_* regions), AddBiomeInjectorsEvent (those regions' biomes plus marsh and the arid, autumnal
 * and tundra rivers over vanilla swamp/river) and AddWorldgenModifiersEvent (its surface rules). There is no config switch
 * for any of it. Lithostitched only calls those listeners when a world loads, so removing Nature's Spirit's listeners once
 * every mod has finished setup leaves the world exactly as without Lithostitched. Data-driven Lithostitched content
 * (Lithosphere's own noise and worldgen modifiers) is untouched.
 *
 * All access is reflective so the mod has no compile or link dependency on Lithostitched.
 */
final class LithostitchedGuard {
    private static final Logger LOGGER = LogUtils.getLogger();
    // net.hibiscus.naturespirit up to Nature's Spirit 2.3, net.hibiscus.natures_spirit from 2.4
    private static final String NS_PACKAGE = "net.hibiscus.";
    private static final String[] EVENTS = {
            "dev.worldgen.lithostitched.api.event.AddRegionsEvent",
            "dev.worldgen.lithostitched.api.event.AddBiomeInjectorsEvent",
            "dev.worldgen.lithostitched.api.event.AddWorldgenModifiersEvent",
    };

    private LithostitchedGuard() {
    }

    static void stripNaturesSpirit() {
        if (!ModList.get().isLoaded("lithostitched") || !ModList.get().isLoaded("natures_spirit")) {
            return;
        }
        int removed = 0;
        for (String eventClass : EVENTS) {
            try {
                Class<?> api = Class.forName(eventClass, true, LithostitchedGuard.class.getClassLoader());
                Object event = api.getField("EVENT").get(null);
                List<?> listeners = listeners(event);
                int before = listeners.size();
                listeners.removeIf(l -> l != null && l.getClass().getName().startsWith(NS_PACKAGE));
                int n = before - listeners.size();
                removed += n;
                LOGGER.info("[Still Life: Naturalized] {}: removed {} Nature's Spirit listener(s), {} left",
                        api.getSimpleName(), n, listeners.size());
            } catch (ReflectiveOperationException | RuntimeException e) {
                LOGGER.error("[Still Life: Naturalized] could not remove Nature's Spirit's {} listeners; its biomes may generate."
                        + " Please report this with your Lithostitched version.", eventClass, e);
            }
        }
        if (removed == 0) {
            LOGGER.warn("[Still Life: Naturalized] Lithostitched is installed but no Nature's Spirit listeners were found."
                    + " If Nature's Spirit biomes generate, its Lithostitched compat has changed.");
        }
    }

    private static List<?> listeners(Object event) throws ReflectiveOperationException {
        for (Class<?> c = event.getClass(); c != null; c = c.getSuperclass()) {
            try {
                Field f = c.getDeclaredField("listeners");
                f.setAccessible(true);
                return (List<?>) f.get(event);
            } catch (NoSuchFieldException ignored) {
                // keep walking up
            }
        }
        throw new NoSuchFieldException("listeners on " + event.getClass().getName());
    }
}
