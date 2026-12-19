#!/usr/bin/env python3
"""Great Wave off Kanagawa (神奈川沖浪裏), tiers 1-3, painting-to-svg-method v14.

Feature table + technique plan: features.md (sec.1.4 lookup). Composition
coordinates reuse the measured parameters of earlier versions (assets);
technique choices come from the lookup:
  flat faces -> low-contrast flat field (tier3); wave body along-shape ->
  band interpolation around the curl centre; claw foam / spray / speckle ->
  pattern-fill generator (unit defined at tier1/2, tiled at tier3);
  bokashi -> opaque gradient face (the only gradient: a continuous colour-face
  transition); sharp edges -> clip, broken claw tips -> gaps.
  v14: no gradient stacking and no semi-transparent overlay anywhere else --
  every former opacity layer is a solid colour pre-mixed against the face
  under it, and the flat field is solid strokes within +/-1.1% lightness.
Canvas 380x262 from original.jpg (1100x759). Text grading (sec.6): tier1
cartouche column blocks, tier2 glyph paths via usvg + traced signature,
tier3 reuses tier2 glyphs as fixed shapes.
"""
import colorsys
import math
import os
import re
import subprocess

W, H = 380, 262
HERE = os.path.dirname(os.path.abspath(__file__))
USVG = os.path.expanduser("~/workspace/tools/resvg-0.51.0/usvg")
FONT_FILE = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
FONT_FAMILY = "Noto Serif CJK JP"

C = dict(
    sky_top="#eed8b4", sky="#ead2ac", sky_low="#e2c69c",
    cloud="#f8f0db", foam="#f8f2e2", foam_blue="#a8c8de", foam_mid="#6f9cc0",
    wave_dark="#122e63", wave_mid="#2a5288", wave_light="#5d87b0",
    wave_pale="#9dbfd8", sea_dark="#173a6e",
    fuji_snow="#f8f2e2", fuji_dark="#1d3d6e",
    boat="#c9a35e", boat_dark="#8a6f42", crew="#2c4a7c", ink="#26303c",
)

# --- measured shapes (reused parameters) -----------------------------------
WAVE_OUTER = ("M-5 122 C25 90 55 58 88 40 C112 27 136 24 152 34 "
              "C170 45 184 64 192 84 C180 74 166 72 158 80 "
              "C170 92 174 110 168 130 C161 152 146 170 126 180 "
              "C90 192 40 196 -5 198 Z")
WAVE_BODY = ("M18 138 C45 105 72 72 98 54 C116 42 134 42 146 54 "
             "C158 66 166 82 168 98 C158 90 148 90 142 98 "
             "C150 112 150 130 142 146 C132 164 114 176 92 180 L8 188 Z")
CURL = (148, 102)
FG_HUMP = ("M-5 212 C30 192 70 174 102 161 C118 155 131 155 143 165 "
           "C166 184 186 206 206 229 L216 262 L-5 262 Z")
RIGHT_SLOPE = ("M380 104 C352 140 324 168 294 190 C266 210 236 220 204 221 "
               "C248 234 312 232 380 208 Z")
SEA_BASE = ("M0 202 C70 192 150 198 220 206 C290 214 340 210 380 200 "
            "L380 262 L0 262 Z")
SKY_CLIP = ("M0 0 L380 0 L380 122 C320 108 255 108 218 96 C200 66 178 38 150 28 "
            "C118 18 82 34 52 66 C32 88 14 106 0 116 Z")
BOKASHI = ("M146 112 C195 88 260 84 318 84 C345 84 368 88 380 96 "
           "L380 210 C318 220 248 216 202 206 C172 178 154 144 146 112 Z")
# foam head mass: crest foam reaching right, claws reach x~235 in original
FOAM_HEAD = ("M104 48 C124 34 146 34 160 46 C178 56 194 70 206 86 "
             "C216 98 222 108 218 116 C206 112 198 104 190 108 "
             "C182 116 172 116 166 108 C156 92 148 76 136 64 "
             "C124 54 112 52 104 48 Z")


class RNG:
    def __init__(self, seed=20261219):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


# --- pattern-fill generator (v13 sec.5.4) ----------------------------------
def claw_unit(cx, cy, scale, ang, rng, detail=True):
    """Unit shape: 3 hooked claws fanning from (cx,cy), dark under-hook +
    white/blue face hook. Defined once, tiled by the pattern filler."""
    out = []
    hooks = 3
    for j in range(hooks):
        a = ang + (j - 1) * 0.42 + (rng() - 0.5) * 0.4
        ln = scale * (0.45 + rng() * 0.65)
        ox = cx + (j - 1) * scale * 0.26
        oy = cy + abs(j - 1) * scale * 0.12
        x1, y1 = ox + math.cos(a) * ln, oy + math.sin(a) * ln
        curl = 1.25 + rng() * 0.65
        x2 = x1 + math.cos(a + curl) * ln * (0.4 + rng() * 0.3)
        y2 = y1 + math.sin(a + curl) * ln * (0.4 + rng() * 0.3)
        col = C["foam"] if j != 1 else _mix(C["foam"], C["foam_blue"], 0.55)
        d = f"M{ox:.0f} {oy:.0f} Q{x1:.0f} {y1:.0f} {x2:.0f} {y2:.0f}"
        if detail:
            out.append(f'<path d="{d}" fill="none" stroke="{C["wave_mid"]}" '
                       f'stroke-width="{3.1 * scale / 10:.1f}" stroke-linecap="round"/>')
            out.append(f'<path d="{d}" fill="none" stroke="{col}" '
                       f'stroke-width="{2.0 * scale / 10:.1f}" stroke-linecap="round"/>')
        else:
            out.append(f'<path d="{d}" fill="none" stroke="{C["foam_mid"]}" '
                       f'stroke-width="{2.6 * scale / 10:.1f}" stroke-linecap="round"/>')
    return "".join(out)


def tile_along(points, spacing, scale, ang_fn, rng, detail=True, jitter=2.5):
    """Pattern fill along an edge polyline: units at spacing, random gaps."""
    out, carry = [], 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        t = spacing - carry
        while t < seg:
            u = t / seg
            x, y = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
            if rng() > 0.12:  # random gap, broken edge
                out.append(claw_unit(x + (rng() - 0.5) * jitter,
                                     y + (rng() - 0.5) * jitter,
                                     scale * (0.65 + rng() * 0.7),
                                     ang_fn(x, y), rng, detail))
            t += spacing * (0.8 + rng() * 0.45)
        carry = seg - (t - spacing)
    return "".join(out)


def tile_region(poly, spacing, scale, ang_fn, rng, accept=None):
    """Pattern fill inside a polygon on a jittered grid."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    out, row = [], 0
    y = min(ys) + spacing / 2
    while y < max(ys):
        x = min(xs) + spacing / 2 + (spacing / 2 if row % 2 else 0)
        while x < max(xs):
            jx, jy = x + (rng() - 0.5) * spacing * 1.1, y + (rng() - 0.5) * spacing * 1.0
            if in_poly(jx, jy, poly) and rng() > 0.15 \
                    and (accept is None or rng() < accept(jx, jy)):
                out.append(claw_unit(jx, jy, scale * (0.65 + rng() * 0.7),
                                     ang_fn(jx, jy), rng, True))
            x += spacing
        y += spacing * 0.85
        row += 1
    return "".join(out)


def in_poly(x, y, poly):
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


# --- sky / background ------------------------------------------------------
def sky():
    # solid sky face (no gradient); clouds are solid pre-mixed colours.
    # Bokashi is the sole gradient: an opaque continuous colour-face
    # transition from sky colour down to near-black, no stop-opacity.
    return ('<defs>'
            '<linearGradient id="bokashi" gradientUnits="userSpaceOnUse" x1="0" y1="80" x2="0" y2="222">'
            f'<stop offset="0" stop-color="{C["sky"]}"/>'
            '<stop offset="0.25" stop-color="#a79b87"/>'
            '<stop offset="0.55" stop-color="#6b6357"/>'
            '<stop offset="0.8" stop-color="#403c34"/>'
            '<stop offset="1" stop-color="#2f2c27"/>'
            '</linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="{C["sky"]}"/>'
            f'<path d="{BOKASHI}" fill="url(#bokashi)"/>')


def clouds():
    return (f'<path d="M214 66 C226 54 246 52 258 44 C266 34 278 28 288 32 '
            f'C296 38 296 46 306 50 C322 54 334 60 332 68 C320 76 300 74 '
            f'288 80 C268 88 244 86 230 78 C218 74 210 72 214 66 Z" '
            f'fill="{_mix(C["sky"], C["cloud"], 0.44)}"/>'
            f'<path d="M38 62 C52 50 72 48 86 54 C74 64 54 68 38 66 Z" '
            f'fill="{_mix(C["sky"], C["cloud"], 0.7)}"/>')


def fuji():
    # apex (241,166), base x214-268: snow cap over dark foot, jagged join
    return (f'<path d="M210 198 C224 182 234 169 241 161 C248 169 260 183 272 198 Z" '
            f'fill="{C["fuji_dark"]}"/>'
            f'<path d="M224 187 C231 176 237 167 241 161 C245 167 252 177 258 187 '
            f'L250 184 L245 189 L240 184 L235 189 L230 184 Z" fill="{C["fuji_snow"]}"/>'
            f'<path d="M210 198 C224 182 234 169 241 161 C248 169 260 183 272 198" '
            f'fill="none" stroke="{C["ink"]}" stroke-width="0.8"/>')


# --- sea, right slope, foreground ------------------------------------------
def sea_and_slopes(tier, field=""):
    detail = tier >= 2
    s = [f'<path d="{SEA_BASE}" fill="{C["wave_mid"]}"/>',
         f'<path d="M0 228 C110 214 260 218 380 204 L380 262 L0 262 Z" '
         f'fill="{C["sea_dark"]}"/>',
         f'<path d="{RIGHT_SLOPE}" fill="{C["foam"]}"/>', field]
    # sweeping diagonal streak bands over right slope / bottom-right
    bands = [(300, 196, 380, 168), (282, 216, 380, 192), (268, 238, 380, 218),
             (322, 176, 380, 150), (292, 252, 380, 240)]
    if not detail:
        bands = bands[::2]
    for i, (x1, y1, x2, y2) in enumerate(bands):
        col = [C["wave_mid"], C["wave_light"], C["wave_dark"], C["foam_blue"]][i % 4]
        s.append(f'<path d="M{x1} {y1} C{x1+34} {y1-9} {x2-26} {y2+3} {x2} {y2} '
                 f'L{x2} {y2+10} C{x2-34} {y2+13} {x1+30} {y1+7} {x1+14} {y1+6} Z" '
                 f'fill="{col}"/>')
    s.append(f'<path d="M236 262 C300 250 348 246 380 248 L380 262 Z" '
             f'fill="{_mix(C["sea_dark"], C["wave_pale"], 0.8)}"/>')
    # dark crest band under the right slope's top edge
    s.append(f'<path d="M380 104 C352 140 324 168 294 190 L301 194 '
             f'C332 170 358 142 380 118 Z" fill="{C["wave_dark"]}"/>')
    if detail:
        rng = RNG(31337)
        s.append(tile_along([(378, 112), (352, 144), (326, 168), (300, 188)],
                            17 if tier == 2 else 8, 9,
                            lambda x, y: -2.2 + (rng() - 0.5) * 0.5, rng))
    return "".join(s)


def foreground(tier, field=""):
    detail = tier >= 2
    rng = RNG(2024)
    s = [f'<path d="{FG_HUMP}" fill="{C["foam"]}"/>']
    # light-blue wash patches on the hump slope
    if detail:
        for d in ["M36 202 C60 188 96 186 118 196 C96 208 58 212 36 202 Z",
                  "M96 226 C124 214 158 214 180 224 C156 236 118 238 96 226 Z",
                  "M120 196 C142 188 166 190 180 198 C162 206 136 206 120 196 Z"]:
            s.append(f'<path d="{d}" fill="{_mix(C["foam"], C["foam_blue"], 0.16)}"/>')
        for d in ["M52 238 C80 228 112 228 136 236 C110 244 76 246 52 238 Z",
                  "M140 244 C164 236 190 238 206 246 C186 252 158 252 140 244 Z"]:
            s.append(f'<path d="{d}" fill="{_mix(C["foam"], C["wave_mid"], 0.18)}"/>')
    # dark curls bottom-left
    dark_mass = "M-5 262 L-5 238 C14 220 44 214 68 224 C92 234 104 248 106 262 Z"
    s.append(f'<path d="{dark_mass}" fill="{C["wave_dark"]}"/>'
             f'<defs><clipPath id="fgcurl"><path d="{dark_mass}"/></clipPath></defs>')
    n = 5 if detail else 3
    for i in range(n):
        r = 14 + i * 11
        col = [C["wave_light"], C["foam_blue"], C["wave_mid"]][i % 3]
        pts = []
        for k in range(7):
            a = math.radians(200 + i * 14 + k * 22)
            pts.append(f"{50 + i * 4 + r * math.cos(a):.0f} {256 + r * 0.9 * math.sin(a):.0f}")
        s.append(f'<g clip-path="url(#fgcurl)"><path d="M{" L".join(pts)}" fill="none" '
                 f'stroke="{col}" stroke-width="{3.2 if detail else 4}" '
                 f'stroke-linecap="round"/></g>')
    s.append(field)
    if detail:
        # pattern foam along hump crest + patches down its slope
        s.append(tile_along([(28, 198), (70, 178), (102, 163), (130, 160),
                             (156, 176), (182, 200)],
                            19 if tier == 2 else 9.5, 9.5,
                            lambda x, y: -0.9 + (rng() - 0.5) * 0.6, rng))
        s.append(tile_region([(30, 196), (110, 172), (170, 200), (190, 240),
                              (120, 252), (40, 244)],
                             20 if tier == 2 else 10.5, 8.5,
                             lambda x, y: -0.6 + (rng() - 0.5) * 0.8, rng,
                             accept=lambda x, y: 0.75))
        # white speckle in the dark curls (pattern units)
        dots = []
        for _ in range(24 if tier == 2 else 80):
            x, y = rng() * 104, 222 + rng() * 38
            dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{0.7 + rng():.1f}" '
                        f'fill="{C["foam"]}"/>')
        s.append(f'<g clip-path="url(#fgcurl)">{"".join(dots)}</g>')
    return "".join(s)


# --- main wave -------------------------------------------------------------
def wave_bands(tier):
    """Band interpolation: arc bands around the curl centre, clipped to body."""
    detail = tier >= 2
    out = []
    cols = [C["wave_dark"], C["wave_dark"], C["wave_mid"], C["wave_dark"],
            C["wave_dark"], C["wave_mid"], C["wave_dark"], C["wave_mid"]]
    radii = range(14, 130, 8) if detail else range(18, 126, 18)
    for i, r in enumerate(radii):
        pts = []
        for k in range(15):
            a = math.radians(132 + k * 15)  # lower-left, up the left, over curl
            pts.append(f"{CURL[0] + r * math.cos(a):.0f} {CURL[1] + r * 0.94 * math.sin(a):.0f}")
        out.append(f'<path d="M{" L".join(pts)}" fill="none" '
                   f'stroke="{cols[i % len(cols)]}" stroke-width="{7.5 if detail else 17}" '
                   f'stroke-linecap="round"/>')
        if detail and i % 2 == 1:  # thin white line at band boundary
            pts2 = []
            for k in range(15):
                a = math.radians(132 + k * 15)
                rr = r + 4.5
                pts2.append(f"{CURL[0] + rr * math.cos(a):.0f} {CURL[1] + rr * 0.94 * math.sin(a):.0f}")
            out.append(f'<path d="M{" L".join(pts2)}" fill="none" stroke="#c9dcea" '
                       f'stroke-width="1.1" stroke-linecap="round"/>')
    return "".join(out)


def wave(tier, field=""):
    detail = tier >= 2
    rng = RNG(4242)
    s = [f'<path d="{WAVE_OUTER}" fill="{C["foam"]}"/>',
         f'<path d="M8 124 C38 90 68 60 100 42" fill="none" stroke="{_mix(C["foam"], C["foam_blue"], 0.45)}" '
         f'stroke-width="7" stroke-linecap="round"/>',
         f'<path d="M22 132 C50 100 78 72 106 54" fill="none" stroke="{_mix(C["foam"], C["foam_blue"], 0.55)}" '
         f'stroke-width="3.5" stroke-linecap="round"/>',
         f'<path d="{FOAM_HEAD}" fill="{_mix(C["foam"], C["foam_blue"], 0.28)}"/>',
         f'<path d="{WAVE_BODY}" fill="{C["wave_dark"]}"/>',
         f'<defs><clipPath id="wavebody"><path d="{WAVE_BODY}"/></clipPath></defs>',
         f'<g clip-path="url(#wavebody)">{wave_bands(tier)}</g>', field]
    if detail:
        # speckle rows following the bands (pattern units, density by radius)
        dots = []
        for r in range(24, 122, 9):
            steps = 14 if tier == 2 else 40
            for k in range(steps):
                if rng() < 0.45:
                    continue
                a = math.radians(138 + rng() * 195)
                x = CURL[0] + r * math.cos(a); y = CURL[1] + r * 0.94 * math.sin(a)
                dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{0.7 + rng() * 0.9:.1f}" '
                            f'fill="{C["foam"]}"/>')
        s.append(f'<g clip-path="url(#wavebody)">{"".join(dots)}</g>')
        # foam lace over the left slope of the body
        s.append(tile_region([(16, 140), (44, 104), (74, 76), (104, 58),
                              (124, 84), (104, 122), (70, 152), (34, 162)],
                             19 if tier == 2 else 9.5, 9,
                             lambda x, y: -0.7 + (rng() - 0.5) * 0.7, rng,
                             accept=lambda x, y: 0.9))
        # pattern-fill the foam head: dense claw units, tips pointing right/down
        s.append(tile_region([(100, 46), (132, 34), (158, 44), (186, 60),
                              (210, 82), (228, 106), (212, 116), (192, 106),
                              (176, 116), (162, 100), (146, 72), (122, 54)],
                             13 if tier == 2 else 9, 10,
                             lambda x, y: 0.55 + (rng() - 0.5) * 0.7, rng))
    if detail:  # claws along the inner curl edge
        s.append(tile_along([(172, 92), (164, 122), (148, 152), (126, 174)],
                            17 if tier == 2 else 11, 9,
                            lambda x, y: 0.9 + (rng() - 0.5) * 0.5, rng))
    # claw units along the outer crest edge (broken edge, no clip)
    crest = [(26, 106), (44, 82), (66, 60), (92, 42), (118, 32), (142, 34),
             (162, 46), (180, 62), (196, 80), (212, 96), (226, 108)]
    s.append(tile_along(crest, 23 if tier == 1 else (15 if tier == 2 else 9),
                        11 if detail else 10,
                        lambda x, y: (0.6 if x > 150 else -0.6) + (rng() - 0.5) * 0.4,
                        rng, detail=detail))
    return "".join(s)


# --- boats -----------------------------------------------------------------
def boat(x, y, length, angle, crew_n, detail, crew_at="end"):
    hull = (f'<path d="M-8 -9 Q{length*0.5:.0f} 3 {length} -13 L{length-12} -1 '
            f'Q{length*0.5:.0f} 10 4 5 Z" fill="{C["boat"]}"/>'
            f'<path d="M0 -4 Q{length*0.5:.0f} 2 {length-8} -8" fill="none" '
            f'stroke="{C["boat_dark"]}" stroke-width="1.6"/>'
            f'<path d="M8 2 Q{length*0.5:.0f} 7 {length-16} -1" fill="none" '
            f'stroke="{_mix(C["boat"], C["boat_dark"], 0.7)}" stroke-width="1.1"/>')
    if detail:  # deck planking ticks
        ticks = []
        for i in range(9):
            tx = 14 + i * (length - 34) / 8
            ticks.append(f'<path d="M{tx:.0f} -1 l2 7" stroke="{_mix(C["boat"], C["boat_dark"], 0.65)}" '
                         f'stroke-width="0.9"/>')
        hull += "".join(ticks)
    crew = ""
    if detail:
        dots = []
        for i in range(crew_n):
            cx = (length - 38 + i * 4.6) if crew_at == "end" else (22 + i * 4.6)
            cy = -1.6 - abs(cx - length / 2) / length * 7
            dots.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="3.0" ry="3.3" fill="{C["crew"]}"/>'
                        f'<circle cx="{cx:.0f}" cy="{cy-3.1:.0f}" r="1.35" fill="{C["foam"]}"/>')
        crew = "".join(dots)
    return f'<g transform="translate({x} {y}) rotate({angle})">{hull}{crew}</g>'


def boats(tier, which):
    detail = tier >= 2
    if which == "back":
        return boat(202, 200, 138, -14, 8, detail)                  # middle-right
    return (boat(8, 130, 90, 25, 7, detail, crew_at="start")        # left, over hump foot
            + boat(150, 224, 156, 2, 7, detail))                    # front long


def spray(tier):
    """Pattern units: foam dots in the hollow, density falls off from claws."""
    rng = RNG(777)
    n = {1: 8, 2: 70, 3: 340}[tier]
    dots, placed = [], 0
    while placed < n:
        x, y = 162 + rng() * 118, 72 + rng() * 118
        d = math.hypot(x - 206, y - 98)
        if rng() > max(0.1, 1.15 - d / 125):
            continue
        r = 0.55 + rng() * (1.35 if d < 55 else 0.85)
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{C["foam"]}"/>')
        placed += 1
    return "".join(dots)


# --- title: tier1 blocks / tier2-3 glyph paths -----------------------------
def title_tier1():
    s = [f'<rect x="17" y="18" width="17" height="70" fill="{C["cloud"]}" '
         f'stroke="{C["ink"]}" stroke-width="0.9"/>']
    for i, wdt in enumerate([5.2, 4.4, 5.6, 4.0, 5.0, 4.6]):
        s.append(f'<rect x="19.4" y="{22 + i * 10.4:.0f}" width="{wdt}" height="6.4" '
                 f'fill="{_mix(C["cloud"], C["ink"], 0.82)}"/>')
    for i in range(6):
        s.append(f'<rect x="27.6" y="{54 + i * 5.6:.0f}" width="3.6" height="3.8" '
                 f'fill="{_mix(C["cloud"], C["ink"], 0.75)}"/>')
    s.append(f'<path d="M8 48 q4 5 0 10 M6 62 q5 -2 6 3 M9 70 q-3 7 1 12" fill="none" '
             f'stroke="{C["ink"]}" stroke-width="1.4" stroke-linecap="round"/>')
    return "".join(s)


def title_text_source():
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'width="{W}" height="{H}">']
    for i, ch in enumerate("冨嶽三十六景"):
        s.append(f'<text x="19.2" y="{29 + i * 10.4:.1f}" font-size="8.6" '
                 f'font-family="{FONT_FAMILY}" fill="{C["ink"]}">{ch}</text>')
    for i, ch in enumerate("神奈川沖浪裏"):
        s.append(f'<text x="27.2" y="{59 + i * 5.6:.1f}" font-size="5.8" '
                 f'font-family="{FONT_FAMILY}" fill="{C["ink"]}">{ch}</text>')
    s.append('</svg>')
    return "".join(s)


def title_glyphs():
    src = os.path.join(HERE, "src-title.svg")
    out = os.path.join(HERE, "src-title-paths.svg")
    with open(src, "w", encoding="utf-8") as f:
        f.write(title_text_source())
    subprocess.run([USVG, "--use-font-file", FONT_FILE, "--skip-system-fonts",
                    src, out], check=True)
    inner = re.sub(r"^\s*<svg[^>]*>|</svg>\s*$", "", open(out, encoding="utf-8").read())
    if "<path" not in inner:
        raise RuntimeError("usvg produced no glyph paths (font missing?)")
    return inner


def title_tier2(glyphs):
    return (f'<rect x="17" y="18" width="17" height="70" fill="{C["cloud"]}" '
            f'stroke="{C["ink"]}" stroke-width="0.9"/>'
            + glyphs
            + f'<path d="M8 46 q3 4 0 8 M6 52 q5 -2 6 2 M9 58 q-3 6 1 10 '
              f'M6 70 q6 -3 7 3 M8 78 q4 2 6 -2 M7 86 q3 3 5 0" fill="none" '
              f'stroke="{C["ink"]}" stroke-width="1.3" stroke-linecap="round"/>')


# --- tier3 low-contrast flat field (sec.5.4) -------------------------------
def shift_lightness(hexcol, dl):
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, min(1, max(0, l + dl)), s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


SKY_POLY = [(0, 0), (380, 0), (380, 98), (320, 90), (255, 92), (218, 88),
            (200, 66), (178, 38), (150, 28), (118, 18), (82, 34), (52, 66),
            (32, 88), (14, 106), (0, 116)]
WAVE_POLY = [(18, 138), (45, 105), (72, 72), (98, 54), (116, 42), (146, 54),
             (168, 98), (142, 98), (142, 146), (114, 176), (92, 180), (8, 188)]
FOAM_POLYS = [[(-5, 122), (25, 90), (55, 58), (88, 40), (112, 27), (152, 34),
               (192, 84), (158, 80), (146, 54), (116, 42), (98, 54), (72, 72),
               (45, 105), (18, 138), (8, 188), (-5, 198)],
              [(6, 206), (40, 186), (80, 170), (110, 162), (143, 168),
               (176, 196), (196, 222), (150, 214), (90, 216), (30, 220)],
              [(380, 132), (352, 162), (320, 188), (292, 204), (326, 212),
               (380, 198)]]
SEA_POLYS = [[(216, 232), (300, 222), (380, 208), (380, 262), (230, 262)],
             [(268, 238), (380, 218), (380, 262), (300, 262)]]
BOKASHI_POLY = [(146, 112), (195, 88), (260, 84), (318, 84), (380, 96),
                (380, 210), (318, 220), (248, 216), (202, 206), (172, 178)]


def _mix(hex1, hex2, t):
    a = [int(hex1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _bokashi_base(x, y):
    stops = [(0.0, C["sky"]), (0.25, "#a79b87"), (0.55, "#6b6357"),
             (0.8, "#403c34"), (1.0, "#2f2c27")]
    t = min(1.0, max(0.0, (y - 80) / 142))
    for (t1, c1), (t2, c2) in zip(stops, stops[1:]):
        if t <= t2:
            return _mix(c1, c2, (t - t1) / (t2 - t1))
    return "#2f2c27"


def flat_field(only=None):
    """Low-contrast flat field: solid strokes, lightness within about
    +/-1.1% of the face colour (no opacity overlay), direction per face."""
    rng = RNG(20261219)
    groups = {}

    def add(x, y, ang, length, base, dl_scale=1.0):
        dl = (rng() * 2 - 1) * 0.011 * dl_scale
        col = shift_lightness(base, dl)
        wdt = 1.2 if rng() < 0.6 else 1.7
        x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
        mx, my = (x + x2) / 2, (y + y2) / 2 + (rng() - 0.5) * 1.6
        d = f"M{x:.1f} {y:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"
        groups.setdefault((col, wdt), []).append(d)

    def fill(polys, base, dirfn, count):
        placed, guard = 0, 0
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        while placed < count and guard < count * 30:
            guard += 1
            x = min(xs) + rng() * (max(xs) - min(xs))
            y = min(ys) + rng() * (max(ys) - min(ys))
            if not any(in_poly(x, y, poly) for poly in polys):
                continue
            add(x, y, dirfn(x, y), 4 + rng() * 5,
                base(x, y) if callable(base) else base,
                fill.dl_scale)
            placed += 1

    regions = [
        ("sky", SKY_CLIP, [SKY_POLY],
         lambda x, y: C["sky"],
         lambda x, y: (rng() - 0.5) * 0.08, 520, 0.45),
        ("bokashi", BOKASHI, [BOKASHI_POLY], _bokashi_base,
         lambda x, y: (rng() - 0.5) * 0.08, 240, 0.5),
        ("wave", WAVE_BODY, [WAVE_POLY], C["wave_dark"],
         lambda x, y: math.atan2(y - CURL[1], x - CURL[0]) + math.pi / 2, 620, 0.4),
        ("foam_wave", WAVE_OUTER, FOAM_POLYS[:1],
         C["foam"], lambda x, y: -0.5 + (rng() - 0.5) * 0.3, 200, 0.45),
        ("foam_fg", FG_HUMP, FOAM_POLYS[1:2],
         C["foam"], lambda x, y: -0.5 + (rng() - 0.5) * 0.3, 180, 0.45),
        ("foam_right", RIGHT_SLOPE, FOAM_POLYS[2:],
         C["foam"], lambda x, y: -0.5 + (rng() - 0.5) * 0.3, 100, 0.45),
        ("sea", SEA_BASE, SEA_POLYS, C["sea_dark"],
         lambda x, y: -0.22 + (rng() - 0.5) * 0.16, 720, 0.4),
    ]
    out = []
    for idx, (clip_id, clip_d, polys, base, dirfn, count, dl_scale) in enumerate(regions):
        if only is not None and clip_id not in only:
            continue
        rng = RNG(20261219 + idx * 7919)
        before = {k: len(v) for k, v in groups.items()}
        fill.dl_scale = dl_scale
        fill(polys, base, dirfn, count)
        paths = []
        for (col, wdt), subs in groups.items():
            new = subs[before.get((col, wdt), 0):]
            if new:
                paths.append(f'<path d="{" ".join(new)}" fill="none" stroke="{col}" '
                             f'stroke-width="{wdt}" stroke-linecap="round"/>')
        out.append(f'<defs><clipPath id="field-{clip_id}"><path d="{clip_d}"/></clipPath></defs>'
                   f'<g clip-path="url(#field-{clip_id})">{"".join(paths)}</g>')
    return "".join(out)


# --- assembly --------------------------------------------------------------
def scene(tier, glyphs=None):
    # tier3 flat field is layered per face: each region's field goes right
    # after its own face and under claws / boats / fixed shapes, so solid
    # strokes never sit on a neighbouring face.
    f = (lambda names: flat_field(names)) if tier == 3 else (lambda names: "")
    body = (sky() + f({"sky", "bokashi"}) + clouds()
            + sea_and_slopes(tier, f({"sea", "foam_right"})) + fuji()
            + wave(tier, f({"wave", "foam_wave"}))
            + boats(tier, "back") + foreground(tier, f({"foam_fg"}))
            + boats(tier, "front") + spray(tier))
    title = title_tier1() if glyphs is None else title_tier2(glyphs)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">' + body + title + '</svg>')


def subpath_count(svg):
    n = sum(d.count("M") for d in re.findall(r'\bd="([^"]*)"', svg))
    n += len(re.findall(r"<(circle|rect|ellipse|polygon)\b", svg))
    return n


if __name__ == "__main__":
    glyphs = title_glyphs()
    tiers = {1: scene(1), 2: scene(2, glyphs), 3: scene(3, glyphs)}
    for t, svg in tiers.items():
        with open(os.path.join(HERE, f"tier{t}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"tier{t}.svg subpaths={subpath_count(svg)} bytes={len(svg)}")
    assert "<text" not in tiers[2] and "<text" not in tiers[3]
    import xml.etree.ElementTree as ET
    for svg in tiers.values():
        ET.fromstring(svg)
        assert 'opacity="' not in svg and svg.count("linearGradient") == 2  # bokashi only
    print("ok")
