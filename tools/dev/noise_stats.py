"""Estimate the value distribution of Still Life's surface-rule noises (a small port of Minecraft's NormalNoise).

The permutation tables are random (the real ones come from the world seed), which does not change the distribution. Used to put real
percentages next to the palette zones and the chalk threshold in reports/geology.md.

    python tools/dev/noise_stats.py [samples]
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

GRAD = [(1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1),
        (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1), (1, 1, 0), (0, -1, 1), (-1, 1, 0), (0, -1, -1)]


class Improved:
    def __init__(self, rng: random.Random):
        self.xo, self.yo, self.zo = rng.random() * 256, rng.random() * 256, rng.random() * 256
        p = list(range(256))
        rng.shuffle(p)
        self.p = p

    @staticmethod
    def _s(t):
        return t * t * t * (t * (t * 6 - 15) + 10)

    def noise(self, x, y, z):
        d, e, f = x + self.xo, y + self.yo, z + self.zo
        i, j, k = math.floor(d), math.floor(e), math.floor(f)
        g, h, l = d - i, e - j, f - k
        p = self.p
        i0, i1 = p[i & 255], p[(i + 1) & 255]
        a0, a1 = p[(i0 + j) & 255], p[(i0 + j + 1) & 255]
        b0, b1 = p[(i1 + j) & 255], p[(i1 + j + 1) & 255]

        def gd(idx, dx, dy, dz):
            gx, gy, gz = GRAD[idx & 15]
            return gx * dx + gy * dy + gz * dz

        c = [gd(p[(a0 + k) & 255], g, h, l), gd(p[(b0 + k) & 255], g - 1, h, l), gd(p[(a1 + k) & 255], g, h - 1, l), gd(p[(b1 + k) & 255], g - 1, h - 1, l),
             gd(p[(a0 + k + 1) & 255], g, h, l - 1), gd(p[(b0 + k + 1) & 255], g - 1, h, l - 1), gd(p[(a1 + k + 1) & 255], g, h - 1, l - 1),
             gd(p[(b1 + k + 1) & 255], g - 1, h - 1, l - 1)]
        sx, sy, sz = self._s(g), self._s(h), self._s(l)

        def lerp(t, a, b):
            return a + t * (b - a)

        x00, x10 = lerp(sx, c[0], c[1]), lerp(sx, c[2], c[3])
        x01, x11 = lerp(sx, c[4], c[5]), lerp(sx, c[6], c[7])
        return lerp(sz, lerp(sy, x00, x10), lerp(sy, x01, x11))


class Perlin:
    def __init__(self, rng, first_octave, amps):
        self.amps = amps
        self.octs = [Improved(rng) if a != 0 else None for a in amps]
        self.d1 = 2.0 ** first_octave
        n = len(amps)
        self.d2 = 2.0 ** (n - 1) / (2.0 ** n - 1)

    def value(self, x, y, z):
        d1, d2, s = self.d1, self.d2, 0.0
        for a, o in zip(self.amps, self.octs):
            if o is not None:
                s += a * o.noise(x * d1, y * d1, z * d1) * d2
            d1 *= 2
            d2 /= 2
        return s


class Normal:
    def __init__(self, rng, first_octave, amps):
        self.a = Perlin(rng, first_octave, amps)
        self.b = Perlin(rng, first_octave, amps)
        nz = [i for i, a in enumerate(amps) if a != 0]
        span = nz[-1] - nz[0]
        self.vf = 0.16666666666666666 / (0.1 * (1.0 + 1.0 / (span + 1)))

    def value(self, x, y, z):
        f = 1.0181268882175227
        return (self.a.value(x, y, z) + self.b.value(x * f, y * f, z * f)) * self.vf


def load(name: str, root: Path):
    j = json.loads((root / f"{name}.json").read_text(encoding="utf-8-sig"))
    return j["firstOctave"], j["amplitudes"]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
    root = Path("X:/x/sl/data/still_life/worldgen/noise")
    rng = random.Random(12345)
    names = ["sedimentary", "intrusion", "river_sediments", "pluton", "pyroclastic"]
    nz = {nm: Normal(rng, *load(nm, root)) for nm in names}
    pts = [(rng.random() * 600000, rng.random() * 600000) for _ in range(n)]
    vals = {nm: [nz[nm].value(x, 0.0, z) for x, z in pts] for nm in names}
    out = {}
    for nm, v in vals.items():
        v2 = sorted(v)
        mean = sum(v) / n
        sd = (sum((a - mean) ** 2 for a in v) / n) ** 0.5
        q = lambda p: v2[int(p * (n - 1))]
        out[nm] = dict(mean=round(mean, 3), sd=round(sd, 3), p05=round(q(.05), 3), p25=round(q(.25), 3), p50=round(q(.5), 3), p75=round(q(.75), 3), p95=round(q(.95), 3))
    print(json.dumps(out, indent=1))
    frac = lambda f: sum(1 for i in range(n) if f(i)) / n
    S, I, R = vals["sedimentary"], vals["intrusion"], vals["river_sediments"]
    print("P(intrusion<-0.2)=%.3f  P(-0.2..0.3)=%.3f  P(>0.3)=%.3f" % (frac(lambda i: I[i] < -0.2), frac(lambda i: -0.2 <= I[i] < 0.3), frac(lambda i: I[i] >= 0.3)))
    print("P(sedimentary<0.1 | sedimentary regime)=%.3f" % (frac(lambda i: I[i] < -0.2 and S[i] < 0.1) / max(1e-9, frac(lambda i: I[i] < -0.2))))
    for t in (0.4, 0.5, 0.55, 0.6, 0.7):
        print("P(river_sediments>%.2f)=%.3f   and intrusion<0.3: %.3f" % (t, frac(lambda i: R[i] > t), frac(lambda i: R[i] > t and I[i] < 0.3)))
    for lo, hi in ((-10, -0.6), (-10, -0.55), (-10, -0.5), (-0.55, -0.15), (-0.5, -0.05), (-0.15, 0.1), (-0.05, 0.1), (-0.1, 0.1), (-0.6, 0.1)):
        print("sedimentary in [%s,%s): %.3f" % (lo, hi, frac(lambda i: lo <= S[i] < hi)))


if __name__ == "__main__":
    main()
