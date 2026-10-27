package dev.stilllifenaturalized;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.data.CachedOutput;
import net.minecraft.data.DataProvider;
import net.minecraft.data.PackOutput;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.properties.Property;

import java.nio.file.Path;
import java.util.concurrent.CompletableFuture;

/**
 * Dev-only tooling. Run `gradlew runData`: writes reports/blocks.json (every registered block with its properties and
 * allowed values) with the full test-instance mod set loaded. tools/generate.py validates every block state it
 * substitutes against this file. NeoForge's data launcher does not emit vanilla --reports, hence this provider.
 */
public class BlockReportProvider implements DataProvider {
    private final PackOutput output;

    public BlockReportProvider(PackOutput output) {
        this.output = output;
    }

    @Override
    @SuppressWarnings({"rawtypes", "unchecked"})
    public CompletableFuture<?> run(CachedOutput cache) {
        JsonObject root = new JsonObject();
        for (Block block : BuiltInRegistries.BLOCK) {
            JsonObject props = new JsonObject();
            for (Property<?> property : block.getStateDefinition().getProperties()) {
                JsonArray values = new JsonArray();
                for (Comparable<?> value : property.getPossibleValues()) {
                    values.add(((Property) property).getName(value));
                }
                props.add(property.getName(), values);
            }
            JsonObject entry = new JsonObject();
            entry.add("properties", props);
            root.add(BuiltInRegistries.BLOCK.getKey(block).toString(), entry);
        }
        Path path = output.getOutputFolder().resolve("reports/blocks.json");
        return DataProvider.saveStable(cache, root, path);
    }

    @Override
    public String getName() {
        return "Block report (properties of every registered block)";
    }
}
