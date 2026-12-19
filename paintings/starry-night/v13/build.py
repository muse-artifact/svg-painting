#!/usr/bin/env python3
"""Starry Night redrawn per painting-to-svg-method v13 (feature-table driven,
see features.md). Canvas 380x301 (original 1100x871). Composition parameters
carried from previous versions, corrected by grid overlay (tenth star added
at (222,33)). Techniques from the 1.4 lookup: flow field (thick paint +
vortex), horizontal wavy band field (lower sky), concentric-arc halo
generator per light point (multi-point light), pattern fill for tree crowns,
form-following strokes for cypress / hills / roofs, broken edges.
Fixed seed; output is static SVG."""
import math, re

W, H = 380, 301
# x, y, halo_r, core_r  (measured; see features.md)
STARS = [
    (36, 18, 22, 6), (88, 50, 16, 7), (122, 18, 14, 4), (152, 22, 11, 4),
    (222, 33, 24, 5), (260, 73, 18, 4), (122, 100, 12, 3.5),
    (132, 156, 27, 5), (48, 143, 15, 5), (16, 137, 10, 3),
]
MOON = (345, 52, 20, 44)          # cx, cy, crescent_r, halo_r
SWIRLS = [(172, 108, 62), (256, 140, 38)]   # cx, cy, radius

C = dict(
    sky_top="#1a2c72", sky_mid="#274b9f", sky_low="#4a6cae",
    pale="#b9cde8", wave="#e6ead2", wave2="#cfdcba",
    yellow="#eec93f", core="#f6d94e", orange="#e8a51c",
    hill_far="#2c4484", hill_near="#3a5a9c", mountain="#141f3d",
    village="#16233f", roof_dark="#0e1a33", roof_light="#5d7186",
    wall="#2e3e52", wall_dark="#1d2a3e", window="#d8b83e",
    cypress="#0e1a11", cypress2="#1c3524", cypress_hi="#2e5233",
    tree="#2c4a70", tree2="#35606a",
)

DEFS = (
    '<defs>'
    '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="{C["sky_top"]}"/>'
    f'<stop offset="0.55" stop-color="{C["sky_mid"]}"/>'
    f'<stop offset="1" stop-color="{C["sky_low"]}"/></linearGradient>'
    '<radialGradient id="halo">'
    '<stop offset="0" stop-color="#fdf6cf" stop-opacity="0.5"/>'
    '<stop offset="0.55" stop-color="#f7e9a8" stop-opacity="0.22"/>'
    '<stop offset="1" stop-color="#f2d876" stop-opacity="0"/></radialGradient>'
    '</defs>'
)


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
    s = [f'<circle cx="{x}" cy="{y}" r="{hr}" fill="url(#halo)"/>']
    if detail:  # broken concentric rings, pale, not solid discs
        for k, (rr, col, op) in enumerate([(0.9, "#cfdcc4", 0.28),
                                           (0.7, "#e9e4b8", 0.32),
                                           (0.5, "#f3ecc0", 0.38),
                                           (0.34, "#f7e9a8", 0.4)]):
            s.append(f'<circle cx="{x}" cy="{y}" r="{hr*rr:.1f}" fill="none" '
                     f'stroke="{col}" stroke-width="1.8" '
                     f'stroke-dasharray="{7+k*2} {3.5+k*0.5}" opacity="{op}"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{cr:.1f}" fill="{C["core"]}"/>')
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{cr*0.45:.1f}" fill="{C["orange"]}"/>')
    return "".join(s)


def moon(detail=False):
    x, y, r, hr = MOON
    s = [f'<circle cx="{x}" cy="{y}" r="{hr}" fill="url(#halo)"/>']
    if detail:
        for k, rr in enumerate([0.94, 0.8, 0.66, 0.54]):
            s.append(f'<circle cx="{x}" cy="{y}" r="{hr*rr:.0f}" fill="none" '
                     f'stroke="#e9e4b8" stroke-width="2" '
                     f'stroke-dasharray="{9+k*3} {4+k}" opacity="0.32"/>')
    # crescent: outer arc + inner arc, opening upper-left, thick golden body
    s.append(f'<path d="M{x-r*0.72:.0f} {y-r*0.9:.0f} A{r} {r} 0 1 1 {x-r*0.72:.0f} {y+r*0.9:.0f} '
             f'A{r*0.55:.0f} {r*0.92:.0f} 0 1 0 {x-r*0.72:.0f} {y-r*0.9:.0f} Z" fill="{C["yellow"]}"/>')
    if detail:
        s.append(f'<path d="M{x+r*0.35:.0f} {y-r*0.75:.0f} A{r*0.92:.0f} {r*0.92:.0f} 0 0 1 {x+r*0.3:.0f} {y+r*0.8:.0f}" '
                 f'fill="none" stroke="{C["orange"]}" stroke-width="2" stroke-dasharray="6 4" opacity="0.7"/>')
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
         f'<path d="M200 301 L205 234 C250 216 310 200 380 188 L380 301 Z" fill="{C["hill_near"]}"/>',
         f'<path d="M306 198 C322 172 348 156 380 150 L380 192 C352 198 326 200 306 198 Z" fill="{C["mountain"]}"/>']
    if detail:
        s.append(f'<path d="M205 234 C250 216 310 200 380 188" fill="none" stroke="#7d9cc8" stroke-width="2" opacity="0.65"/>')
        s.append(f'<path d="M0 228 C40 220 75 216 105 214 C140 206 175 200 205 198" fill="none" stroke="#5d84c4" stroke-width="2" opacity="0.55"/>')
        r = RNG(777)
        for i in range(26):  # slope strokes following the hillside
            x = 215 + r() * 155
            y = 196 - (x - 215) * 0.05 + r() * 22
            s.append(f'<path d="M{x:.0f} {y:.0f} L{x+13:.0f} {y-4:.0f}" stroke="{"#5d84c4" if i % 2 else "#2c4484"}" '
                     f'stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>')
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
]


def house(x, y, w, h, roof_light, wins, detail=False):
    ridge_x, ridge_y = x + w * 0.42, y - 7
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C["wall"]}"/>']
    if detail:
        s.append(f'<rect x="{x}" y="{y}" width="{w*0.45:.0f}" height="{h}" fill="{C["wall_dark"]}"/>')
    s += [f'<polygon points="{x-2},{y} {ridge_x:.0f},{ridge_y} {x+w*0.45:.0f},{y}" fill="{C["roof_dark"]}"/>',
          f'<polygon points="{ridge_x:.0f},{ridge_y} {x+w+2},{y} {x+w*0.45:.0f},{y}" fill="{roof_light}"/>']
    if detail:
        for i in range(3):  # tile strokes along the lit slope
            t = 0.25 + i * 0.25
            s.append(f'<path d="M{ridge_x+(x+w-ridge_x)*t:.0f} {ridge_y+(y-ridge_y)*t:.0f} '
                     f'L{x+w*0.45+(w*0.55)*t:.0f} {y-1}" stroke="{C["roof_dark"]}" stroke-width="1" opacity="0.55"/>')
        for dx, dy in wins:
            s.append(f'<rect x="{x+dx}" y="{y+dy}" width="3" height="4.5" fill="{C["window"]}"/>')
    else:
        for dx, dy in wins:
            s.append(f'<rect x="{x+dx}" y="{y+dy}" width="3.5" height="4.5" fill="{C["window"]}"/>')
    return "".join(s)


def church(detail=False):
    s = [f'<rect x="194" y="242" width="40" height="26" fill="#5d6d80"/>',
         f'<rect x="194" y="242" width="15" height="26" fill="#5d6d80"/>',
         f'<polygon points="190,244 214,224 214,244" fill="{C["roof_dark"]}"/>',
         f'<polygon points="214,224 238,244 214,244" fill="#3c4c60"/>',
         f'<rect x="209" y="232" width="11" height="36" fill="#7d8a99"/>',
         f'<rect x="209" y="232" width="4" height="36" fill="#5d6d80"/>',
         f'<polygon points="210,234 214.5,192 219,234" fill="#7d8fa5"/>',
         f'<polygon points="210,234 214.5,192 214.5,234" fill="#46586e"/>']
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
    n = count if count is not None else (110 if detail else 8)
    for _ in range(n):
        u = r()
        x = 148 + (u ** 0.8) * 232          # bias right
        y = 226 + r() * 42 - (x - 148) / 232 * 6
        rad = 3.5 + r() * 4.5 + (x - 148) / 232 * 3.5
        if 188 < x < 242 and y > 236:       # keep the church clear
            continue
        col = ["#223e63", "#1d3355", "#182c4a", "#24454f"][int(r() * 4)]
        s.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rad:.0f}" ry="{rad*0.68:.0f}" fill="{col}"/>')
        if detail and r() < 0.75:
            s.append(f'<path d="M{x-rad*0.8:.0f} {y:.0f} a{rad*0.85:.0f} {rad*0.6:.0f} 0 0 1 {rad*1.6:.0f} {-rad*0.15:.0f}" '
                     f'fill="none" stroke="#466a80" stroke-width="1.3" stroke-linecap="round" opacity="0.55"/>')
            s.append(f'<path d="M{x-rad*0.55:.0f} {y+rad*0.35:.0f} a{rad*0.6:.0f} {rad*0.42:.0f} 0 0 1 {rad*1.1:.0f} {-rad*0.1:.0f}" '
                     f'fill="none" stroke="#35604f" stroke-width="1.3" stroke-linecap="round" opacity="0.55"/>')
    # foreground bushes, bottom-left and bottom-right corners
    for cx0, cy0 in [(24, 292), (362, 290)]:
        for i in range(5 if detail else 3):
            x, y = cx0 + (r() - 0.5) * 44, cy0 + (r() - 0.5) * 12
            rad = 9 + r() * 8
            s.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rad:.0f}" ry="{rad*0.62:.0f}" fill="{"#24381f" if cx0 < 100 else C["tree"]}"/>')
            if detail:
                s.append(f'<path d="M{x-rad*0.8:.0f} {y:.0f} a{rad*0.85:.0f} {rad*0.55:.0f} 0 0 1 {rad*1.6:.0f} {-rad*0.15:.0f}" '
                         f'fill="none" stroke="{"#5a7a3a" if cx0 < 100 else "#7da3b8"}" stroke-width="1.7" stroke-linecap="round" opacity="0.85"/>')
    return "".join(s)


def village(detail=False, part="all"):
    s = []
    if part != "church":
        s.append(f'<rect x="146" y="238" width="234" height="63" fill="{C["village"]}"/>')
        s.append(tree_units(detail))
        s += [house(*h, detail=detail) for h in (HOUSES if detail else HOUSES[:10])]
    if part != "houses":
        s.append(church(detail))
    return "".join(s)


# Flame silhouette control points (clockwise from the tip); Catmull-Rom smoothed.
CYP_PTS = [(70, 18), (73, 46), (75, 80), (83, 110), (91, 132), (97, 144),
           (106, 156), (117, 170), (122, 196), (138, 224), (156, 256), (165, 301),
           (40, 301), (38, 274), (44, 242), (48, 210), (58, 178),
           (54, 140), (56, 104), (64, 126), (66, 90), (63, 54), (66, 30)]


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
                 f'fill="{C["cypress2"]}" opacity="0.75"/>')
        s.append(f'<path d="M116 186 Q132 232 146 301 L118 301 Q112 240 116 186 Z" '
                 f'fill="{C["cypress2"]}" opacity="0.6"/>')
        r = RNG(31337)
        inner = []
        for i in range(30):  # vertical wavy flame strokes, clipped
            x = 52 + r() * 100
            top = 40 + abs(x - 72) * 1.9 + r() * 30
            if top > 250:
                continue
            col = "#3d2c1a" if i % 4 == 0 else "#24452c"
            inner.append(f'<path d="M{x:.0f} 298 C{x-13:.0f} 258 {x+11:.0f} 222 {x-10:.0f} 190 '
                     f'C{x+8:.0f} 160 {x-5:.0f} 118 {x+1:.0f} {top:.0f}" fill="none" '
                     f'stroke="{col}" stroke-width="2" stroke-linecap="round" '
                     f'stroke-dasharray="13 6" opacity="0.55"/>')
        s.append(f'<g clip-path="url(#cypreg)">{"".join(inner)}</g>')
    return "".join(s)


def sky_waves(detail=False):
    s = []
    # pale wavy bands: right sweep, lower band, left wave, upper-left flow
    bands = [("M205 208 C275 184 335 156 385 120", 17),
             ("M95 218 C175 202 265 194 335 174", 13),
             ("M-5 196 C25 182 48 168 62 150", 12),
             ("M-5 100 C45 82 105 70 165 64", 10)]
    for d, wdt in bands:
        s.append(f'<path d="{d}" fill="none" stroke="{C["wave"]}" stroke-width="{wdt}" '
                 f'stroke-linecap="round" opacity="0.17"/>')
        if detail:
            s.append(f'<path d="{d}" fill="none" stroke="{C["wave2"]}" stroke-width="2.6" '
                     f'stroke-dasharray="13 6" stroke-linecap="round" transform="translate(0 6)" opacity="0.45"/>')
            s.append(f'<path d="{d}" fill="none" stroke="{C["pale"]}" stroke-width="2.2" '
                     f'stroke-dasharray="11 7" stroke-linecap="round" transform="translate(0 -6)" opacity="0.45"/>')
    for cx, cy, rad in SWIRLS:  # offset-phase spirals, near-circular
        for k in range(3 if not detail else 7):
            s.append(f'<path d="{spiral(cx+k*2.5-7, cy+k*1.8-5, rad*(0.4+0.11*k), 1.6, k*1.05)}" fill="none" '
                     f'stroke="{C["pale"] if k % 2 else "#5d84c4"}" stroke-width="{8.5-k*0.8:.1f}" '
                     f'stroke-linecap="round" opacity="{0.16+0.045*k:.2f}"/>')
    return "".join(s)


def sky_texture():
    r = RNG(2024)
    s = []
    for i in range(46):
        x, y = r() * 360, 8 + r() * 200
        if y > ridge(x) - 4:
            continue
        ln = 16 + r() * 22
        col = ["#1d3a8f", "#3a63b4", "#5d84c4", "#16296e"][int(r() * 4)]
        s.append(f'<path d="M{x:.0f} {y:.0f} q{ln/2:.0f} {-3-r()*4:.0f} {ln:.0f} {-1-r()*3:.0f}" fill="none" '
                 f'stroke="{col}" stroke-width="2.2" stroke-linecap="round" '
                 f'stroke-dasharray="9 5" opacity="0.45"/>')
    return "".join(s)


def tier(detail=False):
    defs = DEFS.replace('</defs>', f'<clipPath id="cypreg"><path d="{CYPRESS_D}"/></clipPath></defs>')
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        defs, f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        sky_waves(detail), sky_texture() if detail else '',
        "".join(star(*st, detail=detail) for st in STARS),
        moon(detail), hills(detail), village(detail), cypress(detail),
        '</svg>'])


# ---------------- tier 3: rule-generated strokes (guide sec. 5) ----------------
SKY_PAL = ["#101f52", "#16296e", "#1d3a8f", "#274b9f", "#3a63b4",
           "#5d84c4", "#8fb0da", "#b9cde8", "#dfe6d8"]
WARM_PAL = ["#f3ecc0", "#f7dc82", "#eec93f"]
BANDS = [([(205, 208), (275, 184), (335, 156), (385, 120)], 30),
         ([(95, 218), (175, 202), (265, 194), (335, 174)], 21),
         ([(-5, 196), (25, 182), (48, 168), (62, 150)], 16),
         ([(-5, 100), (45, 82), (105, 70), (165, 64)], 13)]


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
    vortices = [(172, 108, 3.0, 50), (256, 140, 2.6, 34)] + \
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
    step = 5.0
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
                x, y = x + vx * 2.7, y + vy * 2.7
                pts.append((x, y))
            mx, my = pts[len(pts) // 2]
            # brightness: vertical gradient + spiral-arm phase + pale bands
            t = 0.08 + (my / 230) * 0.36 + (r() - 0.5) * 0.38
            for cx, cy, rad in SWIRLS:
                d = math.hypot(mx - cx, my - cy)
                if d < rad * 1.5:
                    arm = math.sin(math.atan2(my - cy, mx - cx) - d * 0.085)
                    t += (0.24 * arm + 0.16) * (1 - d / (rad * 1.5)) + (0.18 if d < 20 else 0)
            t += band_light(mx, my) * 0.78
            near = min(math.hypot(mx - cx, my - cy) - hr for cx, cy, hr in lights)
            if near < 2 and r() < 0.16:
                color = WARM_PAL[int(r() * 3)]
            else:
                color = SKY_PAL[int(min(1.0, max(0.0, t)) * (len(SKY_PAL) - 1))]
            add(pts, color, [1.7, 2.2, 2.7][int(r() * 3)], "sky")
        gy += step

    # --- concentric-arc halos, one generator per light point ---
    for cx, cy, hr in lights:
        rad = 5.0
        while rad < hr:
            segs = max(7, int(rad * 0.85))
            for i in range(segs):
                if r() < 0.14:         # broken ring gaps
                    continue
                a0 = (i + r() * 0.5) / segs * 2 * math.pi
                span = (0.45 + r() * 0.4) / segs * 2 * math.pi
                pts = []
                for k in range(3):
                    a = a0 + span * k / 2
                    rr = rad + (r() - 0.5) * 1.6
                    pts.append((cx + rr * math.cos(a), cy + rr * 0.92 * math.sin(a)))
                frac = rad / hr
                if frac < 0.45:
                    color = ["#f7e9a8", "#efe3ae", "#e9e4b8"][int(r() * 3)]
                elif frac < 0.75:
                    color = ["#dfe0c0", "#cfdcc4", "#e9e4b8"][int(r() * 3)]
                else:
                    color = ["#93b2da", "#b9c8ae", "#7d9cc8"][int(r() * 3)]
                add(pts, color, 1.5 if r() < 0.6 else 1.9, "halo")
            rad += 2.7

    # --- hills: form-following strokes along the slope ---
    for _ in range(1400):
        x = r() * W
        top = ridge(x)
        y = top + 3 + r() * 34
        if y > 256 or (x < 200 and y > top + 26):
            continue
        ang = -0.30 if x > 200 else -0.08
        pts = [(x + i * 3.8 * math.cos(ang), y + i * 3.8 * math.sin(ang) + math.sin(i * 1.4 + x) * 0.8)
               for i in range(5)]
        if x > 300 and y < 200:        # dark mountain mass at right
            color = ["#141f3d", "#1b2a4c", "#24365e", "#2c4484"][int(r() * 4)]
        else:
            color = ["#21366e", "#2c4484", "#2c4484", "#46619f", "#5d84c4", "#7d9cc8"][int(r() * 6)] if x > 230 else ["#16264e", "#21366e", "#2c4484", "#46619f"][int(r() * 4)]
        add(pts, color, 2.0, "land")

    # --- village ground texture: dense short horizontal strokes ---
    for _ in range(2100):
        x, y = 148 + r() * 232, 240 + r() * 60
        pts = [(x, y), (x + 5 + r() * 6, y + (r() - 0.5) * 2.4)]
        add(pts, ["#101c33", "#16233f", "#21366e", "#2c4a70", "#35606a", "#3a3226"][int(r() * 6)],
            2.0, "land")

    for _ in range(420):  # left foreground fields below the cypress
        x, y = r() * 150, 238 + r() * 62
        pts = [(x, y), (x + 6 + r() * 7, y + (r() - 0.5) * 2)]
        add(pts, ["#101c33", "#16264e", "#1b2c55", "#14261a", "#1c3524"][int(r() * 5)], 2.0, "land")

    # --- cypress flame field: vertical form-following strokes inside the
    #     silhouette (point-in-polygon seeding), brown streaks included ---
    def in_cyp(x, y):
        inside = False
        for (x0, y0), (x1, y1) in zip(CYP_POLY, CYP_POLY[1:] + CYP_POLY[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                inside = not inside
        return inside

    placed = 0
    while placed < 1250:
        x, y = 42 + r() * 128, 16 + r() * 285
        if not in_cyp(x, y):
            continue
        placed += 1
        sway = math.sin(y / 34 + x / 14) * 1.1
        pts = [(x + math.sin(i * 0.9 + y / 22) * 1.4 + sway * i * 0.35, y - i * 4.6)
               for i in range(6)]
        u = r()
        if u < 0.07:
            color = ["#33261a", "#3d2c1a"][int(r() * 2)]
        elif u < 0.88:
            color = ["#060d08", "#080f0a", "#0a140d", "#0e1a11"][int(r() * 4)]
        else:
            color = ["#16281c", "#1c3524", "#24452c"][int(r() * 3)]
        add(pts, color, 1.9 if r() < 0.65 else 2.4, "cyp")

    # broken edge: short strokes crossing the cypress outline
    for i in range(0, len(CYP_POLY), 3):
        x, y = CYP_POLY[i]
        if y > 296:
            continue
        ang = r() * 2 * math.pi
        pts = [(x - math.cos(ang) * 3, y - math.sin(ang) * 3),
               (x + math.cos(ang) * 3.5, y + math.sin(ang) * 3.5)]
        add(pts, "#0e1a11" if r() < 0.6 else "#1c3524", 2.0, "cyp")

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
        defs, f'<rect width="{W}" height="{H}" fill="{C["sky_mid"]}"/>',
        f'<g clip-path="url(#skyreg)">{render(groups["sky"])}</g>',
        render(groups["halo"]),
        hills(), village(detail=True, part="houses"),
        render(groups["land"]),
        tree_units(detail=True, count=190, seed=999),   # pattern-fill crowns over texture
        village(detail=True, part="church"),
        "".join(house(*h, detail=True) for h in HOUSES),
        roof_strokes(r),
        cypress(detail=False),
        f'<g clip-path="url(#cypreg)">{render(groups["cyp"])}{flame_contours()}</g>',
        "".join(star(x, y, hr * 0.4, cr * 0.72, detail=False) for x, y, hr, cr in STARS),
        moon(detail=False),
        '</svg>'])


def roof_strokes(r):
    s = []
    for x, y, w, h, _c, _w in HOUSES:
        for i in range(7):
            hx = x + 2 + r() * (w - 6)
            hy = y - 1 - r() * 5
            s.append(f'<path d="M{hx:.0f} {hy:.0f} L{hx+5+r()*5:.0f} {hy+1.5:.0f}" '
                     f'stroke="{"#7d8fa5" if r() < 0.4 else "#0e1a33"}" stroke-width="1.4" '
                     f'stroke-linecap="round" opacity="0.7"/>')
    return "".join(s)


def flame_contours():
    s = []
    for x0, top, col in [(58, 120, "#24452c"), (70, 40, "#2e5233"), (82, 90, "#3d2c1a"),
                         (94, 150, "#24452c"), (112, 185, "#2e5233"), (130, 225, "#3d2c1a"),
                         (66, 70, "#3d2c1a"), (102, 170, "#24452c")]:
        s.append(f'<path d="M{x0} 300 C{x0-14} 262 {x0+12} 228 {x0-9} 196 '
                 f'C{x0+8} 168 {x0-4} 120 {x0+2} {top}" fill="none" stroke="{col}" '
                 f'stroke-width="2.4" stroke-linecap="round" stroke-dasharray="26 7" opacity="0.8"/>')
    return "".join(s)


def subpaths(svg):
    shapes = len(re.findall(r'<(circle|rect|ellipse|polygon)[ >]', svg))
    return shapes + sum(d.count('M') for d in re.findall(r' d="([^"]+)"', svg))


if __name__ == "__main__":
    for name, svg in [("tier1.svg", tier(False)), ("tier2.svg", tier(True)),
                      ("tier3.svg", tier3())]:
        open(name, "w").write(svg)
        print(name, "subpaths", subpaths(svg), "bytes", len(svg))
