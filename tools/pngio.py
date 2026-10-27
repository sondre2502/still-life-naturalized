"""Tiny PNG reader and writer (8-bit, non-interlaced), so the generator needs no image library."""
import struct
import zlib


def read(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, plte, trns = 8, b"", None, None
    while pos < len(data):
        ln, = struct.unpack(">I", data[pos:pos + 4])
        typ = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, depth, ctype, _, _, inter = struct.unpack(">IIBBBBB", body)
        elif typ == b"PLTE":
            plte = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif typ == b"tRNS":
            trns = body
        elif typ == b"IDAT":
            idat += body
    assert inter == 0, "interlaced"
    raw = zlib.decompress(idat)
    if ctype == 3:
        bpp_bits = depth
        ch = 1
    else:
        assert depth == 8, depth
        ch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
        bpp_bits = 8 * ch
    stride = (w * bpp_bits + 7) // 8
    bpp = max(1, bpp_bits // 8)
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    px = []
    for line in rows:
        out = []
        if ctype == 3:
            per = 8 // depth
            for x in range(w):
                byte = line[x // per]
                idx = (byte >> (8 - depth * (x % per + 1))) & ((1 << depth) - 1)
                r, g, b = plte[idx]
                a = trns[idx] if trns and idx < len(trns) else 255
                out.append((r, g, b, a))
        else:
            for x in range(w):
                v = line[x * ch:(x + 1) * ch]
                if ctype == 0:
                    out.append((v[0], v[0], v[0], 255))
                elif ctype == 4:
                    out.append((v[0], v[0], v[0], v[1]))
                elif ctype == 2:
                    out.append((v[0], v[1], v[2], 255))
                else:
                    out.append(tuple(v))
        px.append(out)
    return w, h, px


def encode(w, h, px) -> bytes:
    """RGBA rows -> PNG bytes."""
    raw = b"".join(b"\0" + bytes(c for p in row for c in p) for row in px)

    def chunk(t, b):
        return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def write(path, w, h, px):
    with open(path, "wb") as f:
        f.write(encode(w, h, px))


def sheet(path, images, scale=8, pad=4, bg=(60, 60, 60, 255)):
    """images: list of (w,h,px); first frame only (top square) for animated."""
    tiles = []
    for w, h, px in images:
        tiles.append([row[:w] for row in px[:w]] if h > w else px)
    side = max(len(t) for t in tiles) * scale
    W = len(tiles) * (side + pad) + pad
    H = side + 2 * pad
    out = [[bg] * W for _ in range(H)]
    for k, t in enumerate(tiles):
        ox = pad + k * (side + pad)
        for y in range(len(t) * scale):
            for x in range(len(t[0]) * scale):
                p = t[y // scale][x // scale]
                if p[3] > 0:
                    a = p[3] / 255
                    out[pad + y][ox + x] = tuple(int(p[i] * a + bg[i] * (1 - a)) for i in range(3)) + (255,)
    write(path, W, H, out)
