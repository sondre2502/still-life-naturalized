#!/usr/bin/env python3
"""Check that the built mod jar contains exactly the generated pack and mod data (byte for byte). Test tooling.

    python tools/dev/verify_modjar.py [JAR] [--edition ftf|lithosphere]
        (default JAR: build/libs/still_life_naturalized-<mod_version>-<edition>.jar; default edition: tools/editions.json)
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from common import edition_cfg, edition_paths  # noqa: E402

args = sys.argv[1:]
edition, _ = edition_cfg(args[args.index("--edition") + 1] if "--edition" in args else None)
if "--edition" in args:
    del args[args.index("--edition"):args.index("--edition") + 2]
paths = edition_paths(edition)
version = next(l.split("=", 1)[1].strip() for l in (ROOT / "gradle.properties").read_text().splitlines() if l.startswith("mod_version="))
jar = Path(args[0]) if args else ROOT / f"build/libs/still_life_naturalized-{version}-{edition}.jar"
pack = paths["pack"]
z = zipfile.ZipFile(jar)
names = {i.filename for i in z.infolist() if not i.is_dir()}
bad = n = 0
# the main pack, the seasonal pack (Ecliptic Seasons only) and the season textures (client assets)
trees_on_disk = {"resourcepacks/still_life_naturalized/": pack, "resourcepacks/still_life_naturalized_seasonal/": paths["seasonal"],
                 "assets/still_life_naturalized/": paths["assets"]}
for prefix, root in trees_on_disk.items():
    for f in root.rglob("*"):
        if f.is_file():
            n += 1
            key = prefix + f.relative_to(root).as_posix()
            if key not in names:
                print("MISSING in jar:", key)
                bad += 1
            elif hashlib.sha256(z.read(key)).digest() != hashlib.sha256(f.read_bytes()).digest():
                print("DIFFERENT:", key)
                bad += 1
extra = [x for x in names if x.startswith(("resourcepacks/", "assets/"))
         and not any(x.startswith(pre) and (root / x[len(pre):]).exists() for pre, root in trees_on_disk.items())]
for x in extra:
    print("EXTRA in jar:", x)
print(f"{jar.name}: generated files on disk {n} (main pack, seasonal pack, season textures), mismatches {bad}, extra entries in jar {len(extra)}")
# the noise settings live in the mod's own data (see tools/generate.py MOD_DATA), not in the pack
mod_data = paths["mod_data"]
md = [f for f in (mod_data / "data").rglob("*") if f.is_file()] if (mod_data / "data").exists() else []
toml_text = z.read("META-INF/neoforge.mods.toml").decode()
need = "freeterraforged" if edition == "ftf" else "mr_lithosphere"
if f'modId = "{need}"\ntype = "required"' not in toml_text:
    print(f"mods.toml does not require {need} (wrong edition jar?)")
    bad += 1
for f in md:
    key = f.relative_to(mod_data).as_posix()
    if key not in names or hashlib.sha256(z.read(key)).digest() != hashlib.sha256(f.read_bytes()).digest():
        print("MISSING/DIFFERENT mod data:", key)
        bad += 1
extra += [x for x in names if x.startswith("data/") and not (mod_data / x).exists()]
print(f"mod data files on disk {len(md)}: {[f.relative_to(mod_data).as_posix() for f in md]}")
print("mods.toml present:", "META-INF/neoforge.mods.toml" in names, "| classes:", sorted(x for x in names if x.endswith(".class")))
toml = z.read("META-INF/neoforge.mods.toml").decode()
print([l.strip() for l in toml.splitlines() if l.strip().startswith(("modId", "version"))][:4])
sys.exit(1 if bad or extra else 0)
