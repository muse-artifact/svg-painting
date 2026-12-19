#!/usr/bin/env python3
"""Great Wave off Kanagawa, tiers 1-3, following painting-to-svg-method v10.0.2.
Source image: Wikimedia Commons 'File:The Great Wave off Kanagawa.jpg' 1920x1324 thumb.
Canvas 380x262. Coordinates measured on grid overlay (fractions x 380 / 262)."""
import math

W, H = 380, 262
C = dict(
    sky="#e6d7ba", sky_low="#cbbfa4", gray_top="#9a9c96", gray_low="#43464a",
    cloud="#f0e8d2", foam="#f6f0dd", foam_blue="#a9c6dc",
    wave_dark="#17325f", wave_mid="#2e5486", wave_light="#5d87b0", wave_pale="#93b4d0",
    fuji_snow="#f6f0dd", fuji_dark="#2c4a72",
    boat="#c9a86a", boat_dark="#8a6f42", crew="#33507e", ink="#26303c",
)

# main wave outer silhouette (foam crest) and inner dark body, measured points
WAVE_OUTER = ("M-5 118 C30 92 62 58 96 40 C118 28 140 26 156 38 C176 52 196 74 208 92 "
              "C196 84 184 82 176 88 C190 96 198 108 196 120 C184 108 170 104 160 110 "
              "C168 128 168 150 158 168 C148 186 132 196 114 198 L-5 210 Z")
WAVE_BODY = ("M18 128 C52 100 84 66 112 50 C132 40 150 44 162 58 C176 74 186 92 188 106 "
             "C176 96 164 94 156 102 C166 118 166 140 156 158 C144 178 124 188 100 190 "
             "L6 198 Z")
# curl center for stripe arcs
CURL = (168, 118)


def sky():
    return (
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{C["sky"]}"/>'
        f'<stop offset="0.45" stop-color="{C["sky_low"]}"/>'
        f'<stop offset="0.62" stop-color="{C["gray_top"]}"/>'
        f'<stop offset="0.85" stop-color="{C["gray_low"]}"/>'
        '</linearGradient></defs>'
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
        # pale cloud shapes right of wave
        f'<path d="M205 62 C225 44 248 40 258 30 C266 44 282 48 300 52 C282 62 262 66 246 78 '
        f'C232 88 214 84 205 74 Z" fill="{C["cloud"]}" opacity="0.8"/>'
        f'<path d="M38 66 C52 54 70 52 84 58 C72 68 54 72 38 70 Z" fill="{C["cloud"]}" opacity="0.7"/>'
    )


def fuji():
    return (
        f'<polygon points="210,194 241,162 272,194" fill="{C["fuji_snow"]}"/>'
        f'<path d="M222 186 L230 178 L236 184 L242 177 L248 184 L254 178 L262 187 L272 194 L210 194 Z" '
        f'fill="{C["fuji_dark"]}"/>'
    )


def sea_base():
    return (f'<path d="M0 200 C60 188 120 196 180 190 C250 183 320 184 380 174 L380 262 L0 262 Z" fill="{C["wave_mid"]}"/>'
            f'<path d="M0 226 C110 210 260 214 380 200 L380 262 L0 262 Z" fill="{C["wave_dark"]}"/>'
            # right slope wave
            f'<path d="M380 118 C360 146 344 172 330 198 C316 224 300 246 284 262 L380 262 Z" '
            f'fill="{C["foam"]}"/>'
            f'<path d="M380 150 C360 176 344 202 330 226 C344 220 364 214 380 212 Z" fill="{C["wave_mid"]}"/>'
            # foreground wave bottom-left
            f'<path d="M0 262 L0 238 C26 224 58 222 84 234 C104 224 128 228 140 244 L146 262 Z" '
            f'fill="{C["foam"]}"/>'
            f'<path d="M4 262 C8 244 26 234 46 236 C64 238 76 248 80 262 Z" fill="{C["wave_dark"]}"/>'
            )


def claw_foam(detail=False):
    """foam claws along crest edge: overlapping circles + hooks"""
    pts = [(96, 42), (116, 34), (136, 36), (154, 46), (170, 60), (184, 76),
           (196, 92), (202, 106), (60, 66), (40, 88), (24, 108)]
    s = []
    for i, (x, y) in enumerate(pts):
        r = 13 - i * 0.5
        s.append(f'<circle cx="{x}" cy="{y}" r="{r:.0f}" fill="{C["foam"]}"/>')
        s.append(f'<circle cx="{x+7}" cy="{y+6}" r="{r*0.62:.0f}" fill="{C["foam_blue"]}"/>')
        if detail:
            s.append(f'<path d="M{x-6} {y+6} q7 -6 13 -1" fill="none" '
                     f'stroke="{C["wave_mid"]}" stroke-width="1.2"/>')
    return "".join(s)


def wave(detail=False):
    s = [f'<path d="{WAVE_OUTER}" fill="{C["foam"]}"/>',
         f'<path d="{WAVE_BODY}" fill="{C["wave_dark"]}"/>']
    # stripe arcs following curl, clipped to body
    stripes = []
    n = 9 if detail else 5
    for i in range(n):
        r = 22 + i * (74 / n)
        col = [C["wave_light"], C["wave_pale"], C["wave_mid"]][i % 3]
        stripes.append(
            f'<path d="M{CURL[0]-r:.0f} {CURL[1]+r*0.55:.0f} A{r:.0f} {r*0.92:.0f} 0 0 1 '
            f'{CURL[0]+r*0.35:.0f} {CURL[1]-r*0.8:.0f}" fill="none" stroke="{col}" '
            f'stroke-width="{3.2 if detail else 4.5}"/>')
    s.append(f'<defs><clipPath id="wavebody"><path d="{WAVE_BODY}"/></clipPath></defs>'
             f'<g clip-path="url(#wavebody)">{"".join(stripes)}</g>')
    s.append(claw_foam(detail))
    if detail:
        # foam patches on left slope + spray dots in hollow
        for x, y, r in [(36, 128, 10), (66, 116, 12), (96, 128, 10), (52, 150, 9), (120, 108, 8)]:
            s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{C["foam"]}" opacity="0.92"/>')
            s.append(f'<circle cx="{x+8}" cy="{y+5}" r="{r*0.6:.0f}" fill="{C["foam_blue"]}"/>')
    return "".join(s)


def boat(x, y, length, angle, crew_n, detail=False):
    """hull along +x from (x,y), rotated by angle deg around (x,y)"""
    hull = (f'<path d="M-6 -6 Q{length*0.5:.0f} 8 {length} -8 L{length-12} 6 '
            f'Q{length*0.5:.0f} 16 8 10 Z" fill="{C["boat"]}"/>'
            f'<path d="M4 1 Q{length*0.5:.0f} 9 {length-8} -3" fill="none" '
            f'stroke="{C["boat_dark"]}" stroke-width="2"/>')
    crew = ""
    if detail:
        dots = []
        for i in range(crew_n):
            cx = 14 + i * (length - 30) / max(1, crew_n - 1)
            dots.append(f'<circle cx="{cx:.0f}" cy="-3" r="3.4" fill="{C["crew"]}"/>'
                        f'<circle cx="{cx:.0f}" cy="-7" r="2.1" fill="{C["foam"]}"/>')
        crew = "".join(dots)
    return f'<g transform="translate({x} {y}) rotate({angle})">{hull}{crew}</g>'


def boats(detail=False):
    # three boats measured: left diagonal, middle curve, front long
    return (boat(28, 168, 86, 24, 8, detail)
            + boat(212, 196, 128, -16, 8, detail)
            + boat(158, 228, 150, 7, 6, detail))


def spray(detail=False):
    if not detail:
        return ""
    rng = RNG(777)
    dots = []
    for _ in range(90):
        x = 158 + rng() * 118
        y = 92 + rng() * 84
        r = 0.8 + rng() * 1.7
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{C["foam"]}"/>')
    return "".join(dots)


def title_text():
    """6.1: source <text>, converted to path by usvg after assembly.
    Cartouche x17-32 y24-79; two vertical columns."""
    left = "冨嶽三十六景"
    right = "神奈川沖浪裏"
    s = [f'<rect x="17" y="24" width="16" height="56" fill="{C["cloud"]}" '
         f'stroke="{C["ink"]}" stroke-width="0.9"/>']
    for i, ch in enumerate(left):
        s.append(f'<text x="19.5" y="{33+i*8}" font-size="7.5" '
                 f'font-family="Noto Serif CJK JP" fill="{C["ink"]}">{ch}</text>')
    for i, ch in enumerate(right):
        s.append(f'<text x="26" y="{50+i*6.4}" font-size="6" '
                 f'font-family="Noto Serif CJK JP" fill="{C["ink"]}">{ch}</text>')
    # signature 6.2 traced strokes, left of cartouche x~8, y50-84
    s.append(f'<path d="M8 52 q3 4 0 8 M6 58 q5 -2 6 2 M9 64 q-3 6 1 10 M6 76 q6 -3 7 3 M8 82 q4 2 6 -2" '
             f'fill="none" stroke="{C["ink"]}" stroke-width="1.3" stroke-linecap="round"/>')
    return "".join(s)


def tier(detail=False):
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        sky(), sea_base(), fuji(), wave(detail), boats(detail), spray(detail),
        title_text(), '</svg>'])


class RNG:
    def __init__(self, seed=20261219):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


def catmull(pts, t):
    n = len(pts) - 1
    seg = min(n - 1, int(t * n))
    u = t * n - seg
    p0 = pts[max(0, seg - 1)]; p1 = pts[seg]; p2 = pts[seg + 1]
    p3 = pts[min(n, seg + 2)]
    out = []
    for a in (0, 1):
        out.append(0.5 * ((2 * p1[a]) + (-p0[a] + p2[a]) * u +
                          (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * u * u +
                          (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * u ** 3))
    return out


# band curves: outer crest edge -> inner body edge
OUTER_PTS = [(6, 128), (52, 100), (84, 66), (112, 50), (136, 42), (158, 54), (176, 74), (188, 100)]
INNER_PTS = [(30, 196), (70, 188), (104, 182), (132, 168), (150, 146), (160, 122), (166, 104), (168, 92)]


def tier3():
    r = RNG()
    groups = {"wave": {}, "sea": {}, "foam": {}}

    def add(region, pts, color, width):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    palette = [C["wave_dark"], C["wave_mid"], C["wave_light"], C["wave_pale"], C["foam"]]
    # band-interpolation strokes inside wave body
    for _ in range(2600):
        sv, k = r(), r()
        pts = []
        for step in range(4):
            a = catmull(OUTER_PTS, min(1, sv + step * 0.016))
            b = catmull(INNER_PTS, min(1, sv + step * 0.016))
            pts.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
        band = int(k * 6)
        color = palette[min(4, band % 5)] if r() < 0.8 else palette[int(r() * 5)]
        add("wave", pts, color, 1.7 if r() < 0.6 else 2.5)

    # recursive claw foam along crest
    def claw(x, y, ang, length, depth, width):
        pts = [(x, y)]
        a = ang
        for i in range(5):
            a += 0.32
            x += math.cos(a) * length / 5
            y += math.sin(a) * length / 5
            pts.append((x, y))
        add("foam", pts, C["foam"] if r() < 0.7 else C["foam_blue"], width)
        if depth > 0:
            for j in range(2 + int(r() * 2)):
                mx, my = pts[2 + j % 3]
                claw(mx, my, ang + (r() - 0.3), length * 0.45, depth - 1, width * 0.6)

    for i in range(46):
        t = i / 45
        p = catmull(OUTER_PTS, t)
        claw(p[0], p[1], -0.4 + r() * 0.9, 13 + r() * 11, 2, 2.0)
    # left slope foam claws
    for _ in range(30):
        claw(14 + r() * 110, 104 + r() * 62, r() * 1.2 - 0.6, 11 + r() * 10, 2, 2.2)

    # sea strokes
    for _ in range(1100):
        x, y = r() * W, 196 + r() * 64
        pts = [(x + i * 4.5, y + math.sin(i * 1.4 + x) * 1.6) for i in range(4)]
        add("sea", pts, palette[int(r() * 4)], 1.8)
    # spray dots as short strokes
    for _ in range(260):
        x, y = 156 + r() * 124, 90 + r() * 88
        add("foam", [(x, y), (x + 1.6, y + 0.6)], C["foam"], 1.7)

    def render(group):
        return "".join(f'<path d="{" ".join(subs)}" fill="none" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>'
                       for (c, w), subs in group.items())

    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        sky(), sea_base(), fuji(),
        f'<path d="{WAVE_OUTER}" fill="{C["foam"]}"/>',
        f'<path d="{WAVE_BODY}" fill="{C["wave_dark"]}"/>',
        f'<defs><clipPath id="wavebody"><path d="{WAVE_BODY}"/></clipPath></defs>',
        f'<g clip-path="url(#wavebody)">{render(groups["wave"])}</g>',
        render(groups["sea"]),
        boats(detail=True),
        render(groups["foam"]),
        title_text(), '</svg>'])


if __name__ == "__main__":
    open("src-tier1.svg", "w").write(tier(detail=False))
    open("src-tier2.svg", "w").write(tier(detail=True))
    open("src-tier3.svg", "w").write(tier3())
    print("written")
