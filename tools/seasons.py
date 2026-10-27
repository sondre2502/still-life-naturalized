"""Seasons stage: Ecliptic Seasons season textures for the fixed-colour leaves and plants this mod places.

Nature's Spirit's maple and yellow aspen leaves and VanillaBackport's poplar leaves and red shrub have their autumn colour baked into the
texture, so with Ecliptic Seasons they would stay red or yellow all year; willow stays green through autumn; flowers bloom all year. Ecliptic Seasons reads `assets/<ns>/eclipticseasons/season_textures/*.json`
(model -> texture per season, with transitions on the solar terms), the same mechanism its own BWG bundle uses for aspen and zelkova. This
stage makes the missing textures from the originals, so the leaf shapes stay the mod's own:

  * green seasons: every pixel is recoloured along a green ramp by its brightness rank (the dark gaps stay dark, the highlights light);
  * autumn: the original texture;
  * winter: bare: only the darkest share of the pixels stays, as twig-coloured specks, plus a few dry leaves (nothing white or frosty;
    Ecliptic Seasons adds its own snow where it snows);
  * flowers out of their season ("rest"): the petals take the plant's own stem and leaf colours, so the clump stays as foliage.

Without Ecliptic Seasons nothing reads these files.
"""
from __future__ import annotations

import json
import random
from collections import OrderedDict
from dataclasses import dataclass, field

import pngio
from common import PACK_NAMESPACE

SEASONS = ("spring", "summer", "autumn", "winter")
TRANSITIONS = (("beginning_of_spring", "winter", "spring"), ("beginning_of_summer", "spring", "summer"),
               ("beginning_of_autumn", "summer", "autumn"), ("beginning_of_winter", "autumn", "winter"))


@dataclass
class SeasonPlan:
    files: "OrderedDict[str, bytes]" = field(default_factory=OrderedDict)    # path under assets/still_life_naturalized/ -> bytes
    rows: list = field(default_factory=list)                                  # (id, model, {season: texture id})
    sheet: bytes = b""


def _hex(c: str):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _lum(p):
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def _texture(jars: dict, cfg_jar: str, tex: str):
    ns, path = tex.split(":", 1)
    return pngio.read(jars[cfg_jar]._zip.read(f"assets/{ns}/textures/{path}.png"))


def _ramp(spec, jars):
    """A ramp is a list of colours, dark to light, or {"tint": texture, "jar": ..., "color": "#rrggbb"}: the brightness spread of a
    grey, biome-tinted texture (a vanilla-style leaf) multiplied by a foliage colour, so the green matches tinted leaves."""
    if isinstance(spec, list):
        return [_hex(c) for c in spec]
    w, h, px = _texture(jars, spec["jar"], spec["tint"])
    col = _hex(spec["color"])
    vals = sorted(_lum(p) for row in px[:w] for p in row if p[3] > 0)
    picks = [vals[int(i * (len(vals) - 1) / 7)] for i in range(8)]
    return [tuple(min(255, round(v * c / 255)) for c in col) for v in picks]


def _along(ramp, t):
    t = min(max(t, 0.0), 1.0) * (len(ramp) - 1)
    i = min(int(t), len(ramp) - 2)
    f = t - i
    return tuple(round(ramp[i][k] * (1 - f) + ramp[i + 1][k] * f) for k in range(3))


def _ranks(px, w):
    """Brightness rank (0 = darkest, 1 = brightest) of every opaque pixel of the first frame."""
    pts = [(x, y) for y in range(w) for x in range(w) if px[y][x][3] > 0]
    pts.sort(key=lambda q: _lum(px[q[1]][q[0]]))
    n = max(1, len(pts) - 1)
    return {q: i / n for i, q in enumerate(pts)}


def recolour(w, h, px, ramp):
    w = min(w, h) if h > w else w
    ranks = _ranks(px, w)
    out = [[(0, 0, 0, 0)] * w for _ in range(w)]
    for (x, y), r in ranks.items():
        out[y][x] = _along(ramp, r) + (px[y][x][3],)
    return w, w, out


def bare(w, h, px, twigs, keep, dry, dry_share, seed):
    w = min(w, h) if h > w else w
    ranks = _ranks(px, w)
    rnd = random.Random(seed)
    out = [[(0, 0, 0, 0)] * w for _ in range(w)]
    for (x, y), r in sorted(ranks.items()):
        if r < keep:
            out[y][x] = _along(twigs, r / keep) + (255,)
        elif rnd.random() < dry_share:
            out[y][x] = _along(dry, rnd.random()) + (255,)
    return w, w, out


def _hsv(p):
    r, g, b = (c / 255 for c in p[:3])
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    if d == 0:
        h = 0.0
    elif mx == r:
        h = (60 * ((g - b) / d)) % 360
    elif mx == g:
        h = 60 * ((b - r) / d) + 120
    else:
        h = 60 * ((r - g) / d) + 240
    return h, (d / mx if mx else 0.0), mx


def _is_petal(p) -> bool:
    """Flower pixels: clearly coloured but not green/olive (purple, blue, pink, red, orange), or pale cream/white petals."""
    h, s, v = _hsv(p)
    if s < 0.3:
        # white heather and white wisteria petals: pale and not green-tinged (grey-green stems are darker or green-hued)
        return v > 0.72 or (v > 0.5 and s > 0.08 and not 45 <= h <= 175)
    return not 45 <= h <= 175


def rest(w, h, px, tone=1.0):
    """The plant out of flower: every petal pixel takes a colour from the plant's own stems and leaves (by brightness rank), so the
    clump keeps its shape as green foliage."""
    stems = sorted((p for row in px[:h] for p in row[:w] if p[3] > 0 and not _is_petal(p)), key=_lum)
    if not stems:
        return w, h, px
    ramp = [stems[int(i * (len(stems) - 1) / 5)][:3] for i in range(6)]
    petals = sorted(((x, y) for y in range(h) for x in range(w) if px[y][x][3] > 0 and _is_petal(px[y][x])), key=lambda q: _lum(px[q[1]][q[0]]))
    out = [list(row[:w]) for row in px[:h]]
    n = max(1, len(petals) - 1)
    for i, (x, y) in enumerate(petals):
        c = _along(ramp, 0.15 + 0.7 * i / n)
        out[y][x] = tuple(min(255, round(v * tone)) for v in c) + (px[y][x][3],)
    return w, h, out


def plan_seasons(cfg: dict, jars: dict) -> SeasonPlan:
    plan = SeasonPlan()
    if not cfg.get("enabled", True):
        return plan
    ramps = {k: _ramp(v, jars) for k, v in cfg["ramps"].items() if not k.startswith("_")}
    presets = cfg["presets"]
    ns = PACK_NAMESPACE
    for e in cfg["textures"]:
        if e.get("enabled", True) is False:
            continue
        spec = dict(presets[e["preset"]]) if "preset" in e else {}
        spec.update({k: v for k, v in e.items() if k in SEASONS})
        w, h, px = _texture(jars, e["jar"], e["texture"])
        tex_of = {}
        for season in SEASONS:
            how = spec.get(season, "original")
            if how == "original":
                tex_of[season] = e["texture"]
                continue
            if "rest" in how:
                img = rest(w, h, px, how["rest"].get("tone", 1.0) if isinstance(how["rest"], dict) else 1.0)
            elif "ramp" in how:
                img = recolour(w, h, px, ramps[how["ramp"]])
            elif "bare" in how:
                img = bare(w, h, px, ramps[how["bare"]], how.get("keep", 0.3), ramps[how.get("dry", how["bare"])],
                           how.get("dry_share", 0.05), e["id"])
            else:
                raise SystemExit(f"seasons.json {e['id']} {season}: use \"original\", {{\"ramp\": ...}}, {{\"bare\": ...}} or {{\"rest\": {{}}}}")
            rel = f"block/seasonal/{e['id']}_{season}"
            plan.files[f"textures/{rel}.png"] = pngio.encode(*img)
            tex_of[season] = f"{ns}:{rel}"
        key = e.get("key", "all")
        slices = [OrderedDict(textures=[{key: tex_of[s]}], season=s) for s in SEASONS]
        slices += [OrderedDict(transition_textures=[{key: tex_of[a]}, {key: tex_of[b]}], solar_term=term) for term, a, b in TRANSITIONS]
        j = OrderedDict(target=[e["model"]], slices=slices)
        plan.files[f"eclipticseasons/season_textures/{e['id']}.json"] = (json.dumps(j, indent=2) + "\n").encode()
        plan.rows.append((e["id"], e["model"], tex_of))
    return plan
