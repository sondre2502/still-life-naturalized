#!/usr/bin/env python3
"""Count blocks per biome in the generated chunks of a world (reads the .mca region files directly). Test tooling.

    python tools/dev/anvil_census.py WORLD_DIR [--min-chunks N] [--blocks substr,substr,...] [--states] [--top N] [--where]

Run `save-all flush` on the server first. For every chunk: the biome of the highest section that has blocks (the surface biome; FreeTerraForged
terrain goes far above y 70, where a fixed section would be underground), and counts of every block whose id contains
one of the --blocks substrings (default: all natures_spirit: blocks plus a few vanilla ones). Prints chunks per biome and the block
counts per biome, so you can check that e.g. cattails only occur in wetland biomes or that no pale oak logs remain in the coastal rainforest.
"""
import struct
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path


def read_nbt(data: bytes):
    pos = 0

    def u8():
        nonlocal pos
        v = data[pos]; pos += 1
        return v

    def fmt(f, n):
        nonlocal pos
        v = struct.unpack_from(f, data, pos)[0]; pos += n
        return v

    def string():
        nonlocal pos
        n = fmt(">H", 2)
        s = data[pos:pos + n].decode("utf-8", "replace"); pos += n
        return s

    def payload(t):
        nonlocal pos
        if t == 1: return fmt(">b", 1)
        if t == 2: return fmt(">h", 2)
        if t == 3: return fmt(">i", 4)
        if t == 4: return fmt(">q", 8)
        if t == 5: return fmt(">f", 4)
        if t == 6: return fmt(">d", 8)
        if t == 7:
            n = fmt(">i", 4); v = data[pos:pos + n]; pos += n; return v
        if t == 8: return string()
        if t == 9:
            et = u8(); n = fmt(">i", 4)
            return [payload(et) for _ in range(n)]
        if t == 10:
            out = {}
            while True:
                tt = u8()
                if tt == 0:
                    return out
                k = string()
                out[k] = payload(tt)
        if t == 11:
            n = fmt(">i", 4); v = struct.unpack_from(f">{n}i", data, pos); pos += 4 * n; return list(v)
        if t == 12:
            n = fmt(">i", 4); v = struct.unpack_from(f">{n}q", data, pos); pos += 8 * n; return list(v)
        raise ValueError(f"bad tag {t}")

    t = u8()
    string()
    return payload(t)


def unpack(longs, bits, count):
    per = 64 // bits
    mask = (1 << bits) - 1
    out = []
    for lv in longs:
        lv &= 0xFFFFFFFFFFFFFFFF
        for _ in range(per):
            out.append(lv & mask)
            lv >>= bits
            if len(out) == count:
                return out
    return out


def chunks_of(region: Path):
    raw = region.read_bytes()
    if len(raw) < 8192:
        return
    for i in range(1024):
        off = struct.unpack_from(">I", raw, i * 4)[0]
        sector, size = off >> 8, off & 0xFF
        if sector == 0 or size == 0:
            continue
        p = sector * 4096
        length = struct.unpack_from(">I", raw, p)[0]
        comp = raw[p + 4]
        body = raw[p + 5:p + 4 + length]
        if comp == 2:
            body = zlib.decompress(body)
        elif comp == 1:
            import gzip
            body = gzip.decompress(body)
        else:
            continue
        yield read_nbt(body)


def main():
    args = sys.argv[1:]
    world = Path(args[0])
    wanted = None
    if "--blocks" in args:
        wanted = args[args.index("--blocks") + 1].split(",")
    min_chunks = int(args[args.index("--min-chunks") + 1]) if "--min-chunks" in args else 1
    states = "--states" in args          # tell double plants' halves apart (lavender[half=upper] ...)
    top_n = int(args[args.index("--top") + 1]) if "--top" in args else 14
    where = defaultdict(list) if "--where" in args else None      # biome -> block x,z of a few of its chunks

    def label(p):
        h = p.get("Properties", {}).get("half")
        return f"{p['Name']}[{h}]" if states and h else p["Name"]

    def interesting(name):
        if wanted is not None:
            return any(w in name for w in wanted)
        return name.startswith("natures_spirit:") or any(w in name for w in ("pale_oak_log", "lily_pad", "leaf_litter", "podzol", "coarse_dirt", "rooted_dirt"))

    chunks_per_biome = Counter()
    counts = defaultdict(Counter)
    n = 0
    for region in sorted((world / "region").glob("r.*.mca")):
        for c in chunks_of(region):
            if c.get("Status") != "minecraft:full" and c.get("Status") != "full":
                continue
            n += 1
            biome = None
            solid = [s for s in c.get("sections", []) if any(p["Name"] not in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")
                                                             for p in s.get("block_states", {}).get("palette", []))]
            surface_y = max((s.get("Y") for s in solid), default=4)
            for s in c.get("sections", []):
                if s.get("Y") == surface_y:
                    bp = s.get("biomes", {})
                    pal = bp.get("palette", [])
                    if len(pal) == 1:
                        biome = pal[0]
                    elif pal:
                        bits = max(1, (len(pal) - 1).bit_length())
                        idx = unpack(bp.get("data", []), bits, 64)
                        biome = pal[idx[42]] if len(idx) > 42 else pal[0]
            biome = (biome or "?").replace("still_life:", "")
            chunks_per_biome[biome] += 1
            if where is not None and len(where[biome]) < 6:
                where[biome].append((c.get("xPos", 0) * 16 + 8, c.get("zPos", 0) * 16 + 8))
            for s in c.get("sections", []):
                bs = s.get("block_states", {})
                pal = bs.get("palette", [])
                want = {i for i, p in enumerate(pal) if interesting(p["Name"])}
                if not want:
                    continue
                if len(pal) == 1:
                    counts[biome][label(pal[0])] += 4096
                    continue
                bits = max(4, (len(pal) - 1).bit_length())
                for v in unpack(bs.get("data", []), bits, 4096):
                    if v in want:
                        counts[biome][label(pal[v])] += 1
    print(f"{n} full chunks, {len(chunks_per_biome)} biomes")
    for b, k in chunks_per_biome.most_common():
        if k >= min_chunks:
            top = ", ".join(f"{name.split(':',1)[1]}={cnt}" for name, cnt in counts[b].most_common(top_n))
            print(f"{b:42s} {k:5d} chunks | {top}")
            if where is not None:
                print(f"{'':42s}   at {where[b]}")


if __name__ == "__main__":
    main()
