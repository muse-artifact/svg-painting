#!/usr/bin/env python3
"""Great Wave off Kanagawa (神奈川沖浪裏), tiers 1-3, painting-to-svg-method 16.2.0.

Feature table + technique plan: features.md (sec.1.4 lookup). Starting point
v14 parameters, re-measured against original.jpg (1100x759, canvas 380x262)
with a 10x10 grid overlay and pixel sampling:
  crest top y~27 x130-150; claw tips reach x~225; Fuji apex (238,172),
  base y~197; boats: left bow (12,138)->stern (105,182), middle bow
  (212,190)->stern (338,142) crew at stern, front bow (152,205)->stern
  (300,238) crew at stern; foreground hump peak (128,158); bokashi top
  edge y~92 darkening to near-black behind Fuji; title cartouche
  x23-36, y16-84, signature left of it y50-95.
Techniques from lookup: flat faces -> low-contrast flat field (tier3,
grain invisible: pen ~1, high coverage, lightness within ~+/-1%);
wave body along-shape -> band interpolation around curl centre;
claw foam / spray / speckle -> pattern-fill generator (finger unit
defined tier1/2, tiled tier3); bokashi -> opaque gradient face (the
only gradient, a continuous colour-face transition).
Transparency judgement (guide 5.1): foam, spray and water sheen are
explicitly not transparent materials, and bokashi is a colour-face
transition (暈染), not a material with an occluded form showing
through -- so no opacity/translucent overlay anywhere; every overlay
is a solid colour pre-mixed against the face under it. Sharp edges -> clip,
broken claw tips -> random gaps. Text grading (sec.6): tier1 cartouche
blocks, tier2 glyph paths via usvg + traced signature, tier3 reuses
tier2 glyphs as fixed shapes.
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

# sampled from original.jpg (median of small patches), saturation nudged
# up slightly for age greying
C = dict(
    sky="#e1c7a1", cloud="#f4ecd8", foam="#f8f2e0", foam_blue="#a9c9de",
    foam_mid="#6f9cc0", wave_dark="#101a4e", wave_mid="#2e5a8f",
    wave_light="#6f9cc4", wave_pale="#bcd6e8", sea_dark="#16265c",
    fuji_snow="#efe8d2", fuji_dark="#1d3468",
    boat="#bd9a58", boat_dark="#6e562c", crew="#2c4a7c", ink="#26303c",
)

# --- measured shapes -------------------------------------------------------
WAVE_OUTER = ("M-5 120 C18 94 46 64 76 46 C100 32 126 25 147 29 "
              "C167 33 184 48 197 67 C182 60 166 61 157 71 "
              "C167 84 171 103 167 126 C162 150 149 168 131 178 "
              "C96 192 40 197 -5 198 Z")
WAVE_BODY = ("M26 156 C46 116 70 80 96 59 C112 46 131 43 144 53 "
             "C157 63 165 81 167 100 C158 91 148 91 141 99 "
             "C150 114 150 133 141 150 C131 168 111 180 86 184 "
             "L14 192 Z")
CURL = (148, 104)
FG_HUMP = ("M-5 216 C24 196 62 176 96 164 C112 158 124 154 134 160 "
           "C158 176 184 204 204 230 L216 262 L-5 262 Z")
RIGHT_SLOPE = ("M380 104 C354 138 326 166 296 188 C268 208 238 218 206 220 "
               "C250 234 314 232 380 206 Z")
SEA_BASE = ("M0 204 C70 194 150 198 214 200 C290 202 340 200 380 196 "
            "L380 262 L0 262 Z")
SKY_CLIP = ("M0 0 L380 0 L380 100 C322 90 258 90 220 86 C202 60 180 36 150 27 "
            "C116 18 80 34 50 66 C30 88 14 106 0 116 Z")
BOKASHI = ("M110 96 C180 84 280 82 380 92 L380 218 "
           "C300 224 200 220 140 206 C118 172 110 134 110 96 Z")
FOAM_HEAD = ("M100 50 C120 35 143 33 158 44 C177 54 194 69 207 86 "
             "C217 99 223 110 218 118 C206 113 198 105 190 109 "
             "C182 117 172 117 166 109 C156 92 147 75 134 63 "
             "C122 53 110 53 100 50 Z")


class RNG:
    def __init__(self, seed=20261219):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


def _mix(hex1, hex2, t):
    a = [int(hex1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# --- pattern-fill generator: claw finger unit ------------------------------
def finger(x, y, ang, length, wid, fill=None, stroke=None):
    """One foam finger: thick hooked stroke from base (x,y) toward ang,
    tip drooping sideways like the print's claw tips."""
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    tx = x + dx * length + px * length * 0.45
    ty = y + dy * length + py * length * 0.45
    cx, cy = x + dx * length * 0.72, y + dy * length * 0.72
    return (f'<path d="M{x:.1f} {y:.1f} Q{cx:.1f} {cy:.1f} {tx:.1f} {ty:.1f}" '
            f'fill="none" stroke="{fill or C["foam"]}" stroke-width="{wid:.1f}" '
            f'stroke-linecap="round"/>')


def claw_cluster(x, y, scale, ang, rng, detail=True):
    """Unit: 3-4 fingers fanning from a base, blue shadow fingers under."""
    out = []
    n = 4 if detail else 3
    for j in range(n):
        a = ang + (j - (n - 1) / 2) * 0.37 + (rng() - 0.5) * 0.24
        ln = scale * (0.72 + rng() * 0.68)
        bx = x + (j - (n - 1) / 2) * scale * 0.34
        by = y + abs(j - (n - 1) / 2) * scale * 0.14
        if detail:
            out.append(finger(bx + 1.0, by + 1.4, a, ln * 0.94, scale * 0.36,
                              fill=C["foam_mid"]))
        fill = C["foam"] if j % 2 == 0 else _mix(C["foam"], C["foam_blue"], 0.45)
        out.append(finger(bx, by, a, ln, scale * 0.27, fill=fill))
    return "".join(out)


def tile_along(points, spacing, scale, ang_fn, rng, detail=True, jitter=2.5):
    out, carry = [], 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        t = spacing - carry
        while t < seg:
            u = t / seg
            x, y = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
            if rng() > 0.12:  # random gap, broken edge
                out.append(claw_cluster(x + (rng() - 0.5) * jitter,
                                        y + (rng() - 0.5) * jitter,
                                        scale * (0.7 + rng() * 0.6),
                                        ang_fn(x, y), rng, detail))
            t += spacing * (0.8 + rng() * 0.45)
        carry = seg - (t - spacing)
    return "".join(out)


def tile_region(poly, spacing, scale, ang_fn, rng, accept=None, detail=True):
    xs = [p[0] for p in poly]; ys = [p[1] for poly in [poly] for p in poly]
    out, row = [], 0
    y = min(ys) + spacing / 2
    while y < max(ys):
        x = min(xs) + spacing / 2 + (spacing / 2 if row % 2 else 0)
        while x < max(xs):
            jx, jy = x + (rng() - 0.5) * spacing * 1.1, y + (rng() - 0.5) * spacing
            if in_poly(jx, jy, poly) and rng() > 0.15 \
                    and (accept is None or rng() < accept(jx, jy)):
                out.append(claw_cluster(jx, jy, scale * (0.7 + rng() * 0.6),
                                        ang_fn(jx, jy), rng, detail))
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
    # solid sky face; bokashi is the sole gradient: opaque continuous
    # colour-face transition, sky colour down to near-black, no stop-opacity
    return ('<defs>'
            '<linearGradient id="bokashi" gradientUnits="userSpaceOnUse" x1="0" y1="86" x2="0" y2="214">'
            f'<stop offset="0" stop-color="{C["sky"]}"/>'
            '<stop offset="0.3" stop-color="#a49d8d"/>'
            '<stop offset="0.6" stop-color="#6e6a60"/>'
            '<stop offset="0.85" stop-color="#3c3a34"/>'
            '<stop offset="1" stop-color="#2b2a26"/>'
            '</linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="{C["sky"]}"/>'
            f'<path d="{BOKASHI}" fill="url(#bokashi)"/>')


def clouds():
    # big pale cloud right of the crest, plus a wisp left behind the wave
    return (f'<path d="M206 74 C214 60 232 54 246 48 C252 36 264 28 274 31 '
            f'C282 35 284 44 294 48 C310 52 322 58 320 66 C310 74 292 72 '
            f'280 78 C258 86 232 86 218 80 C210 78 204 78 206 74 Z" '
            f'fill="{_mix(C["sky"], C["cloud"], 0.38)}"/>'
            f'<path d="M40 64 C54 51 74 49 88 55 C76 65 56 69 40 67 Z" '
            f'fill="{_mix(C["sky"], C["cloud"], 0.66)}"/>')


def fuji():
    # apex (238,172), base x214-264 y197: mostly snow, thin dark foot
    return (f'<path d="M204 200 C217 184 229 172 238 164 C247 172 259 185 272 200 Z" '
            f'fill="{C["fuji_dark"]}"/>'
            f'<path d="M208 197 C220 183 231 171 238 164 C245 171 256 184 268 197 '
            f'L259 190 L251 196 L244 189 L237 196 L229 190 L219 196 Z" fill="{C["fuji_snow"]}"/>'
            f'<path d="M238 164 C245 171 256 184 268 197 L259 190 L251 196 L244 189 Z" '
            f'fill="{_mix(C["fuji_snow"], C["foam_blue"], 0.45)}"/>'
            f'<path d="M204 200 C217 184 229 172 238 164 C247 172 259 185 272 200" '
            f'fill="none" stroke="{C["ink"]}" stroke-width="0.7"/>')


# --- sea, right slope, foreground ------------------------------------------
def sea_and_slopes(tier, field=""):
    detail = tier >= 2
    s = [f'<path d="{SEA_BASE}" fill="{C["wave_mid"]}"/>',
         f'<path d="M0 230 C110 216 260 220 380 206 L380 262 L0 262 Z" '
         f'fill="{C["sea_dark"]}"/>',
         f'<path d="{RIGHT_SLOPE}" fill="{C["foam"]}"/>', field]
    # sweeping diagonal bands over right slope / bottom-right
    bands = [(318, 182, 380, 152), (300, 202, 380, 176), (284, 222, 380, 200),
             (272, 242, 380, 224), (338, 164, 380, 138), (262, 256, 380, 240)]
    if not detail:
        bands = bands[::2]
    for i, (x1, y1, x2, y2) in enumerate(bands):
        col = [C["wave_mid"], C["wave_light"], C["sea_dark"],
               _mix(C["foam"], C["foam_blue"], 0.55)][i % 4]
        s.append(f'<path d="M{x1} {y1} C{x1+30} {y1-8} {x2-24} {y2+2} {x2} {y2} '
                 f'L{x2} {y2+9} C{x2-30} {y2+12} {x1+26} {y1+6} {x1+12} {y1+5} Z" '
                 f'fill="{col}"/>')
    s.append(f'<path d="M240 262 C302 251 350 247 380 249 L380 262 Z" '
             f'fill="{_mix(C["sea_dark"], C["wave_pale"], 0.82)}"/>')
    # dark crest band under the right slope's top edge
    s.append(f'<path d="M380 104 C354 138 326 166 296 188 L306 195 '
             f'C338 170 362 141 380 120 Z" fill="{C["wave_dark"]}"/>'
             f'<path d="M380 122 C358 150 334 174 308 194 L314 199 '
             f'C342 177 364 152 380 132 Z" fill="{C["wave_light"]}"/>')
    if detail:
        for i, (x1, y1, x2, y2) in enumerate(
                [(238, 248, 380, 236), (268, 232, 380, 218), (300, 254, 380, 248)]):
            col = [C["wave_pale"], C["wave_light"], C["foam_blue"]][i]
            s.append(f'<path d="M{x1} {y1} C{x1+40} {y1-6} {x2-40} {y2+2} {x2} {y2} '
                     f'L{x2} {y2+5} C{x2-44} {y2+7} {x1+36} {y1+3} {x1+10} {y1+3} Z" '
                     f'fill="{col}"/>')
        rng = RNG(31337)
        s.append(tile_region([(380, 108), (356, 140), (330, 166), (306, 188),
                              (320, 196), (348, 172), (372, 144), (380, 128)],
                             19 if tier == 2 else 14, 7,
                             lambda x, y: -2.4 + (rng() - 0.5) * 0.5, rng,
                             detail=(tier == 3)))
        s.append(tile_along([(372, 122), (348, 152), (324, 174), (302, 192)],
                            23 if tier == 2 else 11, 8,
                            lambda x, y: -2.4 + (rng() - 0.5) * 0.5, rng))
    return "".join(s)


def foreground(tier, field=""):
    detail = tier >= 2
    rng = RNG(2024)
    s = [f'<path d="{FG_HUMP}" fill="{C["foam"]}"/>']
    if detail:
        # pale-blue wash patches + sweeping bands down the hump's right slope
        for d in ["M40 200 C64 186 100 184 122 194 C100 206 62 210 40 200 Z",
                  "M104 224 C132 212 166 212 188 222 C164 234 126 236 104 224 Z",
                  "M126 192 C148 184 172 186 186 194 C168 202 142 202 126 192 Z"]:
            s.append(f'<path d="{d}" fill="{_mix(C["foam"], C["foam_blue"], 0.3)}"/>')
        bands = []
        for i, (x1, y1, x2, y2) in enumerate(
                [(150, 178, 238, 226), (138, 196, 230, 246), (166, 166, 256, 208),
                 (124, 216, 212, 260)]):
            col = [C["wave_mid"], C["wave_light"], C["sea_dark"], C["wave_mid"]][i % 4]
            bands.append(f'<path d="M{x1} {y1} C{x1+32} {y1+12} {x2-38} {y2-14} {x2} {y2} '
                         f'L{x2-12} {y2+6} C{x2-52} {y2-4} {x1+24} {y1+17} {x1-5} {y1+7} Z" '
                         f'fill="{col}"/>')
        s.append(f'<defs><clipPath id="fghump"><path d="{FG_HUMP}"/></clipPath></defs>'
                 f'<g clip-path="url(#fghump)">{"".join(bands)}</g>')
    # dark curls bottom-left
    dark_mass = "M-5 262 L-5 236 C12 218 42 211 66 221 C92 231 106 246 108 262 Z"
    s.append(f'<path d="{dark_mass}" fill="{C["wave_dark"]}"/>'
             f'<defs><clipPath id="fgcurl"><path d="{dark_mass}"/></clipPath></defs>')
    n = 5 if detail else 3
    for i in range(n):
        r = 13 + i * 11
        col = [C["wave_light"], C["foam_blue"], C["wave_mid"]][i % 3]
        pts = []
        for k in range(7):
            a = math.radians(195 + i * 14 + k * 22)
            pts.append(f"{48 + i * 4 + r * math.cos(a):.0f} {258 + r * 0.9 * math.sin(a):.0f}")
        s.append(f'<g clip-path="url(#fgcurl)"><path d="M{" L".join(pts)}" fill="none" '
                 f'stroke="{col}" stroke-width="{3 if detail else 4}" '
                 f'stroke-linecap="round"/></g>')
    s.append(field)
    if detail:
        s.append(tile_along([(26, 200), (66, 180), (100, 165), (128, 160),
                             (154, 174), (180, 198)],
                            17 if tier == 2 else 13, 10.5 if tier == 2 else 8.5,
                            lambda x, y: -0.9 + (rng() - 0.5) * 0.6, rng))
        s.append(tile_region([(28, 198), (108, 172), (168, 200), (190, 240),
                              (120, 254), (38, 246)],
                             20 if tier == 2 else 16, 9.5 if tier == 2 else 7.0,
                             lambda x, y: -0.6 + (rng() - 0.5) * 0.8, rng,
                             accept=lambda x, y: 0.5, detail=(tier == 3)))
        dots = []
        for _ in range(12 if tier == 2 else 70):
            x, y = rng() * 104, 220 + rng() * 40
            dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{0.7 + rng():.1f}" '
                        f'fill="{C["foam"]}"/>')
        s.append(f'<g clip-path="url(#fgcurl)">{"".join(dots)}</g>')
    return "".join(s)


# --- main wave -------------------------------------------------------------
def wave_bands(tier):
    """Band interpolation: arc bands around the curl centre, clipped to body.
    Strong value steps like the print: dark navy / mid blue / pale line."""
    detail = tier >= 2
    out = []
    cols = [C["wave_dark"], C["wave_mid"], C["wave_dark"], C["wave_mid"],
            C["wave_dark"], C["wave_light"], C["wave_dark"], C["wave_mid"]]
    radii = range(12, 128, 6) if detail else range(16, 124, 16)
    for i, r in enumerate(radii):
        pts = []
        for k in range(15):
            a = math.radians(128 + k * 15)
            pts.append(f"{CURL[0] + r * math.cos(a):.0f} {CURL[1] + r * 0.94 * math.sin(a):.0f}")
        out.append(f'<path d="M{" L".join(pts)}" fill="none" '
                   f'stroke="{cols[i % len(cols)]}" stroke-width="{5.6 if detail else 15}" '
                   f'stroke-linecap="round"/>')
        if detail and i % 2 == 1:  # pale line at band boundary
            pts2 = []
            for k in range(15):
                a = math.radians(128 + k * 15)
                rr = r + 3.4
                pts2.append(f"{CURL[0] + rr * math.cos(a):.0f} {CURL[1] + rr * 0.94 * math.sin(a):.0f}")
            out.append(f'<path d="M{" L".join(pts2)}" fill="none" stroke="{C["wave_pale"]}" '
                       f'stroke-width="1.2" stroke-linecap="round"/>')
    return "".join(out)


def wave(tier, field=""):
    detail = tier >= 2
    rng = RNG(4242)
    s = [f'<path d="{WAVE_OUTER}" fill="{C["foam"]}"/>',
         f'<path d="M6 122 C36 90 66 60 98 42" fill="none" stroke="{_mix(C["foam"], C["foam_blue"], 0.5)}" '
         f'stroke-width="7" stroke-linecap="round"/>',
         f'<path d="M20 132 C48 100 76 72 104 54" fill="none" stroke="{_mix(C["foam"], C["foam_blue"], 0.6)}" '
         f'stroke-width="3.5" stroke-linecap="round"/>',
         f'<path d="{FOAM_HEAD}" fill="{_mix(C["foam"], C["foam_blue"], 0.3)}"/>',
         f'<path d="{WAVE_BODY}" fill="{C["wave_dark"]}"/>',
         f'<defs><clipPath id="wavebody"><path d="{WAVE_BODY}"/></clipPath></defs>',
         f'<g clip-path="url(#wavebody)">{wave_bands(tier)}</g>', field]
    if detail:
        dots = []
        for r in range(22, 122, 9):
            steps = 7 if tier == 2 else 52
            for k in range(steps):
                if rng() < 0.35:
                    continue
                a = math.radians(134 + rng() * 200)
                x = CURL[0] + r * math.cos(a); y = CURL[1] + r * 0.94 * math.sin(a)
                dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{0.8 + rng() * 1.0:.1f}" '
                            f'fill="{C["foam"]}"/>')
        s.append(f'<g clip-path="url(#wavebody)">{"".join(dots)}</g>')
        stripes = []
        for i, (x1, y1, x2, y2) in enumerate(
                [(152, 72, 118, 170), (138, 60, 94, 173)]):
            col = [C["wave_mid"], C["wave_light"]][i]
            stripes.append(f'<path d="M{x1} {y1} C{x1+8} {y1+34} {x2+22} {y2-38} {x2} {y2}" '
                           f'fill="none" stroke="{col}" stroke-width="2.4" '
                           f'stroke-linecap="round"/>')
        s.append(f'<g clip-path="url(#wavebody)">{"".join(stripes)}</g>')
        # foam lace over the left slope of the body
        s.append(tile_region([(8, 150), (36, 108), (68, 76), (100, 58),
                              (126, 84), (106, 126), (70, 158), (28, 170)],
                             16 if tier == 2 else 13, 10 if tier == 2 else 8,
                             lambda x, y: -0.7 + (rng() - 0.5) * 0.7, rng,
                             accept=lambda x, y: 0.9, detail=(tier == 3)))
        # claw fingers filling the foam head, tips pointing right/down
        s.append(tile_region([(98, 48), (130, 35), (156, 44), (184, 60),
                              (208, 82), (226, 106), (210, 117), (190, 107),
                              (174, 117), (160, 100), (144, 72), (120, 55)],
                             14 if tier == 2 else 12, 11 if tier == 2 else 9,
                             lambda x, y: 0.55 + (rng() - 0.5) * 0.7, rng,
                             detail=(tier == 3)))
    if detail:  # claws along the inner curl edge
        s.append(tile_along([(170, 94), (162, 124), (146, 154), (126, 175)],
                            23 if tier == 2 else 12, 9,
                            lambda x, y: 0.9 + (rng() - 0.5) * 0.5, rng))
    crest = [(26, 110), (44, 86), (66, 64), (92, 47), (118, 38), (141, 39),
             (161, 50), (179, 66), (195, 83), (210, 98), (223, 110)]
    s.append(tile_along(crest, 27 if tier == 1 else (21 if tier == 2 else 10),
                        11 if detail else 10,
                        lambda x, y: (0.8 if x > 160 else (0.1 if x > 105 else -0.85)) + (rng() - 0.5) * 0.4,
                        rng, detail=detail))
    return "".join(s)


# --- boats -----------------------------------------------------------------
def boat(x, y, length, angle, crew_n, detail, crew_at="end"):
    hull = (f'<path d="M-9 -13 Q{length*0.5:.0f} 7 {length} -16 Q{length-4} -4 {length-12} 2 '
            f'Q{length*0.5:.0f} 17 -2 7 Q-7 -2 -9 -13 Z" fill="{C["boat"]}" '
            f'stroke="{C["boat_dark"]}" stroke-width="0.8"/>'
            f'<path d="M-6 -10 Q{length*0.5:.0f} 6 {length-3} -13 L{length-9} -7 '
            f'Q{length*0.5:.0f} 8 -2 -4 Z" fill="{_mix(C["boat"], C["boat_dark"], 0.45)}"/>'
            f'<path d="M-1 -6 Q{length*0.5:.0f} 5 {length-9} -10" fill="none" '
            f'stroke="{C["boat_dark"]}" stroke-width="1.4"/>'
            f'<path d="M2 0 Q{length*0.5:.0f} 9 {length-14} -1" fill="none" '
            f'stroke="{_mix(C["boat"], C["boat_dark"], 0.55)}" stroke-width="0.9"/>'
            f'<path d="M5 3 Q{length*0.5:.0f} 11 {length-17} 2" fill="none" '
            f'stroke="{_mix(C["boat"], C["boat_dark"], 0.7)}" stroke-width="1.1"/>')
    if detail:
        ticks = []
        for i in range(8):
            tx = 12 + i * (length - 30) / 7
            ticks.append(f'<path d="M{tx:.0f} -1 l2 6" stroke="{_mix(C["boat"], C["boat_dark"], 0.65)}" '
                         f'stroke-width="0.8"/>')
        hull += "".join(ticks)
    crew = ""
    if detail:
        dots = []
        for i in range(crew_n):
            cx = (length - 52 + i * 5.8) if crew_at == "end" else (14 + i * 5.4)
            cy = -1.2 - abs(cx - length / 2) / length * 6
            dots.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="3.5" ry="3.9" fill="{C["crew"]}"/>'
                        f'<circle cx="{cx:.0f}" cy="{cy-4.3:.0f}" r="2.1" fill="{C["foam"]}"/>')
        crew = "".join(dots)
    return f'<g transform="translate({x} {y}) rotate({angle})">{hull}{crew}</g>'


def boats(tier, which):
    detail = tier >= 2
    if which == "back":
        # middle boat: bow (212,190) up to stern (338,142), crew at stern
        return boat(218, 198, 118, -17, 7, detail)
    return (boat(10, 140, 90, 26, 8, detail)   # left boat
            + boat(158, 216, 138, 5, 7, detail))                # front boat


def spray(tier):
    """Foam dots in the hollow, density falls off from the claws."""
    rng = RNG(777)
    n = {1: 5, 2: 26, 3: 240}[tier]
    dots, placed = [], 0
    while placed < n:
        x, y = 160 + rng() * 125, 70 + rng() * 122
        d = math.hypot(x - 208, y - 100)
        if rng() > max(0.1, 1.15 - d / 125):
            continue
        r = 0.5 + rng() * (1.25 if d < 55 else 0.75)
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{C["foam"]}"/>')
        placed += 1
    return "".join(dots)


# --- title: tier1 blocks / tier2-3 glyph paths -----------------------------
def title_tier1():
    s = [f'<rect x="22" y="16" width="15" height="68" fill="{C["cloud"]}" '
         f'stroke="{C["ink"]}" stroke-width="0.8"/>']
    for i, wdt in enumerate([4.2, 3.6, 4.5, 3.3, 4.0, 3.8]):
        s.append(f'<rect x="24.6" y="{19 + i * 8.6:.0f}" width="{wdt}" height="5.4" '
                 f'fill="{_mix(C["cloud"], C["ink"], 0.82)}"/>')
    for i in range(6):
        s.append(f'<rect x="31" y="{50 + i * 5.4:.0f}" width="3" height="3.6" '
                 f'fill="{_mix(C["cloud"], C["ink"], 0.75)}"/>')
    s.append(f'<path d="M13 54 q3 4 0 8 M11 68 q4 -2 5 2 M14 76 q-2 6 1 10" fill="none" '
             f'stroke="{C["ink"]}" stroke-width="1.2" stroke-linecap="round"/>')
    return "".join(s)


def title_text_source():
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'width="{W}" height="{H}">']
    for i, ch in enumerate("冨嶽三十六景"):
        s.append(f'<text x="24.2" y="{25.4 + i * 8.6:.1f}" font-size="6.6" '
                 f'font-family="{FONT_FAMILY}" fill="{C["ink"]}">{ch}</text>')
    for i, ch in enumerate("神奈川沖浪裏"):
        s.append(f'<text x="30.9" y="{55.4 + i * 5.4:.1f}" font-size="4.4" '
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
    return (f'<rect x="22" y="16" width="15" height="68" fill="{C["cloud"]}" '
            f'stroke="{C["ink"]}" stroke-width="0.8"/>'
            + glyphs
            + f'<path d="M13 52 q2.5 3.5 0 7 M11 58 q4 -1.5 5 1.5 M14 64 q-2.5 5 0.5 9 '
              f'M11 75 q5 -2.5 6 2 M13 82 q3.5 1.5 5 -1.5 M12 89 q2.5 2.5 4.5 0 '
              f'M10 55 q3 1 4 4 M15 70 q-4 2 -3 6 M10 80 q4 0 5 3" fill="none" '
              f'stroke="{C["ink"]}" stroke-width="1.1" stroke-linecap="round"/>')


# --- tier3 low-contrast flat field (sec.5.4, grain invisible) --------------
def shift_lightness(hexcol, dl):
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, min(1, max(0, l + dl)), s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


SKY_POLY = [(0, 0), (380, 0), (380, 100), (322, 90), (258, 90), (220, 86),
            (202, 60), (180, 36), (150, 27), (116, 18), (80, 34), (50, 66),
            (30, 88), (14, 106), (0, 116)]
WAVE_POLY = [(26, 156), (46, 116), (70, 80), (96, 59), (112, 46), (144, 53),
             (167, 100), (141, 99), (141, 150), (111, 180), (86, 184), (14, 192)]
FOAM_POLYS = [[(-5, 120), (18, 94), (46, 64), (76, 46), (100, 32), (147, 29),
               (197, 67), (157, 71), (144, 53), (112, 46), (96, 59), (70, 80),
               (46, 116), (26, 156), (14, 192), (-5, 198)],
              [(6, 208), (40, 188), (80, 172), (110, 164), (143, 170),
               (176, 198), (196, 224), (150, 216), (90, 218), (30, 222)],
              [(380, 130), (354, 160), (322, 186), (294, 202), (328, 210),
               (380, 196)]]
SEA_POLYS = [[(216, 234), (300, 224), (380, 210), (380, 262), (230, 262)],
             [(272, 242), (380, 224), (380, 262), (302, 262)]]
BOKASHI_POLY = [(150, 104), (220, 90), (316, 90), (380, 100),
                (380, 205), (300, 212), (210, 204), (168, 168)]


def _bokashi_base(x, y):
    stops = [(0.0, C["sky"]), (0.3, "#a49d8d"),
             (0.6, "#6e6a60"), (0.85, "#3c3a34"), (1.0, "#2b2a26")]
    t = min(1.0, max(0.0, (y - 86) / 128))
    for (t1, c1), (t2, c2) in zip(stops, stops[1:]):
        if t <= t2:
            return _mix(c1, c2, (t - t1) / (t2 - t1))
    return "#2b2a26"


def flat_field(only=None):
    """Low-contrast flat field: solid strokes pen ~1 (grain invisible),
    lightness within ~+/-1% of the face colour, direction per face."""
    groups = {}

    def add(rng, x, y, ang, length, base, dl_scale):
        dl = (rng() * 2 - 1) * 0.011 * dl_scale
        col = shift_lightness(base, dl)
        wdt = 1.0 if rng() < 0.65 else 1.4
        x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
        mx, my = (x + x2) / 2, (y + y2) / 2 + (rng() - 0.5) * 1.4
        d = f"M{x:.1f} {y:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"
        groups.setdefault((col, wdt), []).append(d)

    def fill(rng, polys, base, dirfn, count, dl_scale):
        placed, guard = 0, 0
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        while placed < count and guard < count * 30:
            guard += 1
            x = min(xs) + rng() * (max(xs) - min(xs))
            y = min(ys) + rng() * (max(ys) - min(ys))
            if not any(in_poly(x, y, poly) for poly in polys):
                continue
            add(rng, x, y, dirfn(rng, x, y), 4 + rng() * 5,
                base(x, y) if callable(base) else base, dl_scale)
            placed += 1

    regions = [
        ("sky", SKY_CLIP, [SKY_POLY], lambda x, y: C["sky"],
         lambda rng, x, y: (rng() - 0.5) * 0.08, 560, 0.5),
        ("bokashi", BOKASHI, [BOKASHI_POLY], _bokashi_base,
         lambda rng, x, y: (rng() - 0.5) * 0.08, 260, 0.5),
        ("wave", WAVE_BODY, [WAVE_POLY], C["wave_dark"],
         lambda rng, x, y: math.atan2(y - CURL[1], x - CURL[0]) + math.pi / 2, 640, 0.45),
        ("foam_wave", WAVE_OUTER, FOAM_POLYS[:1], C["foam"],
         lambda rng, x, y: -0.5 + (rng() - 0.5) * 0.3, 210, 0.5),
        ("foam_fg", FG_HUMP, FOAM_POLYS[1:2], C["foam"],
         lambda rng, x, y: -0.5 + (rng() - 0.5) * 0.3, 190, 0.5),
        ("foam_right", RIGHT_SLOPE, FOAM_POLYS[2:], C["foam"],
         lambda rng, x, y: -0.5 + (rng() - 0.5) * 0.3, 110, 0.5),
        ("sea", SEA_BASE, SEA_POLYS, C["sea_dark"],
         lambda rng, x, y: -0.22 + (rng() - 0.5) * 0.16, 740, 0.45),
    ]
    out = []
    for idx, (clip_id, clip_d, polys, base, dirfn, count, dl_scale) in enumerate(regions):
        if only is not None and clip_id not in only:
            continue
        rng = RNG(20261219 + idx * 7919)
        before = {k: len(v) for k, v in groups.items()}
        fill(rng, polys, base, dirfn, count, dl_scale)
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
    # tier3 flat field layered per face: right after its own face, under
    # claws / boats / fixed shapes, so solid strokes never sit on a
    # neighbouring face
    f = (lambda names: flat_field(names)) if tier == 3 else (lambda names: "")
    body = (sky() + f({"sky", "bokashi"}) + clouds()
            + sea_and_slopes(tier, f({"sea", "foam_right"})) + fuji()
            + boats(tier, "back")
            + wave(tier, f({"wave", "foam_wave"}))
            + foreground(tier, f({"foam_fg"}))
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
        with open(os.path.join(HERE, f"tier{t}.svg"), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"tier{t}.svg subpaths={subpath_count(svg)} bytes={len(svg)}")
    assert "<text" not in tiers[2] and "<text" not in tiers[3]
    import xml.etree.ElementTree as ET
    for svg in tiers.values():
        ET.fromstring(svg)
        assert 'opacity="' not in svg and svg.count("linearGradient") == 2  # bokashi only
        assert "<script" not in svg and "var(" not in svg
    print("ok")
