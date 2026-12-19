#!/usr/bin/env python3
"""Starry Night redrawn per painting-to-svg-method v16.2.0 (feature-table driven,
see features.md). Canvas 380x301 (original 1100x871). Composition parameters
carried from previous versions, corrected by grid overlay (tenth star added
at (222,33)). Techniques from the 1.4 lookup: flow field (thick paint +
vortex), horizontal wavy band field (lower sky), concentric-arc halo
generator per light point (multi-point light), pattern fill for tree crowns,
form-following strokes for cypress / hills / roofs, broken edges.
Fixed seed; output is static SVG.

v16.2.0: coarse grain (guide 1.4: main strokes width >=3, low density).
Transparency judgement (guide 5.1): star/moon halos are glow, explicitly
not a transparent material, and no occluded form shows through them --
so no opacity/translucent overlay anywhere; halos are opaque concentric
broken arc strokes with density/width/colour-temperature falloff.
Thick-paint forms are modelled by the strokes themselves (impasto), so
no gradient base is used (a flat gradient would erase the stroke form).
No gradients at all. Halos are concentric broken
arc strokes only, with density/width/brightness falling off outward;
shadows and the village darks are built from opaque stroke density;
the cypress is directional (vertical flame) strokes."""
import math, re

W, H = 380, 301
# x, y, halo_r, core_r  (measured; see features.md)
STARS = [
    (36, 18, 22, 6), (88, 50, 16, 7), (122, 18, 14, 4), (152, 22, 11, 4),
    (222, 33, 24, 5), (260, 73, 18, 4), (122, 100, 12, 3.5),
    (132, 156, 27, 5), (48, 143, 15, 5), (16, 137, 10, 3),
]
MOON = (345, 52, 23, 44)          # cx, cy, crescent_r, halo_r
SWIRLS = [(172, 108, 62), (256, 140, 38)]   # cx, cy, radius

C = dict(
    sky_top="#1e3172", sky_mid="#273f88", sky_low="#42639e",
    pale="#b8c8da", wave="#e8ecd4", wave2="#d3deb9",
    yellow="#f0c832", core="#f7dc55", orange="#e09a14",
    hill_far="#2c4484", hill_near="#33549c", mountain="#16264e",
    village="#1d2c4c", roof_dark="#101e38", roof_light="#687c92",
    wall="#3a4c62", wall_dark="#24344a", window="#e0bc40",
    cypress="#08120c", cypress2="#102016", cypress_hi="#1c3222",
    tree="#2c4a70", tree2="#35606a",
)

DEFS = "<defs></defs>"  # clipPaths only; no gradients


class RNG:
    def __init__(self, seed=20261219):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


def spiral(cx, cy, r_max, turns, phase=0.0, squash=0.88):
    pts = []
    for i in range(81):
        t = i / 80
        a = phase + t * turns * 2 * math.pi
        r = 3 + t * (r_max - 3)
        pts.append((cx + r * math.cos(a), cy + r * squash * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def star(x, y, hr, cr, detail=False):
    # opaque stepped halo discs (tier1/2 skeleton); tier3 uses arc density
    s = [f'<circle cx="{x}" cy="{y}" r="{hr*0.58:.1f}" fill="#5f7f92"/>',
         f'<circle cx="{x}" cy="{y}" r="{hr*0.4:.1f}" fill="#d5d29e"/>']
    if detail:  # broken concentric arc rings over the discs
        for k, (rr, col) in enumerate([(0.95, "#6f92b8"), (0.74, "#a9bf9e"),
                                       (0.52, "#e9e2a8")]):
            s.append(f'<circle cx="{x+1}" cy="{y}" r="{hr*rr:.1f}" fill="none" '
                     f'stroke="{col}" stroke-width="3" '
                     f'stroke-dasharray="{9+k*3} {7+k}"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{cr:.1f}" fill="{C["core"]}"/>')
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{cr*0.45:.1f}" fill="{C["orange"]}"/>')
    return "".join(s)


def moon(detail=False, discs=True):
    x, y, r, hr = MOON
    s = [f'<circle cx="{x}" cy="{y}" r="{hr*0.66:.0f}" fill="#7d947f"/>',
         f'<circle cx="{x}" cy="{y}" r="{hr*0.5:.0f}" fill="#ddd8a2"/>'] if discs else []
    if detail:
        for k, (rr, col) in enumerate([(0.98, "#7d9c9a"), (0.82, "#b3c298"),
                                       (0.64, "#ece5ac")]):
            s.append(f'<circle cx="{x+1}" cy="{y}" r="{hr*rr:.0f}" fill="none" '
                     f'stroke="{col}" stroke-width="3.2" '
                     f'stroke-dasharray="{12+k*4} {8}"/>')
    # crescent: thick golden body right, horns left, concave bite upper-left
    s.append(f'<path d="M{x-r*0.78:.0f} {y-r*0.82:.0f} '
             f'C{x-r*0.1:.0f} {y-r*1.05:.0f} {x+r*0.95:.0f} {y-r*0.72:.0f} {x+r*0.98:.0f} {y+r*0.05:.0f} '
             f'C{x+r*1.0:.0f} {y+r*0.78:.0f} {x+r*0.25:.0f} {y+r*1.02:.0f} {x-r*0.55:.0f} {y+r*0.88:.0f} '
             f'C{x-r*0.02:.0f} {y+r*0.66:.0f} {x+r*0.08:.0f} {y+r*0.08:.0f} {x-r*0.08:.0f} {y-r*0.45:.0f} '
             f'C{x-r*0.05:.0f} {y-r*0.78:.0f} {x-r*0.45:.0f} {y-r*0.92:.0f} {x-r*0.78:.0f} {y-r*0.82:.0f} Z" '
             f'fill="{C["yellow"]}"/>')
    if detail:
        s.append(f'<path d="M{x+r*0.35:.0f} {y-r*0.75:.0f} A{r*0.92:.0f} {r*0.92:.0f} 0 0 1 {x+r*0.3:.0f} {y+r*0.8:.0f}" '
                 f'fill="none" stroke="{C["orange"]}" stroke-width="2" stroke-dasharray="6 4"/>')
    return "".join(s)


def ridge(x):
    """Hill skyline y at x (piecewise linear through measured points)."""
    pts = [(0, 228), (55, 222), (105, 214), (150, 208), (185, 202),
           (215, 196), (240, 190), (280, 178), (318, 160), (380, 150)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def hills(detail=False):
    s = [f'<path d="M0 228 C40 220 75 216 105 214 C140 206 175 200 205 198 '
         f'C245 190 285 176 318 160 L380 150 L380 301 L0 301 Z" fill="{C["hill_far"]}"/>',
         f'<path d="M138 252 C160 222 196 202 228 200 C254 198 268 210 264 226 '
         f'C238 244 176 256 138 252 Z" fill="#223a76"/>',
         f'<path d="M212 301 C222 254 272 226 330 208 C352 202 368 198 380 196 '
         f'L380 301 Z" fill="{C["hill_near"]}"/>',
         f'<path d="M282 192 L306 172 L326 160 L348 152 L380 148 L380 170 '
         f'C348 172 318 182 298 196 C288 200 280 198 282 192 Z" fill="{C["mountain"]}"/>']
    if detail:
        s.append(f'<path d="M205 234 C250 216 310 200 380 188" fill="none" stroke="#5d7cae" stroke-width="2"/>')
        s.append(f'<path d="M0 228 C40 220 75 216 105 214 C140 206 175 200 205 198" fill="none" stroke="#46619f" stroke-width="2"/>')
        r = RNG(777)
        for i in range(26):  # slope strokes following the hillside
            x = 215 + r() * 155
            y = 196 - (x - 215) * 0.05 + r() * 22
            s.append(f'<path d="M{x:.0f} {y:.0f} L{x+13:.0f} {y-4:.0f}" stroke="{"#5d84c4" if i % 2 else "#2c4484"}" '
                     f'stroke-width="2.2" stroke-linecap="round"/>')
    return "".join(s)


# houses: x, y(top of wall), w, h, lit-roof colour, lit windows [(dx,dy),...]
HOUSES = [
    (152, 260, 18, 10, "#8a4a3a", [(4, 3)]),          # reddish roof, left of church
    (240, 254, 22, 11, "#5d7186", [(14, 4)]),
    (266, 258, 17, 10, "#46586e", []),
    (288, 252, 24, 12, "#6b7f96", [(5, 4), (16, 6)]),
    (318, 256, 22, 11, "#54687f", [(15, 4)]),
    (346, 260, 24, 10, "#46586e", [(6, 4)]),
    (228, 282, 30, 14, "#7d8fa5", [(8, 5)]),          # pale striped foreground roof
    (264, 286, 24, 12, "#5d7186", []),
    (296, 280, 30, 14, "#6b7f96", [(20, 5)]),
    (340, 286, 28, 12, "#54687f", [(5, 4)]),
    (196, 284, 26, 13, "#46586e", [(16, 5)]),
    (172, 266, 16, 9, "#46586e", []),
    (238, 268, 18, 9, "#54687f", [(10, 3)]),
    (278, 270, 16, 9, "#3c4c60", []),
    (308, 268, 18, 9, "#54687f", [(4, 3)]),
    (352, 272, 20, 9, "#46586e", []),
    (160, 282, 20, 11, "#3c4c60", [(12, 4)]),
    (150, 252, 14, 8, "#54687f", []), (240, 244, 15, 8, "#46586e", [(6, 3)]),
    (262, 246, 13, 8, "#5d7186", []), (300, 244, 16, 8, "#46586e", [(9, 3)]),
    (330, 246, 15, 8, "#54687f", []), (356, 250, 16, 9, "#3c4c60", [(5, 3)]),
    (176, 256, 13, 8, "#46586e", [(5, 3)]), (318, 274, 15, 8, "#3c4c60", [(8, 3)]),
    (346, 278, 17, 9, "#54687f", []), (212, 272, 15, 9, "#46586e", [(6, 3)]),
]


def house(x, y, w, h, roof_light, wins, detail=False):
    ridge_x, ridge_y = x + w * 0.42, y - 7
    wall = ["#46586e", "#52647c", "#3e5068", "#5d7186"][x % 4]
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{wall}"/>']
    if detail:
        s.append(f'<rect x="{x}" y="{y}" width="{w*0.45:.0f}" height="{h}" fill="{C["wall_dark"]}"/>')
    s += [f'<polygon points="{x-2},{y} {ridge_x:.0f},{ridge_y} {x+w*0.45:.0f},{y}" fill="{C["roof_dark"]}"/>',
          f'<polygon points="{ridge_x:.0f},{ridge_y} {x+w+2},{y} {x+w*0.45:.0f},{y}" fill="{roof_light}"/>']
    if detail:
        for i in range(3):  # tile strokes along the lit slope
            t = 0.25 + i * 0.25
            s.append(f'<path d="M{ridge_x+(x+w-ridge_x)*t:.0f} {ridge_y+(y-ridge_y)*t:.0f} '
                     f'L{x+w*0.45+(w*0.55)*t:.0f} {y-1}" stroke="{C["roof_dark"]}" stroke-width="1"/>')
        for dx, dy in wins:
            s.append(f'<rect x="{x+dx}" y="{y+dy}" width="3" height="4.5" fill="{C["window"]}"/>')
    else:
        for dx, dy in wins:
            s.append(f'<rect x="{x+dx}" y="{y+dy}" width="3.5" height="4.5" fill="{C["window"]}"/>')
    return "".join(s)


def church(detail=False):
    s = [f'<rect x="197" y="243" width="34" height="25" fill="#66788c"/>',
         f'<polygon points="194,245 214,226 214,245" fill="{C["roof_dark"]}"/>',
         f'<polygon points="214,226 234,245 214,245" fill="#46586e"/>',
         f'<rect x="210.5" y="233" width="8" height="35" fill="#687c92"/>',
         f'<rect x="210.5" y="233" width="3" height="35" fill="#46586e"/>',
         f'<polygon points="211,235 214.5,191 218,235" fill="#7d8fa5"/>',
         f'<polygon points="211,235 214.5,191 214.5,235" fill="#46586e"/>']
    if detail:
        s += [f'<path d="M214.5 192 L214.5 187 M212 189.5 L217 189.5" stroke="#aebacd" stroke-width="1.3"/>',
              f'<path d="M212 240 a2.5 4 0 0 1 5 0 l0 7 l-5 0 Z" fill="{C["roof_dark"]}"/>',
              f'<path d="M199 250 a3 5 0 0 1 6 0 l0 10 l-6 0 Z" fill="{C["roof_dark"]}"/>',
              f'<path d="M224 250 a3 5 0 0 1 6 0 l0 10 l-6 0 Z" fill="{C["window"]}"/>',
              f'<path d="M194 268 L234 268" stroke="{C["roof_dark"]}" stroke-width="1.6"/>']
    return "".join(s)


def tree_units(detail=False, count=None, seed=4242):
    """Pattern fill: scalloped crown unit tiled over the tree band and the
    foreground bushes; bigger and denser at the right, as in the original."""
    r = RNG(seed)
    s = []
    n = count if count is not None else (110 if detail else 7)
    for _ in range(n):
        u = r()
        x = 148 + (u ** 0.8) * 232          # bias right
        y = 222 + r() * 48 - (x - 148) / 232 * 6
        rad = 3.0 + r() * 4.0 + (x - 148) / 232 * 3.0
        if 188 < x < 242 and y > 236:       # keep the church clear
            continue
        col = ["#1a3454", "#1e3c44", "#224468", "#24484a", "#162c44"][int(r() * 5)]
        s.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rad:.0f}" ry="{rad*0.68:.0f}" fill="{col}"/>')
        if detail and r() < 0.75:
            s.append(f'<path d="M{x-rad*0.8:.0f} {y:.0f} a{rad*0.85:.0f} {rad*0.6:.0f} 0 0 1 {rad*1.6:.0f} {-rad*0.15:.0f}" '
                     f'fill="none" stroke="#3d6276" stroke-width="2.6" stroke-linecap="round"/>')
            s.append(f'<path d="M{x-rad*0.55:.0f} {y+rad*0.35:.0f} a{rad*0.6:.0f} {rad*0.42:.0f} 0 0 1 {rad*1.1:.0f} {-rad*0.1:.0f}" '
                     f'fill="none" stroke="#2e5240" stroke-width="2.6" stroke-linecap="round"/>')
    # foreground bushes, bottom-left and bottom-right corners
    for cx0, cy0 in [(24, 292), (362, 290)]:
        for i in range(5 if detail else 1):
            x, y = cx0 + (r() - 0.5) * 44, cy0 + (r() - 0.5) * 12
            rad = 9 + r() * 8
            s.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rad:.0f}" ry="{rad*0.62:.0f}" fill="{"#24381f" if cx0 < 100 else C["tree"]}"/>')
            if detail:
                s.append(f'<path d="M{x-rad*0.8:.0f} {y:.0f} a{rad*0.85:.0f} {rad*0.55:.0f} 0 0 1 {rad*1.6:.0f} {-rad*0.15:.0f}" '
                         f'fill="none" stroke="{"#466e32" if cx0 < 100 else "#527e90"}" stroke-width="2.8" stroke-linecap="round"/>')
    return "".join(s)


def village(detail=False, part="all"):
    s = []
    if part != "church":
        s.append(f'<path d="M146 246 C190 236 240 244 290 238 C330 234 360 240 380 236 '
                 f'L380 301 L146 301 Z" fill="{C["village"]}"/>')
        s.append(tree_units(detail))
        s += [house(*h, detail=detail) for h in (HOUSES if detail else [HOUSES[i] for i in (0,1,3,4,5,10,13)])]
    if part != "houses":
        s.append(church(detail))
    return "".join(s)


# Flame silhouette control points (clockwise from the tip); Catmull-Rom smoothed.
CYP_PTS = [(70, 16), (74, 38), (72, 66), (78, 94), (84, 120), (88, 148),
           (94, 176), (100, 204), (107, 186), (116, 168), (120, 196),
           (128, 226), (142, 256), (158, 282), (170, 301),
           (34, 301), (36, 272), (42, 240), (40, 214), (50, 188),
           (46, 156), (54, 128), (56, 100), (63, 126), (64, 92),
           (60, 58), (64, 34)]


def catmull(pts, closed=True):
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(6):
            t = j / 6
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                                    (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t +
                                    (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                             for k in (0, 1)))
    return out


CYP_POLY = catmull(CYP_PTS)
CYPRESS_D = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in CYP_POLY) + " Z"


def cypress(detail=False):
    s = [f'<path d="{CYPRESS_D}" fill="{C["cypress"]}"/>']
    if detail:  # inner flame tongues, dark green and brown
        s.append(f'<path d="M74 60 Q82 120 80 180 Q84 240 96 301 L66 301 Q62 220 66 150 Q68 100 74 60 Z" '
                 f'fill="{C["cypress2"]}"/>')
        s.append(f'<path d="M114 190 Q130 234 144 301 L116 301 Q110 242 114 190 Z" '
                 f'fill="#101e14"/>')
        r = RNG(31337)
        inner = []
        for i in range(30):  # vertical wavy flame strokes, clipped
            x = 52 + r() * 100
            top = 40 + abs(x - 72) * 1.9 + r() * 30
            if top > 250:
                continue
            col = "#2e2114" if i % 6 == 0 else "#16281c"
            inner.append(f'<path d="M{x:.0f} 298 C{x-13:.0f} 258 {x+11:.0f} 222 {x-10:.0f} 190 '
                     f'C{x+8:.0f} 160 {x-5:.0f} 118 {x+1:.0f} {top:.0f}" fill="none" '
                     f'stroke="{col}" stroke-width="{2.8 + (i % 3) * 0.4:.1f}" stroke-linecap="round" '
                     f'stroke-dasharray="{10 + i % 8} {5 + i % 4}"/>')
        s.append(f'<g clip-path="url(#cypreg)">{"".join(inner)}</g>')
    return "".join(s)


def sky_waves(detail=False):
    s = []
    # pale wavy bands: right sweep, lower band, left wave, upper-left flow
    bands = [("M205 208 C275 184 335 156 385 120", 22),
             ("M95 218 C175 202 265 194 335 174", 17),
             ("M-5 196 C25 182 48 168 62 150", 15),
             ("M-5 100 C45 82 105 70 165 64", 10)]
    for d, wdt in (bands if detail else bands[:3]):
        # pale band: broad opaque strokes stacked, palest at centre
        for off, col, wd, dash in [(-wdt*0.3, "#4a6cae", wdt*0.36, "42 10" if detail else "none"),
                                   (0, "#7d9cbe", wdt*0.34, "38 9" if detail else "none"),
                                   (wdt*0.18, "#c2d0b8", wdt*0.22, "32 9" if detail else "none")]:
            s.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{wd:.1f}" '
                     f'stroke-dasharray="{dash}" stroke-linecap="round" '
                     f'transform="translate(0 {off:.0f})"/>')
        if detail:
            s.append(f'<path d="{d}" fill="none" stroke="{C["wave2"]}" stroke-width="3.4" '
                     f'stroke-dasharray="30 9" stroke-linecap="round" transform="translate(0 7)"/>')
            s.append(f'<path d="{d}" fill="none" stroke="#2c4476" stroke-width="3" '
                     f'stroke-dasharray="26 10" stroke-linecap="round" transform="translate(0 -8)"/>')
    for cx, cy, rad in SWIRLS:  # offset-phase spiral arms, broad strokes
        for k in range(4 if not detail else 8):
            s.append(f'<path d="{spiral(cx+k*3-10, cy+k*2-8, rad*((0.42+0.1*k) if detail else (0.4+0.15*k)), 1.35, k*1.05)}" fill="none" '
                     f'stroke="{"#5578b2" if k % 2 else "#2e4a96"}" stroke-width="{5.8-k*0.45:.1f}" '
                     f'stroke-dasharray="36 12" stroke-linecap="round"/>')
    return "".join(s)


def sky_texture():
    r = RNG(2024)
    s = []
    for i in range(340):
        x, y = r() * 360, 8 + r() * 200
        if y > ridge(x) - 4:
            continue
        ln = 13 + r() * 18
        # direction: base flow right + tangent around the two swirls
        vx, vy = 1.0, -0.08
        for cx, cy, rad in SWIRLS:
            dx, dy = (x - cx) * 0.8, y - cy
            d = math.hypot(dx, dy) or 1
            f = 2.2 * math.exp(-d * d / (2 * rad * rad))
            vx += -dy / d * f; vy += dx / d * f
        n = math.hypot(vx, vy) or 1
        ux, uy = vx / n, vy / n
        mx, my = x + ux * ln / 2 - uy * 3, y + uy * ln / 2 + ux * 3
        col = ["#22397e", "#33549c", "#4a6ca6", "#1c2f6e", "#5d84ae"][int(r() * 5)]
        s.append(f'<path d="M{x:.0f} {y:.0f} Q{mx:.0f} {my:.0f} {x+ux*ln:.0f} {y+uy*ln:.0f}" fill="none" '
                 f'stroke="{col}" stroke-width="3.4" stroke-linecap="round" '
                 f'stroke-dasharray="12 5"/>')
    return "".join(s)


def tier(detail=False):
    defs = DEFS.replace('</defs>', f'<clipPath id="cypreg"><path d="{CYPRESS_D}"/></clipPath></defs>')
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        defs, f'<rect width="{W}" height="{H}" fill="{C["sky_mid"]}"/>',
        f'<path d="M0 186 C80 164 170 182 260 162 C320 150 355 152 380 140 L380 301 L0 301 Z" fill="#3d5fa8"/>',
        sky_waves(detail), sky_texture() if detail else '',
        "".join(star(*st, detail=detail) for st in STARS),
        moon(detail), hills(detail), village(detail), cypress(detail),
        '</svg>'])


# ---------------- tier 3: rule-generated strokes (guide sec. 5) ----------------
SKY_PAL = ["#142258", "#1c2f6e", "#253e86", "#335198", "#4a6ca6",
           "#7192b4", "#a0b6c4", "#c7d4ba", "#e4e7ca"]
WARM_PAL = ["#e9e4b8", "#f0df9a", "#eec93f"]
BANDS = [([(205, 208), (275, 184), (335, 156), (385, 120)], 36),
         ([(95, 218), (175, 202), (265, 194), (335, 174)], 29),
         ([(-5, 196), (25, 182), (48, 168), (62, 150)], 13),
         ([(-5, 100), (45, 82), (105, 70), (165, 64)], 10)]


def seg_dist(px, py, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * vx + (py - a[1]) * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - (a[0] + t * vx), py - (a[1] + t * vy))


def band_light(x, y):
    """0..1 paleness from the wavy horizontal bands."""
    best = 0.0
    for pts, wid in BANDS:
        d = min(seg_dist(x, y, a, b) for a, b in zip(pts, pts[1:]))
        best = max(best, max(0.0, 1 - d / wid))
    return best


def tier3():
    r = RNG()
    vortices = [(172, 108, 2.5, 58), (256, 140, 2.1, 38)] + \
               [(x, y, 0.85, hr * 1.15) for x, y, hr, _ in STARS] + \
               [(MOON[0], MOON[1], 1.15, 38)]

    def field(x, y):
        # horizontal wavy band base flow, tilting up-right in the lower sky
        ang = -0.10 + 0.16 * math.sin(x / 55 + y / 42)
        if y > 140 and x > 170:
            ang -= 0.34 * min(1.0, (y - 140) / 60) * min(1.0, (x - 170) / 90)
        vx, vy = 0.5 * math.cos(ang), 0.5 * math.sin(ang)
        for cx, cy, strength, rad in vortices:
            dx, dy = x - cx, y - cy
            if rad > 30:
                dx *= 0.8          # elliptical swirl, wider than tall
            d2 = dx * dx + dy * dy
            f = strength * math.exp(-d2 / (2 * rad * rad))
            d = math.sqrt(d2) or 1
            vx += -dy / d * f
            vy += dx / d * f
        n = math.hypot(vx, vy) or 1
        return vx / n, vy / n

    groups = {k: {} for k in ("sky", "halo", "land", "cyp")}

    def add(pts, color, width, region):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    lights = [(x, y, hr) for x, y, hr, _ in STARS] + [(MOON[0], MOON[1], MOON[3])]

    # --- sky flow field, jittered-grid seeding for even impasto coverage ---
    step = 5.6   # coarse grain: low density, width >= 3
    gy = 2.0
    while gy < 235:
        gx = 2.0
        while gx < W:
            x, y = gx + (r() - 0.5) * 4, gy + (r() - 0.5) * 4
            gx += step
            if y > ridge(x) + 5:      # broken edge: slight spill past skyline
                continue
            pts = [(x, y)]
            for _ in range(4 + int(r() * 3)):
                vx, vy = field(x, y)
                x, y = x + vx * 3.5, y + vy * 3.5
                pts.append((x, y))
            mx, my = pts[len(pts) // 2]
            # brightness: vertical gradient + spiral-arm phase + pale bands
            t = 0.10 + (my / 230) * 0.30 + (r() - 0.5) * 0.36
            for cx, cy, rad in SWIRLS:
                d = math.hypot(mx - cx, my - cy)
                if d < rad * 1.5:
                    arm = math.sin(math.atan2(my - cy, (mx - cx) * 0.8) - d * 0.085)
                    t += (0.24 * arm + 0.15) * (1 - d / (rad * 1.5)) - (0.1 if d < 14 else 0)
            t += band_light(mx, my) * 0.62
            color = SKY_PAL[int(min(1.0, max(0.0, t)) * (len(SKY_PAL) - 1))]
            add(pts, color, [3.0, 3.4, 3.8][int(r() * 3)], "sky")
        gy += step

    # --- concentric-arc halos, one generator per light point ---
    # No gradient: falloff is stroke density (gap probability and ring
    # spacing grow outward), stroke width and colour temperature.
    # Radius runs to 1.3*hr so the outer falloff is sparse arcs.
    for cx, cy, hr in lights:
        rad = 4.5
        while rad < hr * 1.3:
            frac = rad / hr
            segs = max(6, int(rad * 0.7))
            gap_p = 0.05 + 0.55 * frac * frac      # density falls outward
            for i in range(segs):
                if r() < gap_p:         # broken ring gaps, wider outside
                    continue
                a0 = (i + r() * 0.5) / segs * 2 * math.pi
                span = (0.88 - 0.34 * frac + r() * 0.25) / segs * 2 * math.pi
                pts = []
                for k in range(3):
                    a = a0 + span * k / 2
                    rr = rad + (r() - 0.5) * 1.6
                    pts.append((cx + rr * math.cos(a), cy + rr * 0.92 * math.sin(a)))
                if frac < 0.4:
                    color = ["#ecdf9c", "#e6d894", "#dfd08c"][int(r() * 3)]
                elif frac < 0.7:
                    color = ["#d8d29e", "#c8d29c", "#e0daa4"][int(r() * 3)]
                elif frac < 1.0:
                    color = ["#b5c298", "#8fab9e", "#c8d2a8"][int(r() * 3)]
                else:
                    color = ["#7d9cb2", "#5d84ae", "#93b2c2"][int(r() * 3)]
                width = 3.1 if frac < 0.45 else (2.9 if frac < 0.85 else 2.5)
                add(pts, color, width, "halo")
            rad += (2.7 + 2.0 * frac) * (0.8 if hr > 40 else 1.0)   # rings spread out as they fade

    # --- hills: form-following strokes along the slope ---
    for _ in range(2100):
        x = (150 + r() * 230) if r() < 0.65 else r() * W
        top = ridge(x)
        y = top + 3 + r() * 52
        if y > 258 or (x < 200 and y > top + 30):
            continue
        ang = -0.5 if x > 230 else -0.12
        pts = [(x + i * 3.8 * math.cos(ang), y + i * 3.8 * math.sin(ang) + math.sin(i * 1.4 + x) * 0.8)
               for i in range(5)]
        if x > 295 and y < ridge(x) + 20:  # dark ridge strip at right
            color = ["#141f3d", "#1b2a4c", "#24365e", "#2c4484"][int(r() * 4)]
        else:
            color = ["#263e80", "#2f4e90", "#3d5fa2", "#4f74ae", "#6488b8"][int(r() * 5)] if x > 230 else ["#1b2c5c", "#243a76", "#2e4a8c", "#3d5fa8"][int(r() * 4)]
        add(pts, color, 3.0, "land")

    # --- village ground texture: dense short horizontal strokes ---
    for _ in range(1900):
        x, y = 148 + r() * 232, 240 + r() * 60
        pts = [(x, y), (x + 5 + r() * 6, y + (r() - 0.5) * 2.4)]
        # darker with depth: lower village = denser dark strokes
        dark = ["#14223c", "#1a2a48", "#22365c", "#2c4470"] if y > 272 else \
               ["#1a2a48", "#243a5e", "#33507e", "#3d6284", "#365e64", "#443a2c"]
        add(pts, dark[int(r() * len(dark))], 3.0, "land")

    for _ in range(300):  # left foreground fields below the cypress
        x, y = r() * 150, 238 + r() * 62
        pts = [(x, y), (x + 6 + r() * 7, y + (r() - 0.5) * 2)]
        add(pts, ["#101c33", "#16264e", "#1b2c55", "#14261a", "#1c3524"][int(r() * 5)], 3.0, "land")

    # --- cypress flame field: vertical form-following strokes inside the
    #     silhouette (point-in-polygon seeding), brown streaks included ---
    def in_cyp(x, y):
        inside = False
        for (x0, y0), (x1, y1) in zip(CYP_POLY, CYP_POLY[1:] + CYP_POLY[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                inside = not inside
        return inside

    placed = 0
    while placed < 1000:
        x, y = 42 + r() * 128, 16 + r() * 285
        if not in_cyp(x, y):
            continue
        placed += 1
        sway = math.sin(y / 34 + x / 14) * 1.1
        pts = [(x + math.sin(i * 0.9 + y / 22) * 1.4 + sway * i * 0.35, y - i * 4.6)
               for i in range(6)]
        u = r()
        if u < 0.07:
            color = ["#241a0f", "#2e2114"][int(r() * 2)]
        elif u < 0.95:
            color = ["#030905", "#050e07", "#08130a", "#0b1a0f"][int(r() * 4)]
        else:
            color = ["#102216", "#142a1a"][int(r() * 2)]
        add(pts, color, 3.0 if r() < 0.6 else 3.5, "cyp")

    # broken edge: short strokes crossing the cypress outline
    for i in range(0, len(CYP_POLY), 3):
        x, y = CYP_POLY[i]
        if y > 296:
            continue
        ang = r() * 2 * math.pi
        pts = [(x - math.cos(ang) * 3, y - math.sin(ang) * 3),
               (x + math.cos(ang) * 3.5, y + math.sin(ang) * 3.5)]
        add(pts, "#0a150d" if r() < 0.6 else "#1c3222", 3.0, "cyp")

    def render(group):
        return "".join(f'<path d="{" ".join(subs)}" fill="none" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>'
                       for (c, w), subs in group.items())

    sky_clip = ('<clipPath id="skyreg"><path d="M0 0 L380 0 L380 156 C330 166 285 184 245 196 '
                'C205 204 140 206 105 220 C70 220 40 224 0 234 Z"/></clipPath>')
    cyp_clip = f'<clipPath id="cypreg"><path d="{CYPRESS_D}"/></clipPath>'
    defs = DEFS.replace('</defs>', sky_clip + cyp_clip + '</defs>')

    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        defs, f'<rect width="{W}" height="{H}" fill="#253e86"/>',
        f'<g clip-path="url(#skyreg)">{render(groups["sky"])}</g>',
        render(groups["halo"]),
        hills(), village(detail=True, part="houses"),
        render(groups["land"]),
        tree_units(detail=True, count=200, seed=999),   # pattern-fill crowns over texture
        village(detail=True, part="church"),
        "".join(house(*h, detail=True) for h in HOUSES),
        roof_strokes(r), shadow_strokes(r), foreground_roofs(r),
        cypress(detail=False),
        f'<g clip-path="url(#cypreg)">{render(groups["cyp"])}{flame_contours()}</g>',
        "".join(f'<circle cx="{x}" cy="{y}" r="{cr*0.95:.1f}" fill="{C["core"]}"/>' 
                f'<circle cx="{x}" cy="{y}" r="{cr*0.3:.1f}" fill="#e8b83a"/>' 
                for x, y, hr, cr in STARS),
        moon(detail=False, discs=False),
        '</svg>'])


def shadow_strokes(r):
    """Village shadow sides as opaque hatch density (no translucent wash):
    short diagonal strokes on each house's dark roof slope and wall, plus
    the church tower's shadow face."""
    s = []
    for x, y, w, h, _c, _w in HOUSES:
        ridge_x, ridge_y = x + w * 0.42, y - 7
        for i in range(9):
            t = r()
            hx = x + 1 + t * (ridge_x - x - 2)
            hy = y - 1 - t * (y - ridge_y - 2) + (r() - 0.5) * 2
            s.append(f'<path d="M{hx:.0f} {hy:.0f} L{hx+4+r()*3:.0f} {hy+1.2:.0f}" '
                     f'stroke="{"#060d1c" if r() < 0.6 else "#16233f"}" stroke-width="1.3" '
                     f'stroke-linecap="round"/>')
        for i in range(7):  # wall shadow, left portion, denser downward
            hx = x + 1 + r() * w * 0.4
            hy = y + 1 + (r() ** 0.6) * (h - 2)
            s.append(f'<path d="M{hx:.0f} {hy:.0f} L{hx+3.5+r()*2.5:.0f} {hy+0.8:.0f}" '
                     f'stroke="#101c33" stroke-width="1.2" stroke-linecap="round"/>')
    for i in range(12):  # church tower shadow face only (spire stays clean)
        hx = 210 + r() * 3.4
        hy = 236 + r() * 30
        s.append(f'<path d="M{hx:.0f} {hy:.0f} L{hx+2.4:.0f} {hy+3.2:.0f}" '
                 f'stroke="#46586e" stroke-width="1.1" stroke-linecap="round"/>')
    return "".join(s)


def roof_strokes(r):
    s = []
    for x, y, w, h, _c, _w in HOUSES:
        for i in range(7):
            hx = x + 2 + r() * (w - 6)
            hy = y - 1 - r() * 5
            s.append(f'<path d="M{hx:.0f} {hy:.0f} L{hx+5+r()*5:.0f} {hy+1.5:.0f}" '
                     f'stroke="{["#8a9cb2", "#6b7f96", "#7a5a4a", "#0e1a33"][int(r() * 4)]}" stroke-width="1.5" '
                     f'stroke-linecap="round"/>')
    return "".join(s)


def foreground_roofs(r):
    """Large striped foreground roofs at bottom centre, as in the original."""
    s = []
    for x, y, w in [(202, 283, 46), (252, 287, 42), (298, 281, 40)]:
        s.append(f'<polygon points="{x},{y+18} {x+8},{y} {x+w},{y+2} {x+w-4},{y+18}" fill="#3c4c60"/>')
        for i in range(9):
            hx = x + 4 + i * (w - 8) / 8
            col = ["#7d8fa5", "#5d7186", "#6a5044", "#2a3648"][i % 4]
            s.append(f'<path d="M{hx:.0f} {y+17} L{hx+5:.0f} {y+1}" stroke="{col}" '
                     f'stroke-width="1.8" stroke-linecap="round"/>')
    return "".join(s)


def flame_contours():
    s = []
    for x0, top, col in [(58, 120, "#12241a"), (70, 40, "#162c1e"), (82, 90, "#241a0f"),
                         (94, 150, "#0e1f13"), (112, 185, "#12261a"), (130, 225, "#12241a"),
                         (66, 70, "#0e1f13"), (102, 170, "#0e1f13")]:
        s.append(f'<path d="M{x0} 300 C{x0-14} 262 {x0+12} 228 {x0-9} 196 '
                 f'C{x0+8} 168 {x0-4} 120 {x0+2} {top}" fill="none" stroke="{col}" '
                 f'stroke-width="2.8" stroke-linecap="round" stroke-dasharray="20 7"/>')
    return "".join(s)


def subpaths(svg):
    shapes = len(re.findall(r'<(circle|rect|ellipse|polygon)[ >]', svg))
    return shapes + sum(d.count('M') for d in re.findall(r' d="([^"]+)"', svg))


if __name__ == "__main__":
    import pathlib
    here = pathlib.Path(__file__).parent
    for name, svg in [("tier1", tier(False)), ("tier2", tier(True)),
                      ("tier3", tier3())]:
        assert "Gradient" not in svg and "opacity" not in svg and "<script" not in svg and "<text" not in svg, name
        out = here / f"{name}.svg"
        out.write_text(svg)
        print(out.name, "subpaths", subpaths(svg), "bytes", len(svg))
