#!/usr/bin/env python3
"""Mondrian, Composition with Red, Blue and Yellow (1930) -- guide v16.2.0.

Canvas 380x382: the supplied photograph includes a frame edge; measurements
below are taken on the cropped painting surface (x 28-1243, y 28-1250 of the
1262x1280 photo), so H = round(380 * 1222 / 1215) = 382.

Feature plan (1.4): no subject / planar / flat colour everywhere / near-
horizontal micro brush direction / invisible grain / sharp edges / limited
palette / even light / signature.  Technique: layer split, clip per colour
region, low-contrast flat field at tier 3 (guide 5.4), signature by visual
tracing (6.2) as fixed shapes at tiers 2-3.

Transparency judgement (5.1): no transparent material is present.  Nothing
is claimed transparent, so no opacity is used anywhere; the flat-field
contrast is achieved with opaque strokes whose lightness differs from the
base by at most about 1.1% (inside the guide's +/-3% band).  No gradient,
no blur: flat colour must stay flat.
"""
import math
import os

W, H = 380, 382
SEED = 19300101

# Measured line bands on the cropped painting (canvas units).
VX1 = (81.3, 92.9)      # main vertical, full height
VX2 = (337.2, 349.7)    # lower-right vertical
HY1 = (113.2, 136.3)    # left horizontal (thicker)
HY2 = (275.8, 285.8)    # main horizontal, full width
HY3 = (324.6, 341.1)    # small right horizontal, stops at x~374.5
HY3_END = 374.5

REGIONS = [  # (name, x, y, w, h, sampled median colour)
    ("white-tl", 0, 0, VX1[0], HY1[0], "#e4e3df"),
    ("red", VX1[1], 0, W - VX1[1], HY2[0], "#dd271f"),
    ("white-ml", 0, HY1[1], VX1[0], HY2[0] - HY1[1], "#e7e7e5"),
    ("blue", 0, HY2[1], VX1[0], H - HY2[1], "#015c9e"),
    ("white-b", VX1[1], HY2[1], VX2[0] - VX1[1], H - HY2[1], "#e7e6e8"),
    ("white-s", VX2[1], HY2[1], W - VX2[1], HY3[0] - HY2[1], "#eeedee"),
    ("yellow", VX2[1], HY3[1], W - VX2[1], H - HY3[1], "#efdb6e"),
]
BLACK = "#11130f"
# Craquelure density per white region (observed: top-left densest).
CRACKLE = {"white-tl": 150, "white-ml": 34, "white-b": 22, "white-s": 0}


class RNG:
    """Park-Miller, fixed seed: same input, byte-identical output."""
    def __init__(self, seed):
        self.s = seed % 2147483647 or 1

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

    def between(self, a, b):
        return a + (b - a) * self()


def shade(hexcol, dl):
    """Shift lightness by dl (fraction), keeping hue."""
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        v = max(0.0, min(1.0, l + dl))
        return "#%02x%02x%02x" % (round(v * 255),) * 3
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    h /= 6
    l = max(0.0, min(1.0, l + dl))
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h * 6) % 2 - 1))
    m = l - c / 2
    seg = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)]
    rr, gg, bb = seg[int(h * 6) % 6]
    return "#%02x%02x%02x" % tuple(round((v + m) * 255) for v in (rr, gg, bb))


def wobbly_band(x0, y0, x1, y1, rng, amp=0.35):
    """Hand-painted black band: rectangle whose long edges wobble slightly."""
    horiz = (x1 - x0) > (y1 - y0)
    n = max(4, int((max(x1 - x0, y1 - y0)) / 46))
    pts = []
    for i in range(n + 1):
        t = i / n
        w = 0 if i in (0, n) else rng.between(-amp, amp)
        pts.append((x0 + (x1 - x0) * t, y0 + w) if horiz else (x0 + w, y0 + (y1 - y0) * t))
    for i in range(n, -1, -1):
        t = i / n
        w = 0 if i in (0, n) else rng.between(-amp, amp)
        pts.append((x0 + (x1 - x0) * t, y1 + w) if horiz else (x1 + w, y0 + (y1 - y0) * t))
    return "M" + " L".join("%.1f %.1f" % p for p in pts) + " Z"


def signature(detail):
    """'P M 30' traced by eye (6.2); measured boxes, baseline y~379.6.
    Tier 1 only marks the field with three short strokes."""
    if detail == 1:
        return ('<path d="M43 378 L47 378 M56 378 L62 378 M71 378 L77 378" '
                'stroke="#0a2c46" stroke-width="1.6" fill="none"/>')
    p = "M43.4 379.4 L43.4 374.8 L46.1 374.8 Q47.6 376.2 46.1 377.4 L43.4 377.4"
    m = "M56.5 379.4 L56.5 374.8 L59.2 378.2 L61.8 374.8 L61.8 379.4"
    three = "M71.6 375.2 Q74.6 374.4 74.4 376.4 Q74.2 377.6 72.8 377.7 Q74.8 377.9 74.6 379.0 Q74.3 380.0 71.5 379.3"
    zero = "M76.2 374.9 Q77.6 374.9 77.5 377.2 Q77.4 379.5 76.1 379.5 Q74.9 379.5 75.0 377.2 Q75.1 375.0 76.2 374.9"
    return ('<path d="%s %s %s %s" stroke="#0a2c46" stroke-width="0.85" '
            'fill="none" stroke-linecap="round"/>' % (p, m, three, zero))


def flat_field(region, count, rng):
    """Low-contrast flat field: near-horizontal opaque micro-strokes,
    lightness within +/-1.1% of base, clipped to the region."""
    name, x, y, w, h, base = region
    buckets = {}
    for _ in range(count):
        cx, cy = x + rng() * w, y + rng() * h
        ln = rng.between(6, 13)
        ang = rng.between(-0.035, 0.035)
        dx, dy = math.cos(ang) * ln / 2, math.sin(ang) * ln / 2
        level = round(rng.between(-11, 11))          # 23 lightness levels
        col = shade(base, level / 1000.0)
        buckets.setdefault(col, []).append(
            "M%.1f %.1f L%.1f %.1f" % (cx - dx, cy - dy, cx + dx, cy + dy))
    return "".join(
        '<path d="%s" stroke="%s" stroke-width="1.0" fill="none" '
        'stroke-linecap="round"/>' % (" ".join(v), k)
        for k, v in sorted(buckets.items()))


def crackle(region, count, rng):
    """Age craquelure: short branching hairlines, opaque, close to base."""
    name, x, y, w, h, base = region
    col = shade(base, -0.055)
    segs = []
    for _ in range(count):
        px, py = x + rng() * w, y + rng() * h
        ang = rng() * math.tau
        for _ in range(int(rng.between(3, 7))):
            step = rng.between(2.5, 5.5)
            nx, ny = px + math.cos(ang) * step, py + math.sin(ang) * step
            segs.append("M%.1f %.1f L%.1f %.1f" % (px, py, nx, ny))
            px, py = nx, ny
            ang += rng.between(-0.9, 0.9)
    return ('<path d="%s" stroke="%s" stroke-width="0.4" fill="none"/>'
            % (" ".join(segs), col))


def build(detail):
    rng = RNG(SEED + detail)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
           'width="%d" height="%d">' % (W, H, W, H)]
    defs = "".join(
        '<clipPath id="c-%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>'
        '</clipPath>' % (n, x, y, w, h) for n, x, y, w, h, _ in REGIONS)
    out.append("<defs>%s</defs>" % defs)
    out.append('<rect x="0" y="0" width="%d" height="%d" fill="#e7e6e3"/>' % (W, H))
    for n, x, y, w, h, col in REGIONS:
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
                   % (x, y, w, h, col))
    if detail >= 2:
        # Texture under the black bands; signature goes on last (fixed shape).
        for region in REGIONS:
            n, x, y, w, h, _ = region
            area = w * h
            count = int(area / (26 if detail == 3 else 260))
            inner = flat_field(region, count, rng)
            if CRACKLE.get(n):
                inner += crackle(region, CRACKLE[n] if detail == 3
                                  else CRACKLE[n] // 3, rng)
            out.append('<g clip-path="url(#c-%s)">%s</g>' % (n, inner))
    bands = [
        (VX1[0], 0, VX1[1], H), (VX2[0], HY2[0], VX2[1], H),
        (0, HY1[0], VX1[1], HY1[1]), (0, HY2[0], W, HY2[1]),
        (VX2[0], HY3[0], HY3_END, HY3[1]),
    ]
    for x0, y0, x1, y1 in bands:
        if detail == 1:
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" '
                       'fill="%s"/>' % (x0, y0, x1 - x0, y1 - y0, BLACK))
        else:
            out.append('<path d="%s" fill="%s"/>'
                       % (wobbly_band(x0, y0, x1, y1, rng), BLACK))
    out.append(signature(detail))
    out.append("</svg>")
    svg = "".join(out)
    assert "opacity" not in svg and "Gradient" not in svg
    assert "<text" not in svg and "<script" not in svg and "filter" not in svg
    return svg


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for tier in (1, 2, 3):
        svg = build(tier)
        with open(os.path.join(here, "tier%d.svg" % tier), "w") as f:
            f.write(svg)
        print("tier%d subpaths=%d bytes=%d" % (tier, svg.count("M"), len(svg)))
