#!/usr/bin/env python3
"""Great Wave off Kanagawa (神奈川沖浪裏), tiers 1-3, painting-to-svg-method v12.

Source image: gallery-split/multifile/assets/great-wave/original.jpg (1100x759).
Canvas 380x262 (H = round(380*759/1100)). Coordinates measured on a 0.1 grid
overlay of that image, fractions x 380 / 262:
  cartouche x17-34 y18-88; wave crest top y~30, foam claws reach x~235;
  Fuji apex (241,170) in the original, drawn slightly larger (apex y166,
  base x208-274) so it reads at this canvas size; boats: left diagonal,
  middle-right rising, front long; crew 7+8+7 = 22.
Sky sampled from the original: #ead0ad at top -> warm cream, not grey;
the dark bokashi band low on the right is kept warm-grey.

Text grading (v12 sec.6): tier1 title = cartouche + column colour blocks /
simplified strokes, no glyph paths. Tier2 title = <text> with explicit
font-family in src-title.svg, converted to path by usvg (text segment only,
merged back). Tier3 reuses the tier2 glyph shapes as fixed shapes.
Tier3 colour faces use the v12 low-contrast flat field: stroke lightness
within +/-3% of the face colour, opacity ~0.35, direction following the face.
"""
import colorsys
import math
import os
import re
import subprocess
import sys

W, H = 380, 262
HERE = os.path.dirname(os.path.abspath(__file__))
USVG = os.path.expanduser("~/workspace/tools/resvg-0.51.0/usvg")
FONT_FILE = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
FONT_FAMILY = "Noto Serif CJK JP"

C = dict(
    sky_top="#f2d8ae", sky="#ecd0a6", sky_low="#e4c89e",
    cloud="#f7efdb", foam="#f8f2e2", foam_blue="#a8c8de", foam_mid="#6f9cc0",
    wave_dark="#122e63", wave_mid="#2a5288", wave_light="#5d87b0",
    wave_pale="#9dbfd8", sea_dark="#173a6e",
    fuji_snow="#f8f2e2", fuji_dark="#1d3d6e",
    boat="#d3af6d", boat_dark="#8a6f42", crew="#2c4a7c", ink="#26303c",
)

# --- measured shapes -------------------------------------------------------
WAVE_OUTER = ("M-5 122 C25 90 55 58 88 40 C112 27 136 24 152 34 "
              "C170 45 184 64 192 84 C180 74 166 72 158 80 "
              "C170 92 174 110 168 130 C161 152 146 170 126 180 "
              "C90 192 40 196 -5 198 Z")
WAVE_BODY = ("M18 138 C45 105 72 72 98 54 C116 42 134 42 146 54 "
             "C158 66 166 82 168 98 C158 90 148 90 142 98 "
             "C150 112 150 130 142 146 C132 164 114 176 92 180 L8 188 Z")
CURL = (148, 102)          # centre the wave stripes wrap around
FG_HUMP = ("M-5 212 C30 192 70 174 102 161 C118 155 131 155 143 165 "
           "C166 184 186 206 206 229 L216 262 L-5 262 Z")
RIGHT_SLOPE = ("M380 104 C352 140 324 168 294 190 C266 210 236 220 204 221 "
               "C248 234 312 232 380 208 Z")
SEA_BASE = ("M0 202 C70 192 150 198 220 206 C290 214 340 210 380 200 "
            "L380 262 L0 262 Z")
SKY_CLIP = ("M0 0 L380 0 L380 122 C320 108 255 108 218 96 C200 66 178 38 150 28 "
            "C118 18 82 34 52 66 C32 88 14 106 0 116 Z")
BOKASHI = ("M150 118 C205 100 265 104 320 96 C345 92 365 96 380 104 "
           "L380 208 C320 218 250 214 205 204 C175 178 158 148 150 118 Z")


class RNG:
    def __init__(self, seed=20261219):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


# --- sky / background ------------------------------------------------------
def sky(detail):
    s = ['<defs>'
         '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{C["sky_top"]}"/>'
         f'<stop offset="0.45" stop-color="{C["sky"]}"/>'
         f'<stop offset="1" stop-color="{C["sky_low"]}"/>'
         '</linearGradient>'
         '<linearGradient id="bokashi" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#a99f8d" stop-opacity="0"/>'
         '<stop offset="0.35" stop-color="#7a7264" stop-opacity="0.5"/><stop offset="0.7" stop-color="#4a463f" stop-opacity="0.88"/>'
         '<stop offset="1" stop-color="#3e3b35" stop-opacity="0.96"/>'
         '</linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
         # pale cloud mass centre-right + small cloud left (original)
         f'<path d="M262 52 C272 40 286 36 292 27 C300 38 314 40 326 44 '
         f'C338 48 344 55 339 62 C327 67 313 65 303 72 C290 80 275 77 266 67 '
         f'C261 60 259 56 262 52 Z" fill="{C["cloud"]}" opacity="0.72"/>',
         f'<path d="M38 62 C52 50 72 48 86 54 C74 64 54 68 38 66 Z" '
         f'fill="{C["cloud"]}" opacity="0.75"/>',
         f'<path d="{BOKASHI}" fill="url(#bokashi)"/>']
    return "".join(s)


def fuji():
    # apex (241,154), base x200-282 y198: larger than the old tier's reading
    return (f'<path d="M200 198 C218 176 232 162 241 154 C250 162 266 178 282 198 Z" '
            f'fill="{C["fuji_snow"]}"/>'
            f'<path d="M216 196 L224 186 L230 192 L236 184 L242 191 L248 185 '
            f'L254 192 L260 187 L268 196 Z" fill="{C["fuji_dark"]}"/>'
            f'<path d="M200 198 C218 176 232 162 241 154 C250 162 266 178 282 198" '
            f'fill="none" stroke="{C["ink"]}" stroke-width="0.9"/>')


def sea_and_slopes(detail):
    s = [f'<path d="{SEA_BASE}" fill="{C["wave_mid"]}"/>',
         f'<path d="M0 228 C110 214 260 218 380 204 L380 262 L0 262 Z" '
         f'fill="{C["sea_dark"]}"/>',
         f'<path d="{RIGHT_SLOPE}" fill="{C["foam"]}"/>']
    # diagonal blue stripe bands over the right slope / bottom-right
    bands = [(300, 196, 380, 168), (282, 216, 380, 192), (268, 238, 380, 218),
             (322, 176, 380, 150), (292, 252, 380, 240)]
    if not detail:
        bands = bands[::2]
    for i, (x1, y1, x2, y2) in enumerate(bands):
        col = [C["wave_mid"], C["wave_light"], C["wave_dark"], C["foam_blue"]][i % 4]
        s.append(f'<path d="M{x1} {y1} C{x1+30} {y1-8} {x2-24} {y2+4} {x2} {y2} '
                 f'L{x2} {y2+13} C{x2-30} {y2+16} {x1+26} {y1+10} {x1+8} {y1+12} Z" '
                 f'fill="{col}"/>')
    # foreground centre hump (white) in front of the main wave's foot
    s.append(f'<path d="{FG_HUMP}" fill="{C["foam"]}"/>')
    # blue curls bottom-left over the hump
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
    if detail:
        # foam scallops along the hump crest + light-blue wash patches
        rng2 = RNG(99)
        for x, y in [(96, 170), (122, 162), (150, 174), (176, 194), (70, 184),
                     (92, 202), (132, 216), (58, 214), (162, 206)]:
            s.append(claw(x, y, 8, 0.7, rng2, detail))
    return "".join(s)


# --- main wave -------------------------------------------------------------
def wave_stripes(detail):
    n = 10 if detail else 5
    out = []
    for i in range(n):
        r = 24 + i * (94 / n)
        col = [C["wave_light"], C["wave_pale"], C["wave_mid"], C["foam"]][i % 4]
        wdt = 2.0 if i % 4 == 3 else (4.2 if detail else 5.0)
        pts = []
        for k in range(13):
            a = math.radians(138 + k * 17)   # lower-left, up the left, over the curl
            pts.append(f"{CURL[0] + r * math.cos(a):.0f} {CURL[1] + r * 0.94 * math.sin(a):.0f}")
        out.append(f'<path d="M{" L".join(pts)}" fill="none" stroke="{col}" '
                   f'stroke-width="{wdt}" stroke-linecap="round"/>')
    return "".join(out)


def claw(cx, cy, scale, ang, rng, detail):
    """One foam claw: 3-4 hooked strokes fanning from (cx,cy)."""
    out = []
    hooks = 4 if detail else 3
    for j in range(hooks):
        a = ang + (j - hooks / 2) * 0.38 + (rng() - 0.5) * 0.2
        ln = scale * (0.55 + rng() * 0.35)
        ox, oy = cx + (j - hooks / 2) * scale * 0.22, cy + abs(j - hooks / 2) * scale * 0.1
        x1, y1 = ox + math.cos(a) * ln, oy + math.sin(a) * ln
        x2, y2 = x1 + math.cos(a + 1.5) * ln * 0.6, y1 + math.sin(a + 1.5) * ln * 0.6
        col = C["foam"] if j % 2 == 0 else C["foam_blue"]
        d = f'M{ox:.0f} {oy:.0f} Q{x1:.0f} {y1:.0f} {x2:.0f} {y2:.0f}'
        if detail:   # dark outline under the foam hook, as in the print
            out.append(f'<path d="{d}" fill="none" stroke="{C["wave_mid"]}" '
                       f'stroke-width="{3.4 * scale / 10:.1f}" stroke-linecap="round"/>')
            out.append(f'<path d="{d}" fill="none" stroke="{col}" '
                       f'stroke-width="{2.1 * scale / 10:.1f}" stroke-linecap="round"/>')
        else:
            out.append(f'<path d="{d}" fill="none" stroke="{C["foam_mid"]}" '
                       f'stroke-width="{2.4 * scale / 10:.1f}" stroke-linecap="round"/>')
    return "".join(out)


def wave(detail):
    rng = RNG(4242)
    s = [f'<path d="{WAVE_OUTER}" fill="{C["foam"]}"/>',
         f'<path d="M8 124 C38 90 68 60 100 42" fill="none" stroke="{C["foam_blue"]}" '
         f'stroke-width="7" stroke-linecap="round" opacity="0.45"/>',
         f'<path d="M22 132 C50 100 78 72 106 54" fill="none" stroke="{C["foam_blue"]}" '
         f'stroke-width="3.5" stroke-linecap="round" opacity="0.5"/>',
         # foam head mass reaching right (original claws reach x~235)
         f'<ellipse cx="186" cy="64" rx="26" ry="20" fill="#eef3ee"/>',
         f'<ellipse cx="208" cy="80" rx="20" ry="15" fill="#eef3ee"/>',
         f'<path d="{WAVE_BODY}" fill="{C["wave_dark"]}"/>',
         f'<defs><clipPath id="wavebody"><path d="{WAVE_BODY}"/></clipPath></defs>',
         f'<g clip-path="url(#wavebody)">{wave_stripes(detail)}</g>']
    if detail:
        # white speckle inside the dark body (original print dots)
        dots = []
        for _ in range(70):
            x, y = 24 + rng() * 138, 52 + rng() * 124
            dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{0.7 + rng() * 1.1:.1f}" '
                        f'fill="{C["foam"]}" opacity="0.9"/>')
        s.append(f'<g clip-path="url(#wavebody)">{"".join(dots)}</g>')
        # foam patches on the left slope
        for x, y, r in [(36, 122, 8), (64, 108, 9), (94, 118, 8), (52, 144, 7),
                        (120, 100, 7), (82, 138, 7), (108, 84, 6), (44, 96, 6)]:
            s.append(claw(x, y, r + 4, -0.4, rng, detail))
    # claw foam along the crest, denser and further right than the old version
    crest = [(96, 40), (118, 32), (140, 34), (158, 44), (174, 58), (188, 74),
             (200, 90), (214, 78), (226, 92), (206, 104), (222, 108), (64, 62),
             (42, 84), (26, 106)]
    if not detail:
        crest = crest[::2]
    for i, (x, y) in enumerate(crest):
        ang = 0.5 + i * 0.14 if x > 150 else -0.5
        s.append(claw(x, y, 12 if detail else 10, ang, rng, detail))
    if detail:
        for _ in range(16):   # extra small claws filling the foam head
            x, y = 168 + rng() * 62, 48 + rng() * 62
            s.append(claw(x, y, 8, 0.4 + rng() * 0.9, rng, detail))
    return "".join(s)


# --- boats -----------------------------------------------------------------
def boat(x, y, length, angle, crew_n, detail):
    hull = (f'<path d="M-4 -4 Q{length*0.5:.0f} 12 {length} -8 L{length-12} 7 '
            f'Q{length*0.5:.0f} 24 8 13 Z" fill="{C["boat"]}"/>'
            f'<path d="M4 1 Q{length*0.5:.0f} 11 {length-8} -3" fill="none" '
            f'stroke="{C["boat_dark"]}" stroke-width="2"/>')
    crew = ""
    if detail:
        dots = []
        for i in range(crew_n):
            cx = length - 48 + i * 5.6 if length > 100 else 28 + i * 5.4
            cy = 4 - abs(cx - length / 2) / length * 8
            dots.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="4.2" fill="{C["crew"]}"/>'
                        f'<circle cx="{cx:.0f}" cy="{cy-4.4:.0f}" r="2.0" fill="{C["foam"]}"/>')
        crew = "".join(dots)
    return f'<g transform="translate({x} {y}) rotate({angle})">{hull}{crew}</g>'


def boats(detail):
    return (boat(12, 134, 88, 27, 7, detail)      # left, under the wave
            + boat(202, 194, 140, -17, 8, detail)  # middle-right, rising
            + boat(146, 216, 158, 4, 7, detail))   # front long boat


def spray(detail, extra=0):
    """Foam spray in the hollow right of the crest: dense near the claws."""
    rng = RNG(777)
    n = (170 if detail else 16) + extra
    dots, placed = [], 0
    while placed < n:
        x, y = 162 + rng() * 118, 72 + rng() * 118
        d = math.hypot(x - 196, y - 92)
        if rng() > max(0.12, 1.15 - d / 130):
            continue
        r = 0.7 + rng() * (2.0 if d < 55 else 1.3)
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{C["foam"]}"/>')
        placed += 1
    return "".join(dots)


# --- title: tier1 blocks / tier2-3 glyph paths -----------------------------
def title_tier1():
    """v12 sec.6 tier1: cartouche + column colour blocks / simplified strokes.
    No glyph paths."""
    s = [f'<rect x="17" y="18" width="17" height="70" fill="{C["cloud"]}" '
         f'stroke="{C["ink"]}" stroke-width="0.9"/>']
    widths = [5.2, 4.4, 5.6, 4.0, 5.0, 4.6]       # left column: 6 blocks
    for i, wdt in enumerate(widths):
        s.append(f'<rect x="19.4" y="{22 + i * 10.4:.0f}" width="{wdt}" height="6.4" '
                 f'fill="{C["ink"]}" opacity="0.82"/>')
    for i in range(6):                              # right column: 6 smaller blocks
        s.append(f'<rect x="27.6" y="{54 + i * 5.6:.0f}" width="3.6" height="3.8" '
                 f'fill="{C["ink"]}" opacity="0.75"/>')
    # signature as three simplified strokes
    s.append(f'<path d="M8 48 q4 5 0 10 M6 62 q5 -2 6 3 M9 70 q-3 7 1 12" fill="none" '
             f'stroke="{C["ink"]}" stroke-width="1.4" stroke-linecap="round"/>')
    return "".join(s)


def title_text_source():
    """Source SVG for the text segment only (sec.6.1): explicit font-family."""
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
    """Convert only the text segment with usvg, merge the paths back."""
    src = os.path.join(HERE, "src-title.svg")
    out = os.path.join(HERE, "src-title-paths.svg")
    with open(src, "w", encoding="utf-8") as f:
        f.write(title_text_source())
    subprocess.run([USVG, "--use-font-file", FONT_FILE, "--skip-system-fonts",
                    src, out], check=True)
    converted = open(out, encoding="utf-8").read()
    # usvg emits one sibling <g> per <text>; keep them all, drop the wrapper
    inner = re.sub(r"^\s*<svg[^>]*>|</svg>\s*$", "", converted)
    if "<path" not in inner:
        raise RuntimeError("usvg produced no glyph paths (font missing?)")
    return inner


def title_tier2(glyphs):
    return (f'<rect x="17" y="18" width="17" height="70" fill="{C["cloud"]}" '
            f'stroke="{C["ink"]}" stroke-width="0.9"/>'
            + glyphs
            # signature: content not legible as text -> traced strokes (sec.6.2)
            + f'<path d="M8 46 q3 4 0 8 M6 52 q5 -2 6 2 M9 58 q-3 6 1 10 '
              f'M6 70 q6 -3 7 3 M8 78 q4 2 6 -2 M7 86 q3 3 5 0" fill="none" '
              f'stroke="{C["ink"]}" stroke-width="1.3" stroke-linecap="round"/>')


# --- tier3 low-contrast flat field (v12 sec.5.4) ---------------------------
def shift_lightness(hexcol, dl):
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, min(1, max(0, l + dl)), s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def in_poly(x, y, poly):
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


# region: (clip id, clip path d, sampling polygons, base colour, direction fn, count)
SKY_POLY = [(0, 0), (380, 0), (380, 98), (320, 90), (255, 92), (218, 88),
            (200, 66), (178, 38), (150, 28), (118, 18), (82, 34), (52, 66),
            (32, 88), (14, 106), (0, 116)]
WAVE_POLY = [(18, 138), (45, 105), (72, 72), (98, 54), (116, 42), (146, 54),
             (168, 98), (142, 98), (142, 146), (114, 176), (92, 180), (8, 188)]
FOAM_POLYS = [[(-5, 122), (25, 90), (55, 58), (88, 40), (112, 27), (152, 34),
               (192, 84), (158, 80), (168, 130), (126, 180), (40, 196), (-5, 198)],
              [(-5, 212), (30, 192), (70, 174), (102, 161), (143, 165),
               (206, 229), (216, 262), (-5, 262)],
              [(380, 104), (352, 140), (324, 168), (294, 190), (266, 210),
               (204, 221), (248, 234), (380, 208)]]
SEA_POLYS = [[(216, 232), (300, 222), (380, 208), (380, 262), (230, 262)],
             [(268, 238), (380, 218), (380, 262), (300, 262)]]
BOKASHI_POLY = [(150, 118), (205, 100), (265, 104), (320, 96), (380, 104),
                (380, 208), (320, 218), (250, 214), (205, 204), (175, 178)]



def _mix(hex1, hex2, t):
    a = [int(hex1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _bokashi_base(x, y):
    """Local colour of the bokashi gradient (alpha over sky_low) at height y."""
    stops = [(0.0, "#a99f8d", 0.0), (0.35, "#7a7264", 0.5),
             (0.7, "#4a463f", 0.88), (1.0, "#3e3b35", 0.96)]
    t = min(1.0, max(0.0, (y - 96) / 122))
    for (t1, c1, a1), (t2, c2, a2) in zip(stops, stops[1:]):
        if t <= t2:
            u = (t - t1) / (t2 - t1)
            return _mix(C["sky_low"], _mix(c1, c2, u), a1 + (a2 - a1) * u)
    return "#3e3b35"


def flat_field():
    """Thousands of strokes, lightness within +/-3% of each face colour,
    opacity 0.35, direction following the face (sky horizontal, wave along
    the curl tangent, sea/slopes diagonal)."""
    rng = RNG(20261219)
    groups = {}

    def add(x, y, ang, length, base, dl_scale=1.0):
        dl = (rng() * 2 - 1) * 0.02 * dl_scale
        col = shift_lightness(base, dl)
        wdt = 1.2 if rng() < 0.6 else 1.7
        x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
        mx, my = (x + x2) / 2, (y + y2) / 2 + (rng() - 0.5) * 1.6
        d = f"M{x:.1f} {y:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"
        groups.setdefault((col, wdt), []).append(d)

    def fill(polys, base, dirfn, count, clip_id, clip_d, dl_scale=1.0):
        placed, guard = 0, 0
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        while placed < count and guard < count * 30:
            guard += 1
            x = min(xs) + rng() * (max(xs) - min(xs))
            y = min(ys) + rng() * (max(ys) - min(ys))
            if not any(in_poly(x, y, poly) for poly in polys):
                continue
            base_col = base(x, y) if callable(base) else base
            add(x, y, dirfn(x, y), 4 + rng() * 5, base_col, dl_scale)
            placed += 1
        return placed

    regions = [
        ("sky", SKY_CLIP, [SKY_POLY], lambda x, y: C["sky_top"] if y < 55 else C["sky"],
         lambda x, y: (rng() - 0.5) * 0.08, 650, 0.3),
        ("bokashi", BOKASHI, [BOKASHI_POLY],
         _bokashi_base,
         lambda x, y: (rng() - 0.5) * 0.08, 300, 0.35),
        ("wave", WAVE_BODY, [WAVE_POLY], C["wave_dark"],
         lambda x, y: math.atan2(y - CURL[1], x - CURL[0]) + math.pi / 2, 900, 0.45),
        ("foam", WAVE_OUTER + " " + FG_HUMP + " " + RIGHT_SLOPE, FOAM_POLYS,
         C["foam"], lambda x, y: -0.5 + (rng() - 0.5) * 0.3, 600, 0.25),
        ("sea", SEA_BASE, SEA_POLYS, C["sea_dark"],
         lambda x, y: -0.22 + (rng() - 0.5) * 0.16, 1050, 0.45),
    ]
    out = []
    for clip_id, clip_d, polys, base, dirfn, count, dl_scale in regions:
        before = {k: len(v) for k, v in groups.items()}
        fill(polys, base, dirfn, count, clip_id, clip_d, dl_scale)
        paths = []
        for (col, wdt), subs in groups.items():
            new = subs[before.get((col, wdt), 0):]
            if new:
                paths.append(f'<path d="{" ".join(new)}" fill="none" stroke="{col}" '
                             f'stroke-width="{wdt}" stroke-linecap="round" opacity="0.32"/>')
        out.append(f'<defs><clipPath id="field-{clip_id}"><path d="{clip_d}"/></clipPath></defs>'
                   f'<g clip-path="url(#field-{clip_id})">{"".join(paths)}</g>')
    return "".join(out)


# --- assembly --------------------------------------------------------------
def scene(detail, glyphs=None, tier3=False):
    back = sky(detail) + sea_and_slopes(detail) + fuji() + wave(detail)
    # boat1 sits over the main wave, its foot tucked behind the hump crest:
    # draw boats after back; hump already in back, acceptable overlap.
    mid = flat_field() if tier3 else ""
    front = boats(detail) + spray(detail, extra=110 if tier3 else 0)
    title = title_tier1() if glyphs is None else title_tier2(glyphs)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">' + back + mid + front + title + '</svg>')


def subpath_count(svg):
    """One subpath = one M segment, or one circle/rect/ellipse/polygon."""
    n = sum(d.count("M") for d in re.findall(r'\bd="([^"]*)"', svg))
    n += len(re.findall(r"<(circle|rect|ellipse|polygon)\b", svg))
    return n


if __name__ == "__main__":
    glyphs = title_glyphs()
    tiers = {1: scene(detail=False),
             2: scene(detail=True, glyphs=glyphs),
             3: scene(detail=True, glyphs=glyphs, tier3=True)}
    for t, svg in tiers.items():
        path = os.path.join(HERE, f"tier{t}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"tier{t}.svg subpaths={subpath_count(svg)} bytes={len(svg)}")
    assert "<text" not in tiers[2] and "<text" not in tiers[3]
    print("ok")
