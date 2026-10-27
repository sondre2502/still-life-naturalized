"""Shared helpers for the still_life_naturalized generator: jar access, JSON I/O, block registry report."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

SL_TREES = "data/still_life/worldgen/configured_feature/cf_foliage/trees/"
SL_CONFIGURED = "data/still_life/worldgen/configured_feature/"
SL_PLACED = "data/still_life/worldgen/placed_feature/"
SL_BIOMES = "data/still_life/worldgen/biome/"

PACK_NAMESPACE = "still_life_naturalized"
SEASONAL_PACK = "still_life_naturalized_seasonal"
ROOT = Path(__file__).resolve().parent.parent


def edition_cfg(name: str | None = None) -> tuple[str, dict]:
    """(edition name, its entry in tools/editions.json); None = the default edition."""
    eds = json.loads((ROOT / "tools/editions.json").read_text(encoding="utf-8"))
    name = name or eds["default"]
    if name not in eds or name.startswith("_") or name == "default":
        raise SystemExit(f"unknown edition {name!r}; editions: {[k for k in eds if not k.startswith('_') and k != 'default']}")
    return name, eds[name]


def edition_paths(name: str) -> dict:
    """Where an edition's inputs and generated files live."""
    gen = ROOT / "src/generated" / name
    return {
        "still_life": ROOT / "libs" / name / "still_life.jar",
        "ns": ROOT / "libs/common/natures_spirit.jar",
        "vanillabackport": ROOT / "libs/common/vanillabackport.jar",
        "generated": gen,                                              # added to the jar's resources by build.gradle
        "pack": gen / "resourcepacks" / PACK_NAMESPACE,               # the TOP built-in pack
        "seasonal": gen / "resourcepacks" / SEASONAL_PACK,            # TOP built-in pack, registered only with Ecliptic Seasons
        "assets": gen / "assets" / PACK_NAMESPACE,                    # client resources (Ecliptic Seasons season textures)
        "mod_data": gen,                                               # the mod's own data/ (NeoForge mod_data)
    }


def merge(base: dict, over: dict) -> dict:
    """Deep merge of an edition's overrides into a config (dicts merge, everything else replaces)."""
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def geology_cfg(path, edition: dict) -> dict:
    return merge(json.loads(Path(path).read_text(encoding="utf-8")), edition.get("geology", {}))


def loads_lenient(text: str):
    """json.loads that also accepts // and /* */ comments (Minecraft's reader is lenient; some NS biome files rely on it)."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    out, i, n, in_str = [], 0, len(text), False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
            out.append(c)
        elif c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            i = text.find("*/", i + 2)
            i = n if i < 0 else i + 2
            continue
        else:
            out.append(c)
        i += 1
    return json.loads("".join(out))


class Jar:
    """Read-only view of a mod jar. Source jars are never modified."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        if not self.path.is_file():
            raise FileNotFoundError(f"jar not found: {self.path}")
        self._zip = zipfile.ZipFile(self.path)
        self._names = [i.filename for i in self._zip.infolist() if not i.is_dir()]

    def names(self, prefix: str = "", suffix: str = "") -> list[str]:
        return sorted(n for n in self._names if n.startswith(prefix) and n.endswith(suffix))

    def has(self, name: str) -> bool:
        return name in self._names

    def read_json(self, name: str):
        # utf-8-sig tolerates a BOM, which some datapack authors leave in
        return loads_lenient(self._zip.read(name).decode("utf-8-sig"))

    def read_text(self, name: str) -> str:
        return self._zip.read(name).decode("utf-8-sig")


def dump_json(obj) -> str:
    """Deterministic output: key order preserved, 2-space indent, LF, trailing newline."""
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


class BlockReport:
    """The vanilla `--reports` blocks.json: block id -> {properties: {name: [values]}, ...}.

    Produced by `gradlew runData` (see build.gradle) with the full test-instance mod set loaded, so it
    covers vanilla, VanillaBackport and Nature's Spirit blocks.
    """

    def __init__(self, path: str | Path):
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError(
                f"block report not found: {p}\n"
                "Generate it with `gradlew runData` (writes build/block_report/reports/blocks.json) "
                "or pass --blocks-report.")
        self._blocks = json.loads(p.read_text(encoding="utf-8"))

    def has(self, block_id: str) -> bool:
        return block_id in self._blocks

    def properties(self, block_id: str) -> dict[str, list[str]]:
        return self._blocks[block_id].get("properties", {})

    def ids(self):
        return self._blocks.keys()
