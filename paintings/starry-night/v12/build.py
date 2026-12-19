#!/usr/bin/env python3
"""Starry Night redrawn per painting-to-svg-method v12. Canvas 380x301
(original 1100x871). Composition parameters carried from the previous
version; v12 changes: village layering (two-tone roofs, church detail,
sparse window light), wider irregular flame cypress, warm pale-yellow
radial-gradient halos (no grey wash). Fixed seed; static SVG output."""
import math, re

W, H = 380, 301
STARS = [  # x, y, halo_r, core_r  (measured, carried over)
    (34, 17, 20, 6), (89, 51, 17, 7), (124, 20, 15, 5), (158, 20, 11, 4),
    (124, 101, 12, 4), (131, 155, 26, 6), (260, 75, 17, 5),
    (48, 143, 15, 5), (15, 137, 10, 3),
]
MOON = (344, 50, 21)
SWIRLS = [(179, 105, 72), (255, 141, 46)]

C = dict(
    sky_top="#16296e", sky_mid="#274b9f", sky_low="#5274b4",
    pale="#c3d4ea", pale2="#93b2da", wave="#e3e9dc",
    yellow="#f2c230", core="#f7d154",
    hill_far="#2e4486", hill_near="#21366e", mountain="#16264e",
    village="#1b2a4c", roof_dark="#0e1a33", roof_light="#5d7186",
    wall="#54687f", wall_dark="#33465e", window="#ffd84d",
    cypress="#0f2016", cypress2="#1d3a26", cypress_hi="#2e5233",
)

DEFS = (
    '<defs>'
    '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="{C["sky_top"]}"/>'
    f'<stop offset="0.55" stop-color="{C["sky_mid"]}"/>'
    f'<stop offset="1" stop-color="{C["sky_low"]}"/></linearGradient>'
    # warm halo: pale yellow-white centre fading out, high colour temp
    '<radialGradient id="halo">'
    '<stop offset="0" stop-color="#fffbe0" stop-opacity="0.95"/>'
    '<stop offset="0.35" stop-color="#fbeea8" stop-opacity="0.72"/>'
    '<stop offset="0.65" stop-color="#f5d876" stop-opacity="0.34"/>'
    '<stop offset="1" stop-color="#f2c230" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="haloMoon">'
    '<stop offset="0" stop-color="#fffde8" stop-opacity="0.98"/>'
    '<stop offset="0.4" stop-color="#fdf0b0" stop-opacity="0.85"/>'
    '<stop offset="0.72" stop-color="#f7dc82" stop-opacity="0.45"/>'
    '<stop offset="1" stop-color="#f2c230" stop-opacity="0"/></radialGradient>'
    '</defs>'
)


def spiral(cx, cy, r_max, turns, phase=0.0, squash=0.82):
    pts = []
    for i in range(91):
        t = i / 90
        a = phase + t * turns * 2 * math.pi
        r = 4 + t * (r_max - 4)
        pts.append((cx + r * math.cos(a), cy + r * squash * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def star(x, y, hr, cr, detail=False):
    s = [f'<circle cx="{x}" cy="{y}" r="{hr}" fill="url(#halo)"/>']
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{hr*0.55:.1f}" fill="url(#halo)"/>')
    if detail:  # warm concentric broken ring, not grey
        s.append(f'<circle cx="{x}" cy="{y}" r="{hr*0.82:.1f}" fill="none" '
                 f'stroke="#fbeea8" stroke-width="1.3" stroke-dasharray="5 4" opacity="0.55"/>')
        s.append(f'<circle cx="{x}" cy="{y}" r="{hr*0.42:.1f}" fill="none" '
                 f'stroke="#fff6c8" stroke-width="1.1" stroke-dasharray="4 3.5" opacity="0.55"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{cr*1.3:.1f}" fill="{C["core"]}"/>')
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{cr*0.55:.1f}" fill="#fff3b0"/>')
    return "".join(s)


def moon(detail=False):
    x, y, r = MOON
    s = [f'<circle cx="{x}" cy="{y}" r="{r*2.0:.0f}" fill="url(#haloMoon)"/>']
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r*1.5:.0f}" fill="url(#haloMoon)"/>')
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r*1.72:.0f}" fill="none" '
                 f'stroke="#fdf0b0" stroke-width="1.6" stroke-dasharray="7 5" opacity="0.55"/>')
        s.append(f'<circle cx="{x}" cy="{y}" r="{r*1.28:.0f}" fill="none" '
                 f'stroke="#fff6c8" stroke-width="1.3" stroke-dasharray="5 4.5" opacity="0.55"/>')
    s.append(f'<path d="M{x-r*0.78:.0f} {y-r*0.85:.0f} A{r} {r} 0 1 1 {x-r*0.78:.0f} {y+r*0.85:.0f} '
             f'A{r*0.52:.0f} {r*0.88:.0f} 0 1 0 {x-r*0.78:.0f} {y-r*0.85:.0f} Z" fill="{C["yellow"]}"/>')
    return "".join(s)


def hills(detail=False):
    s = [f'<path d="M0 226 C40 210 70 214 105 222 C140 200 175 196 205 206 '
         f'C245 190 285 178 330 160 L380 150 L380 301 L0 301 Z" fill="{C["hill_far"]}"/>',
         f'<path d="M205 301 L205 232 C250 214 300 200 380 188 L380 301 Z" fill="{C["hill_near"]}"/>',
         f'<path d="M318 196 C340 168 362 154 380 152 L380 200 C356 202 334 200 318 196 Z" fill="{C["mountain"]}"/>']
    if detail:  # ridge highlight + slope strokes
        s.append(f'<path d="M205 232 C250 214 300 200 380 188" fill="none" stroke="#5d84c4" stroke-width="2" opacity="0.7"/>')
        s.append(f'<path d="M105 222 C140 200 175 196 205 206" fill="none" stroke="#5d84c4" stroke-width="2" opacity="0.6"/>')
        for i in range(6):
            x = 250 + i * 20
            s.append(f'<path d="M{x} {226-i*5} L{x+16} {218-i*5}" stroke="#46619f" stroke-width="2.2" stroke-linecap="round"/>')
    return "".join(s)


# houses: x, y(top of wall), w, h, roof_light colour, lit windows [(dx,dy),...]
HOUSES = [
    (160, 258, 20, 11, "#8a4a3a", [(5, 4)]),          # reddish roof, left of church
    (242, 256, 24, 12, "#5d7186", [(15, 5)]),
    (270, 260, 18, 10, "#46586e", []),
    (296, 254, 26, 13, "#6b7f96", [(6, 5), (17, 7)]),
    (328, 258, 24, 11, "#54687f", [(17, 4)]),
    (354, 262, 22, 10, "#46586e", []),
    (232, 280, 30, 14, "#7d8fa5", [(8, 5)]),          # pale striped roof, foreground
    (272, 284, 24, 12, "#5d7186", []),
    (306, 278, 32, 15, "#6b7f96", [(22, 6)]),
    (346, 284, 26, 12, "#54687f", [(5, 4)]),
]


def house(x, y, w, h, roof_light, wins, detail=False):
    """Two-tone roof (dark left slope, lit right slope), shaded wall."""
    ridge_x, ridge_y = x + w * 0.42, y - 8
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C["wall"]}"/>']
    if detail:
        s.append(f'<rect x="{x}" y="{y}" width="{w*0.45:.0f}" height="{h}" fill="{C["wall_dark"]}"/>')
    s += [
         f'<polygon points="{x-2},{y} {ridge_x:.0f},{ridge_y} {x+w*0.45:.0f},{y}" fill="{C["roof_dark"]}"/>',
         f'<polygon points="{ridge_x:.0f},{ridge_y} {x+w+2},{y} {x+w*0.45:.0f},{y}" fill="{roof_light}"/>']
    if detail:
        s.append(f'<path d="M{ridge_x:.0f} {ridge_y} L{x+w+1} {y-1}" stroke="#c9d4e2" stroke-width="1.1"/>')
        for i in range(3):  # roof tile strokes on lit slope
            t = 0.25 + i * 0.25
            s.append(f'<path d="M{ridge_x+(x+w-ridge_x)*t:.0f} {ridge_y+(y-ridge_y)*t:.0f} '
                     f'L{x+w*0.45+(w*0.55)*t:.0f} {y-1}" stroke="{C["roof_dark"]}" stroke-width="1" opacity="0.55"/>')
        s.append(f'<rect x="{x+w-7}" y="{ridge_y-4}" width="4" height="7" fill="{C["wall_dark"]}"/>')  # chimney
        for dx, dy in wins:  # sparse warm window + faint glow
            s.append(f'<circle cx="{x+dx+2}" cy="{y+dy+3}" r="5" fill="url(#halo)"/>')
            s.append(f'<rect x="{x+dx}" y="{y+dy}" width="4" height="6" fill="{C["window"]}"/>')
        s.append(f'<rect x="{x+3}" y="{y+h-8}" width="4" height="8" fill="{C["roof_dark"]}"/>')  # door
    else:
        for dx, dy in wins:
            s.append(f'<rect x="{x+dx}" y="{y+dy}" width="4" height="5" fill="{C["window"]}"/>')
    return "".join(s)


def church(detail=False):
    """White-grey nave, steep two-tone roof, tall thin spire, arched windows."""
    s = [f'<rect x="194" y="242" width="40" height="26" fill="#8b99ab"/>',
         f'<rect x="194" y="242" width="15" height="26" fill="#77879a"/>',
         f'<polygon points="190,244 214,224 214,244" fill="{C["roof_dark"]}"/>',
         f'<polygon points="214,224 238,244 214,244" fill="#46586e"/>',
         # tower + spire (top y=190)
         f'<rect x="209" y="232" width="11" height="36" fill="#a7b3c2"/>',
         f'<rect x="209" y="232" width="4" height="36" fill="#77879a"/>',
         f'<polygon points="210,234 214.5,192 219,234" fill="#93a3b4"/>',
         f'<polygon points="210,234 214.5,192 214.5,234" fill="#54687f"/>']
    if detail:
        s += [f'<path d="M214.5 192 L214.5 187 M212 189.5 L217 189.5" stroke="#c3ccd8" stroke-width="1.4"/>',
              f'<path d="M212 240 a2.5 4 0 0 1 5 0 l0 7 l-5 0 Z" fill="{C["roof_dark"]}"/>',   # tower arch
              f'<path d="M199 250 a3 5 0 0 1 6 0 l0 10 l-6 0 Z" fill="{C["roof_dark"]}"/>',    # nave arch dark
              f'<circle cx="227" cy="255" r="6" fill="url(#halo)"/>',
              f'<path d="M224 250 a3 5 0 0 1 6 0 l0 10 l-6 0 Z" fill="{C["window"]}"/>',        # one lit arch
              f'<path d="M194 268 L234 268" stroke="{C["roof_dark"]}" stroke-width="1.6"/>',
              f'<path d="M209 252 L209 268 M220 252 L220 268" stroke="#77879a" stroke-width="1.2"/>',  # buttress lines
              f'<path d="M214 224 L238 244" stroke="#c9d4e2" stroke-width="1.1"/>']
    return "".join(s)


def village(detail=False, part="all"):
    s = []
    if part != "church":
        s.append(f'<rect x="148" y="240" width="232" height="61" fill="{C["village"]}"/>')
        # blue-green tree band, scalloped, denser at right as in original
        for i, tx in enumerate(range(162, 380, 16 if detail else 24)):
            s.append(f'<ellipse cx="{tx}" cy="{242 - (i % 3) * 2}" rx="13" ry="9" '
                     f'fill="{"#33507c" if i % 2 else "#2c4470"}"/>')
            if detail:
                s.append(f'<path d="M{tx-9} 240 a10 7 0 0 1 18 -2" fill="none" '
                         f'stroke="#6f96b8" stroke-width="1.8" stroke-linecap="round"/>')
                s.append(f'<path d="M{tx-6} 246 a8 5 0 0 1 13 -1" fill="none" '
                         f'stroke="#4a7a6a" stroke-width="1.6" stroke-linecap="round"/>')
        s += [house(*h, detail=detail) for h in HOUSES]
    if part != "houses":
        s.append(church(detail))
    return "".join(s)


# Wider, irregular flame silhouette: main tongue + left spike + right flame.
CYPRESS_D = (
    "M78 14 Q82 38 79 62 Q87 78 84 100 Q94 116 90 140 Q98 128 104 148 "
    "Q112 132 118 164 Q108 186 124 208 Q148 234 163 266 Q170 284 171 301 "
    "L42 301 Q44 272 52 246 Q58 222 54 198 Q64 176 58 150 "
    "Q50 126 60 100 Q67 124 68 94 Q65 58 70 34 Q73 20 78 14 Z"
)


def cypress(detail=False):
    s = [f'<path d="{CYPRESS_D}" fill="{C["cypress"]}"/>']
    if detail:  # inner lighter flame, offset right
        s.append(f'<path d="M82 70 Q88 118 86 162 Q98 152 106 184 Q118 226 134 264 '
                 f'L140 301 L72 301 Q66 242 70 184 Q72 118 82 70 Z" fill="{C["cypress2"]}" opacity="0.7"/>')
    if detail:
        for i, x in enumerate(range(54, 150, 11)):
            top = 70 + abs(x - 82) * 1.5
            s.append(f'<path d="M{x} 298 C{x-9} 262 {x+8} 228 {x-7} 196 C{x+6} 168 {x-4} 130 {x+2} {top:.0f}" fill="none" '
                     f'stroke="{"#3a2e1c" if i % 3 == 0 else C["cypress_hi"]}" '
                     f'stroke-width="2.4" stroke-linecap="round" opacity="0.65"/>')
    return "".join(s)


def sky_waves(detail=False):
    s = []
    bands = ["M-5 96 C60 74 120 66 190 60", "M-5 118 C70 100 140 92 215 88",
             "M215 196 C280 178 335 158 385 128", "M235 212 C300 198 350 184 385 166",
             "M110 214 C180 200 260 196 330 176"]
    for i, d in enumerate(bands):
        s.append(f'<path d="{d}" fill="none" stroke="{C["wave"]}" '
                 f'stroke-width="{11-i*1.4:.1f}" stroke-linecap="round" opacity="0.5"/>')
        if detail:
            s.append(f'<path d="{d}" fill="none" stroke="{C["pale2"]}" stroke-width="2.4" '
                     f'stroke-dasharray="12 6" stroke-linecap="round" transform="translate(0 7)"/>')
    for cx, cy, r in SWIRLS:
        for k in range(3 if not detail else 5):
            s.append(f'<path d="{spiral(cx+k*4-8, cy+k*3-6, r*(0.5+0.13*k), 1.5, k*1.1)}" fill="none" '
                     f'stroke="{C["pale"] if k % 2 else C["wave"]}" stroke-width="{7.5-k*0.9:.1f}" '
                     f'stroke-linecap="round" opacity="{0.34+0.09*k:.2f}"/>')
    return "".join(s)


def tier(detail=False):
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        DEFS, f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        sky_waves(detail),
        "".join(star(*st, detail=detail) for st in STARS),
        moon(detail), hills(detail), village(detail), cypress(detail),
        '</svg>'])


# ---------------- tier 3: rule-generated strokes (v12 guide sec.5) ----------------
class RNG:
    def __init__(self, seed=20261219):
        self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


def tier3():
    r = RNG()
    vortices = [(cx, cy, 1.5, rad * 0.8) for cx, cy, rad in SWIRLS] + \
               [(x, y, 0.7, hr * 1.6) for x, y, hr, _ in STARS] + \
               [(MOON[0], MOON[1], 0.9, 34)]

    def field(x, y):
        vx, vy = 1.0, 0.35 * math.sin(x / 40 + y / 30)
        for cx, cy, strength, rad in vortices:
            dx, dy = x - cx, y - cy
            f = strength * math.exp(-(dx * dx + dy * dy) / (2 * rad * rad))
            vx += -dy / rad * f * 2.2
            vy += dx / rad * f * 2.2
        n = math.hypot(vx, vy) or 1
        return vx / n, vy / n

    sky_pal = ["#16296e", "#1d3a8f", "#274b9f", "#3a63b4", "#5d84c4", "#8fb0da", "#c3d4ea", "#e3e9dc"]
    warm_pal = ["#fbeea8", "#f7dc82", "#f2c230"]
    groups = {k: {} for k in ("sky", "halo", "land", "cyp")}

    def add(pts, color, width, region):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    lights = [(sx, sy) for sx, sy, _, _ in STARS] + [(MOON[0], MOON[1])]
    for _ in range(3300):  # sky flow field
        x, y = r() * W, r() * 220
        pts = [(x, y)]
        for _ in range(3 + int(r() * 4)):
            vx, vy = field(x, y)
            x, y = x + vx * 3.1, y + vy * 3.1
            pts.append((x, y))
        near = min(math.hypot(x - cx, y - cy) for cx, cy in lights)
        swirl_near = min(math.hypot(x - cx, y - cy) for cx, cy, _ in SWIRLS)
        if near < 20 and r() < 0.18:
            color = warm_pal[int(r() * 3)]
        else:
            t = (y / 220) * 0.55 + r() * 0.4 + (0.25 if swirl_near < 55 else 0)
            color = sky_pal[int(min(1.0, max(0.0, t)) * (len(sky_pal) - 1))]
        add(pts, color, 1.5 if r() < 0.6 else 2.3, "sky")

    for cx, cy, hr, _ in STARS + [(MOON[0], MOON[1], 40, 0)]:  # concentric halo arcs, warm
        for ring in range(3):
            rad = hr * (0.45 + ring * 0.22)
            for _ in range(6):
                a0 = r() * 2 * math.pi
                pts = [(cx + rad * math.cos(a0 + k * 0.14), cy + rad * math.sin(a0 + k * 0.14))
                       for k in range(3)]
                add(pts, ["#fbeea8", "#fbeea8", "#f7dc82"][int(r() * 3)], 1.2, "halo")

    for _ in range(650):  # hill contour strokes
        x = r() * W
        base = 226 - 76 * (x / W) ** 2
        y = base + 6 + r() * 26
        if y > 252:
            continue
        pts = [(x + i * 4, y + math.sin(i + x) * 1.2 - i * 0.7) for i in range(4)]
        add(pts, ["#21366e", "#2e4486", "#46619f", "#5d84c4"][int(r() * 4)], 1.8, "land")

    for _ in range(700):  # village / tree-band short strokes
        x, y = 150 + r() * 230, 236 + r() * 62
        pts = [(x, y), (x + 5 + r() * 5, y + (r() - 0.5) * 2)]
        add(pts, ["#1b2a4c", "#2c4470", "#46619f", "#4a7a6a", "#6f96b8"][int(r() * 5)], 1.8, "land")

    for _ in range(1000):  # cypress flame strokes, clipped to silhouette
        t = r()
        cx = 84 + (r() - 0.5) * (14 + 78 * t)
        y0 = 36 + t * 262
        pts = [(cx + math.sin(i * 1.3 + t * 9) * 2.6, y0 - i * 5.5) for i in range(4)]
        add(pts, ["#0a180f", "#0f2016", "#1d3a26", "#2e5233", "#3a2e1c"][int(r() * 5)], 2.0, "cyp")

    def render(group):
        return "".join(f'<path d="{" ".join(subs)}" fill="none" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>'
                       for (c, w), subs in group.items())

    sky_clip = ('<clipPath id="skyreg"><path d="M0 0 L380 0 L380 150 C330 160 285 178 245 190 '
                'C205 196 140 200 105 222 C70 214 40 210 0 226 Z"/></clipPath>')
    cyp_clip = f'<clipPath id="cypreg"><path d="{CYPRESS_D}"/></clipPath>'
    defs = DEFS.replace('</defs>', sky_clip + cyp_clip + '</defs>')

    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        defs, f'<rect width="{W}" height="{H}" fill="{C["sky_mid"]}"/>',
        f'<g clip-path="url(#skyreg)">{render(groups["sky"])}</g>',
        hills(), village(detail=True, part="houses"),
        render(groups["land"]),
        village(detail=True, part="houses"),
        cypress(detail=False),
        f'<g clip-path="url(#cypreg)">{render(groups["cyp"])}</g>',
        # fixed shapes above strokes: church, windows/roofs redrawn crisp
        village(detail=True, part="church"),
        "".join(house(*h, detail=True) for h in HOUSES),
        render(groups["halo"]),
        "".join(star(*st, detail=False) for st in STARS),
        moon(detail=False),
        '</svg>'])


def subpaths(svg):
    shapes = len(re.findall(r'<(circle|rect|ellipse|polygon)[ >]', svg))
    return shapes + sum(d.count('M') for d in re.findall(r' d="([^"]+)"', svg))


if __name__ == "__main__":
    for name, svg in [("tier1.svg", tier(False)), ("tier2.svg", tier(True)),
                      ("tier3.svg", tier3())]:
        open(name, "w").write(svg)
        print(name, "subpaths", subpaths(svg), "bytes", len(svg))
