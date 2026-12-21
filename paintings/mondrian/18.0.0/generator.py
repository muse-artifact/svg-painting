#!/usr/bin/env python3
"""Mondrian Composition with Red, Blue and Yellow — guide 18.0.0 tiers.
Deterministic (Park-Miller). Static SVG output, no script/text/external refs.
Geometry measured from original.jpg (painting bounds normalized to canvas,
frame margin excluded); colors pixel-sampled, saturation slightly raised.
"""
import os

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 380, 382

# measured grid (canvas coords)
VX0, VX1 = 82.1, 93.8      # main vertical black band
RX0, RX1 = 339.4, 351.7    # right vertical band (below main horizontal)
HY0, HY1 = 113.5, 136.7    # left horizontal band
MY0, MY1 = 275.9, 286.8    # main horizontal band
SY0, SY1 = 328.2, 342.1    # small horizontal band bottom-right

COLORS = {
    "red": "#dd261b", "blue": "#015c9f", "yellow": "#eeda6d",
    "white_tl": "#e4e3df", "white_ml": "#e7e6e4", "white_b": "#e6e5e6",
    "white_s": "#eeedee", "black": "#11130f",
}
# regions: name, x, y, w, h, color key
REGIONS = [
    ("white-tl", 0, 0, VX0, HY0, "white_tl"),
    ("red", VX1, 0, W - VX1, MY0, "red"),
    ("white-ml", 0, HY1, VX0, MY0 - HY1, "white_ml"),
    ("blue", 0, MY1, VX0, H - MY1, "blue"),
    ("white-b", VX1, MY1, RX0 - VX1, H - MY1, "white_b"),
    ("white-s", RX1, MY1, W - RX1, SY0 - MY1, "white_s"),
    ("yellow", RX1, SY1, W - RX1, H - SY1, "yellow"),
]
BANDS = [  # black bands: x,y,w,h
    (VX0, 0, VX1 - VX0, H),
    (RX0, MY0, RX1 - RX0, H - MY0),
    (0, HY0, VX1, HY1 - HY0),
    (0, MY0, W, MY1 - MY0),
    (RX0, SY0, W - RX0, SY1 - SY0),
]

class RNG:
    def __init__(self, seed=20261222):
        self.s = seed
    def r(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646
    def rr(self, a, b):
        return a + self.r() * (b - a)

def shade(hexcolor, f):
    n = int(hexcolor[1:], 16)
    r, g, b = (n >> 16) & 255, (n >> 8) & 255, n & 255
    r, g, b = [max(0, min(255, round(c * f))) for c in (r, g, b)]
    return f"#{r:02x}{g:02x}{b:02x}"

def base_svg(extra_defs="", body=""):
    clips = "".join(
        f'<clipPath id="c-{name}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/></clipPath>'
        for name, x, y, w, h, _ in REGIONS)
    rects = "".join(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{COLORS[c]}"/>'
        for _, x, y, w, h, c in REGIONS)
    bands = "".join(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{COLORS["black"]}"/>'
        for x, y, w, h in BANDS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{clips}{extra_defs}</defs>'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="{COLORS["white_ml"]}"/>'
            f'{rects}{body}{bands}</svg>')

def signature():
    # "P M 30" bottom of blue block, visual tracing as strokes (fixed shape)
    y0, y1 = 368, 376
    paths = [
        f"M44 {y1} L44 {y0} L48.5 {y0} L48.5 {y0+4} L44 {y0+4}",          # P
        f"M56 {y1} L56 {y0} L60 {y0+5} L64 {y0} L64 {y1}",                  # M
        f"M70 {y0+1} L74 {y0+1} L71.5 {y0+4} L74 {y0+5} L70 {y1-1}",       # 3
        f"M77 {y0+2} L80.5 {y0+2} L80.5 {y1-1} L77 {y1-1} Z",              # 0
    ]
    d = " ".join(paths)
    return f'<path d="{d}" fill="none" stroke="#0a2e4a" stroke-width="1.1" stroke-linecap="round"/>'

def crackle(rng, region, n, opacity):
    name, x, y, w, h, c = region
    segs = []
    for _ in range(n):
        px, py = rng.rr(x + 3, x + w - 3), rng.rr(y + 3, y + h - 3)
        pts = [(px, py)]
        ang = rng.rr(0, 6.283)
        for _ in range(int(rng.rr(3, 7))):
            ang += rng.rr(-0.9, 0.9)
            step = rng.rr(6, 18)
            px += step * __import__("math").cos(ang)
            py += step * __import__("math").sin(ang)
            pts.append((px, py))
        segs.append("M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts))
    return (f'<g clip-path="url(#c-{name})"><path d="{" ".join(segs)}" fill="none" '
            f'stroke="#b9b4a8" stroke-width="0.45" opacity="{opacity}"/></g>')

def tonal_patches(rng, region, n):
    name, x, y, w, h, c = region
    out = []
    for _ in range(n):
        f = rng.rr(0.985, 1.012)
        px, py = rng.rr(x, x + w * 0.7), rng.rr(y, y + h * 0.7)
        pw, ph = rng.rr(w * 0.2, w * 0.45), rng.rr(h * 0.15, h * 0.4)
        out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
                   f'fill="{shade(COLORS[c], f)}" opacity="0.35"/>')
    return f'<g clip-path="url(#c-{name})">{"".join(out)}</g>'

def flat_field(rng, region, density):
    """Low-contrast flat field: short near-horizontal strokes, +-3% lightness."""
    name, x, y, w, h, c = region
    n = max(60, int(w * h * density))
    groups = {}
    for _ in range(n):
        f = rng.rr(0.97, 1.03)
        col = shade(COLORS[c], f)
        px, py = rng.rr(x + 1, x + w - 1), rng.rr(y + 1, y + h - 1)
        ln = rng.rr(5, 13)
        dy = rng.rr(-0.8, 0.8)
        groups.setdefault(col, []).append(
            f"M{px:.1f} {py:.1f} L{px + ln:.1f} {py + dy:.1f}")
    paths = "".join(
        f'<path d="{" ".join(segs)}" fill="none" stroke="{col}" stroke-width="1.05" '
        f'stroke-linecap="round" opacity="0.35"/>' for col, segs in groups.items())
    return f'<g clip-path="url(#c-{name})">{paths}</g>'

def skeleton():
    lines = [
        ("red-mass-envelope", f"M{VX1} 0 L{W} 0 L{W} {MY0} L{VX1} {MY0} Z"),
        ("main-vertical", f"M{(VX0+VX1)/2:.1f} 0 L{(VX0+VX1)/2:.1f} {H}"),
        ("main-horizontal", f"M0 {(MY0+MY1)/2:.1f} L{W} {(MY0+MY1)/2:.1f}"),
        ("left-horizontal", f"M0 {(HY0+HY1)/2:.1f} L{VX1} {(HY0+HY1)/2:.1f}"),
        ("right-vertical", f"M{(RX0+RX1)/2:.1f} {MY0} L{(RX0+RX1)/2:.1f} {H}"),
        ("small-horizontal", f"M{RX0} {(SY0+SY1)/2:.1f} L{W} {(SY0+SY1)/2:.1f}"),
    ]
    paths = "".join(
        f'<path id="{i}" d="{d}" fill="none" stroke="#c0392b" stroke-width="2"/>'
        for i, d in lines)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f4f1ea"/>{paths}</svg>')

def main():
    rng = RNG()
    whites = [r for r in REGIONS if r[0].startswith("white")]
    # tier1: composition blocks only
    t1 = base_svg()
    # tier2: tonal patches + crackle in whites + signature
    body2 = "".join(tonal_patches(rng, r, 7) for r in REGIONS)
    body2 += "".join(crackle(rng, r, 16, 0.32) for r in whites)
    body2 += signature()
    # bands drawn after body in base_svg would cover signature? signature is in blue, bands don't overlap it
    t2 = base_svg(body=body2)
    # tier3: low-contrast flat field per region + crackle + signature on top
    body3 = "".join(flat_field(rng, r, 0.045) for r in REGIONS)
    body3 += "".join(crackle(rng, r, 22, 0.3) for r in whites)
    body3 += signature()
    t3 = base_svg(body=body3)
    for name, svg in [("skeleton.svg", skeleton()), ("tier1.svg", t1),
                      ("tier2.svg", t2), ("tier3.svg", t3)]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        print(name, "subpaths(M)=", svg.count("M"), "bytes=", len(svg))

if __name__ == "__main__":
    main()
