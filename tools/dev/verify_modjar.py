#!/usr/bin/env python3
"""Check that the built mod jar contains exactly the generated pack (byte for byte). Test tooling.

    python tools/dev/verify_modjar.py [JAR]     (default: build/libs/still_life_spirit-<mod_version>.jar)
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
version = next(l.split("=", 1)[1].strip() for l in (ROOT / "gradle.properties").read_text().splitlines() if l.startswith("mod_version="))
jar = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / f"build/libs/still_life_spirit-{version}.jar"
pack = ROOT / "src/main/resources/resourcepacks/still_life_spirit"
z = zipfile.ZipFile(jar)
names = {i.filename for i in z.infolist() if not i.is_dir()}
bad = n = 0
for f in pack.rglob("*"):
    if f.is_file():
        n += 1
        key = "resourcepacks/still_life_spirit/" + f.relative_to(pack).as_posix()
        if key not in names:
            print("MISSING in jar:", key)
            bad += 1
        elif hashlib.sha256(z.read(key)).digest() != hashlib.sha256(f.read_bytes()).digest():
            print("DIFFERENT:", key)
            bad += 1
extra = [x for x in names if x.startswith("resourcepacks/") and not (pack / x[len("resourcepacks/still_life_spirit/"):]).exists()]
print(f"{jar.name}: pack files on disk {n}, mismatches {bad}, extra pack entries in jar {len(extra)}")
print("mods.toml present:", "META-INF/neoforge.mods.toml" in names, "| classes:", sorted(x for x in names if x.endswith(".class")))
toml = z.read("META-INF/neoforge.mods.toml").decode()
print([l.strip() for l in toml.splitlines() if l.strip().startswith(("modId", "version"))][:4])
sys.exit(1 if bad or extra else 0)
