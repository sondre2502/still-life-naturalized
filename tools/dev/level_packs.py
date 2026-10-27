#!/usr/bin/env python3
"""Print the enabled/disabled data packs of a world, in load order (last = highest priority). Test tooling.

    python tools/dev/level_packs.py SAVE_DIR
"""
import gzip
import struct
import sys
from pathlib import Path


def read(buf, i, tag):
    if tag == 1: return struct.unpack_from(">b", buf, i)[0], i + 1
    if tag == 2: return struct.unpack_from(">h", buf, i)[0], i + 2
    if tag == 3: return struct.unpack_from(">i", buf, i)[0], i + 4
    if tag == 4: return struct.unpack_from(">q", buf, i)[0], i + 8
    if tag == 5: return struct.unpack_from(">f", buf, i)[0], i + 4
    if tag == 6: return struct.unpack_from(">d", buf, i)[0], i + 8
    if tag == 7:
        n = struct.unpack_from(">i", buf, i)[0]; return None, i + 4 + n
    if tag == 8:
        n = struct.unpack_from(">H", buf, i)[0]; return buf[i + 2:i + 2 + n].decode("utf-8", "replace"), i + 2 + n
    if tag == 9:
        t, n = buf[i], struct.unpack_from(">i", buf, i + 1)[0]; i += 5; out = []
        for _ in range(n):
            v, i = read(buf, i, t); out.append(v)
        return out, i
    if tag == 10:
        out = {}
        while buf[i] != 0:
            t = buf[i]; n = struct.unpack_from(">H", buf, i + 1)[0]; name = buf[i + 3:i + 3 + n].decode("utf-8", "replace"); i += 3 + n
            out[name], i = read(buf, i, t)
        return out, i + 1
    if tag == 11:
        n = struct.unpack_from(">i", buf, i)[0]; return None, i + 4 + 4 * n
    if tag == 12:
        n = struct.unpack_from(">i", buf, i)[0]; return None, i + 4 + 8 * n
    raise ValueError(tag)


buf = gzip.decompress((Path(sys.argv[1]) / "level.dat").read_bytes())
root, _ = read(buf, 3 + struct.unpack_from(">H", buf, 1)[0], 10)
packs = root["Data"].get("DataPacks", {})
for k in ("Enabled", "Disabled"):
    print(f"{k}:")
    for p in packs.get(k, []):
        print("  ", p)
