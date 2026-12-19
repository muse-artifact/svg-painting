#!/usr/bin/env python3
"""Starry Night, tiers 1-3, following painting-to-svg-method v10.0.2.
Canvas 380x301 (original 1280x1014). Coordinates measured on grid overlay."""
import math

W, H = 380, 301

# measured stars: (x, y, halo_r, core_r)
STARS = [
    (34, 17, 20, 6), (89, 51, 17, 7), (124, 20, 15, 5), (158, 20, 11, 4),
    (124, 101, 12, 4), (131, 155, 26, 6), (260, 75, 17, 5),
    (48, 143, 15, 5), (15, 137, 10, 3),
]
MOON = (344, 50, 21)          # center, radius
SWIRLS = [(179, 105, 72), (255, 141, 46)]   # center, radius

C = dict(
    sky_top="#16296e", sky_mid="#22479e", sky_low="#3a63b4",
    pale="#b9cfe8", pale2="#8fb0da", wave="#d7e2ee",
    yellow="#f2c230", halo="#f5efc0", core="#f7d154",
    hill_far="#33498c", hill_near="#243a75", mountain="#1a2a57",
    village="#1d2c4e", roof="#101d3a", wall="#5d7186", window="#f2c230",
    cypress="#12241a", cypress2="#1d3a26", ground="#24382a",
)


def spiral(cx, cy, r_max, turns, phase=0.0, squash=0.82):
    pts = []
    steps = 90
    for i in range(steps + 1):
        t = i / steps
        a = phase + t * turns * 2 * math.pi
        r = 4 + t * (r_max - 4)
        pts.append((cx + r * math.cos(a), cy + r * squash * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def star(x, y, hr, cr, detail=False):
    s = [f'<circle cx="{x}" cy="{y}" r="{hr}" fill="{C["halo"]}" opacity="0.22"/>',
         f'<circle cx="{x}" cy="{y}" r="{hr*0.62:.1f}" fill="{C["halo"]}" opacity="0.38"/>']
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{hr*0.85:.1f}" fill="none" '
                 f'stroke="{C["halo"]}" stroke-width="1.6" stroke-dasharray="5 3" opacity="0.8"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{cr*1.35:.1f}" fill="{C["core"]}"/>')
    return "".join(s)


def moon(detail=False):
    x, y, r = MOON
    s = [f'<circle cx="{x}" cy="{y}" r="{r*1.9:.0f}" fill="{C["halo"]}" opacity="0.30"/>',
         f'<circle cx="{x}" cy="{y}" r="{r*1.45:.0f}" fill="{C["halo"]}" opacity="0.45"/>']
    if detail:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r*1.65:.0f}" fill="none" '
                 f'stroke="{C["halo"]}" stroke-width="2" stroke-dasharray="7 4" opacity="0.85"/>')
    s.append(f'<path d="M{x-r*0.55:.0f} {y-r:.0f} A{r} {r} 0 1 1 {x-r*0.55:.0f} {y+r:.0f} '
             f'A{r*0.45:.0f} {r*0.95:.0f} 0 1 0 {x-r*0.55:.0f} {y-r:.0f} Z" fill="{C["yellow"]}"/>')
    return "".join(s)


def hills():
    return (
        f'<path d="M0 226 C40 210 70 214 105 222 C140 200 175 196 205 206 '
        f'C245 190 285 178 330 160 L380 150 L380 301 L0 301 Z" fill="{C["hill_far"]}"/>'
        f'<path d="M205 301 L205 232 C250 214 300 200 380 188 L380 301 Z" fill="{C["hill_near"]}"/>'
        f'<path d="M318 196 C340 168 362 154 380 152 L380 200 C356 202 334 200 318 196 Z" fill="{C["mountain"]}"/>'
    )


def village(detail=False, part="all"):
    if part == "church":
        s = []
        houses = []
    else:
        s = [f'<rect x="150" y="238" width="230" height="63" fill="{C["village"]}"/>']
        # tree band above houses
        for tx in range(158, 378, 17):
            s.append(f'<ellipse cx="{tx}" cy="240" rx="13" ry="8" fill="#2c4470"/>')
    houses = [(158, 252, 26, 16), (188, 258, 20, 13), (238, 250, 30, 18),
              (272, 256, 24, 15), (300, 248, 34, 20), (338, 254, 30, 16),
              (230, 276, 36, 18), (276, 280, 30, 16), (312, 274, 40, 20)]
    for x, y, w, h in houses:
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C["wall"]}" opacity="0.38"/>')
        s.append(f'<polygon points="{x-2},{y} {x+w/2:.0f},{y-8} {x+w+2},{y}" fill="{C["roof"]}"/>')
        if detail:
            for i in range(max(1, w // 12)):
                s.append(f'<rect x="{x+5+i*12}" y="{y+5}" width="4" height="5" fill="{C["window"]}"/>')
    if part == "houses":
        return "".join(s)
    # church with spire at x=215, spire top y=188
    s.append(f'<rect x="196" y="240" width="38" height="26" fill="{C["wall"]}"/>')
    s.append(f'<polygon points="192,242 215,226 238,242" fill="{C["roof"]}"/>')
    s.append(f'<polygon points="209,240 215,188 221,240" fill="{C["wall"]}"/>')
    s.append(f'<rect x="212" y="248" width="6" height="12" fill="{C["roof"]}"/>')
    if detail:
        s.append(f'<rect x="201" y="248" width="4" height="6" fill="{C["window"]}"/>')
        s.append(f'<rect x="226" y="248" width="4" height="6" fill="{C["window"]}"/>')
    return "".join(s)


def cypress(detail=False):
    body = (f'<path d="M74 18 C70 60 66 96 60 130 C52 168 46 210 48 250 '
            f'C48 280 54 296 60 301 L162 301 C146 272 132 248 118 228 '
            f'C110 210 108 192 110 176 C104 196 100 214 96 230 '
            f'C92 196 90 150 88 110 C86 76 82 44 74 18 Z" fill="{C["cypress"]}"/>')
    if not detail:
        return body
    inner = []
    for i, x in enumerate(range(58, 112, 9)):
        inner.append(f'<path d="M{x} 296 C{x-4} 240 {x+3} 170 {x-2} {96+i*9}" fill="none" '
                     f'stroke="{C["cypress2"]}" stroke-width="3" stroke-linecap="round"/>')
    inner.append(f'<path d="M118 296 C112 262 104 236 108 206" fill="none" '
                 f'stroke="#3a2e1c" stroke-width="3" stroke-linecap="round"/>')
    return body + "".join(inner)


def sky_waves(detail=False):
    s = []
    bands = [
        "M-5 96 C60 74 120 66 190 60",
        "M-5 118 C70 100 140 92 215 88",
        "M215 196 C280 178 335 158 385 128",
        "M235 210 C300 196 350 182 385 164",
    ]
    for i, d in enumerate(bands):
        s.append(f'<path d="{d}" fill="none" stroke="{C["wave"]}" '
                 f'stroke-width="{11-i*1.5}" stroke-linecap="round" opacity="0.55"/>')
        if detail:
            s.append(f'<path d="{d}" fill="none" stroke="{C["pale2"]}" '
                     f'stroke-width="2.4" stroke-dasharray="12 6" stroke-linecap="round" '
                     f'transform="translate(0 7)"/>')
    for cx, cy, r in SWIRLS:
        for k in range(4):
            s.append(f'<path d="{spiral(cx, cy, r*(0.55+0.15*k), 1.5, k*1.1)}" fill="none" '
                     f'stroke="{C["pale"] if k%2 else C["wave"]}" stroke-width="{4.5-k*0.6}" '
                     f'stroke-linecap="round" opacity="{0.55+0.12*k}"/>')
        if detail:
            s.append(f'<path d="{spiral(cx, cy, r*0.94, 1.6, 0.5)}" fill="none" '
                     f'stroke="{C["wave"]}" stroke-width="2.2" stroke-dasharray="10 5" '
                     f'stroke-linecap="round"/>')
    return "".join(s)


def tier(detail=False):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{C["sky_top"]}"/>'
        f'<stop offset="0.55" stop-color="{C["sky_mid"]}"/>'
        f'<stop offset="1" stop-color="{C["sky_low"]}"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        sky_waves(detail),
        "".join(star(*st, detail=detail) for st in STARS),
        moon(detail),
        hills(),
        village(detail),
        cypress(detail),
        '</svg>',
    ]
    return "".join(parts)


# ---------------- tier 3: rule-generated strokes ----------------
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

    sky_palette = ["#1d3a8f", "#274b9f", "#3a63b4", "#5d84c4", "#8fb0da", "#b9cfe8", "#d7e2ee"]
    yellow_palette = ["#e9e3ac", "#f2c230", "#f7d154"]
    strokes = {"sky": {}, "land": {}}

    def add(pts, color, width, region="sky"):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        strokes[region].setdefault((color, width), []).append(d)

    # sky flow-field strokes, clipped above hills line approx y<215
    for _ in range(3400):
        x, y = r() * W, r() * 218
        pts = [(x, y)]
        for _ in range(3 + int(r() * 4)):
            vx, vy = field(x, y)
            x, y = x + vx * 3.2, y + vy * 3.2
            pts.append((x, y))
        lights = [(sx, sy) for sx, sy, _, _ in STARS] + [(MOON[0], MOON[1])]
        near_light = min(math.hypot(x - cx, y - cy) for cx, cy in lights)
        if near_light < 20 and r() < 0.4:
            color = yellow_palette[int(r() * 3)]
        else:
            t = min(1.0, max(0.0, (y / 218) * 0.7 + r() * 0.45))
            color = sky_palette[int(t * (len(sky_palette) - 1))]
        add(pts, color, 1.6 if r() < 0.6 else 2.4)

    # hill contour strokes
    for _ in range(700):
        x = r() * W
        base = 226 - 76 * (x / W) ** 2
        y = base + 6 + r() * 26
        if y > 252:
            continue
        pts = [(x + i * 4, y + math.sin(i + x) * 1.2 - i * 0.7) for i in range(4)]
        add(pts, ["#243a75", "#33498c", "#46619f", "#5d84c4"][int(r() * 4)], 1.8, "land")

    # cypress flame strokes (vertical, wavy)
    for _ in range(650):
        t = r()
        cx = 82 + (r() - 0.5) * (16 + 52 * t)
        y0 = 40 + t * 255
        pts = [(cx + math.sin(i * 1.3 + t * 9) * 2.5, y0 - i * 5) for i in range(4)]
        add(pts, ["#0d1d13", "#12241a", "#1d3a26", "#2c4a30", "#3a2e1c"][int(r() * 5)], 2.0, "land")

    # village short strokes
    for _ in range(500):
        x, y = 150 + r() * 230, 240 + r() * 58
        pts = [(x, y), (x + 5 + r() * 5, y + (r() - 0.5) * 2)]
        add(pts, ["#1d2c4e", "#2c4470", "#46619f", "#5d7186"][int(r() * 4)], 1.8, "land")

    def render(group):
        return "".join(
            f'<path d="{" ".join(subs)}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round"/>'
            for (color, width), subs in group.items())
    sky_clip = ('<clipPath id="skyreg"><path d="M0 0 L380 0 L380 150 C330 160 285 178 245 190 '
                'C205 196 140 200 105 222 C70 214 40 210 0 226 Z"/></clipPath>')
    body = [f'<defs>{sky_clip}</defs>',
            f'<g clip-path="url(#skyreg)">{render(strokes["sky"])}</g>',
            render(strokes["land"])]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="{C["sky_mid"]}"/>',
        hills(), village(detail=True),
        "".join(body),
        "".join(star(*st, detail=True) for st in STARS),
        moon(detail=True),
        cypress(detail=False),
        '</svg>',
    ]
    # cypress strokes must sit above silhouette: rebuild order
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="{C["sky_mid"]}"/>',
        hills(), village(detail=True, part="houses"), cypress(detail=False),
        "".join(body), village(detail=True, part="church"),
        "".join(star(*st, detail=True) for st in STARS),
        moon(detail=True),
        '</svg>',
    ]
    return "".join(parts)


if __name__ == "__main__":
    open("starry-night-tier1.svg", "w").write(tier(detail=False))
    open("starry-night-tier2.svg", "w").write(tier(detail=True))
    open("starry-night-tier3.svg", "w").write(tier3())
    print("written")
