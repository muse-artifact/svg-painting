#!/usr/bin/env python3
"""Girl with a Pearl Earring, tiers 1-3, guide v14 (no gradient / no translucent overlay).

Copied from paintings/pearl-earring/v13/build.py (skeleton coordinates and
sampled colours carried over), then reworked to test one hypothesis:
v13 modelled form with gradients + translucent blurred overlay layers and
the forms went mushy. Here there are no linearGradient/radialGradient, no
blur filters and no translucent overlay layers at all. Every form is a flat
opaque base fill; modelling is done by opaque strokes whose DENSITY carries
the tone (dark strokes get denser toward the shadow side, light strokes
denser toward the light, the flat base shows through in between), whose
DIRECTION follows the form (tangent on face/scarf/knot, fall direction on
tails/dress), and whose density thins out across each silhouette edge
(sparse fringe strokes just outside the boundary) instead of a blurred
translucent edge. The pearl is a flat dark body + a few arc strokes + one
highlight dot, no gradient sphere.
Outputs: tier1.svg / tier2.svg / tier3.svg next to this script. Canvas 380x450.
Eyes measured on original.jpg (1100x1303) with grid overlay, canvas coords:
 img-left eye opening x120-142 (centre 131,170), iris centre (134,170): dx=+3.0;
 img-right eye opening x163-195 (centre 179,178), iris centre (183.5,178): dx=+4.5.
 Sclera shows on the LEFT of the iris in both eyes; iris sits toward the
 right corner, upper lid cuts the iris top. Left eye narrower (22 vs 32).
"""
import math, os, re

W, H = 380, 450
OUT = os.path.dirname(os.path.abspath(__file__))

C = dict(
    bg="#191407", bg2="#272314",
    blue_hi="#c3ced2", blue="#86a6bc", blue_mid="#5d84a6", blue_dark="#1d3d56",
    blue_patch="#2c5578",
    yel_hi="#f4e0b2", yel="#e2bc84", yel_mid="#c39a5e", yel_shad="#8a683c",
    tail_blue="#7e8f94", tail_blue_hi="#b4c2bc", tail_blue_dark="#47565e",
    skin_hi="#f3dbc7", skin="#dfb49c", skin_mid="#c69a7c", skin_shad="#8f6a4e",
    skin_deep="#5f4630", blush="#e0a08c",
    lips="#c06a5a", lips_dark="#7e4038", lips_hi="#dda08c",
    dress_hi="#cda75f", dress="#ab8749", dress_mid="#94743c", dress_shad="#66501f",
    back="#3c3826", back_hi="#524d36",
    collar="#eae4d2", collar_shad="#b3ab94",
    pearl="#8d8272", pearl_dark="#453b31", dark="#241708",
)

# ---- outline shapes: identical skeleton to v13 ----
FACE = ("M126 140 C142 128 167 125 189 134 C212 144 227 165 233 191 "
        "C236 209 231 225 219 236 C201 250 177 259 159 261 "
        "C147 261 137 253 130 240 C122 223 118 201 119 178 "
        "C120 162 122 149 126 140 Z")
SCARF_BLUE = ("M121 133 C126 108 147 89 176 81 C206 73 234 84 248 106 "
              "C260 125 262 152 256 179 C253 195 248 207 241 212 "
              "C228 190 207 169 185 155 C162 141 139 132 121 133 Z")
KNOT = ("M172 93 C186 74 206 61 228 58 C238 57 246 60 254 59 C270 58 282 70 286 87 "
        "C292 108 293 136 290 162 L263 150 C254 118 234 97 209 89 "
        "C196 86 183 87 172 93 Z")
TAIL_YEL = ("M278 124 C289 116 302 119 308 132 C313 182 316 260 318 328 "
            "C319 343 318 354 313 358 C300 361 287 360 280 355 "
            "C276 300 272 210 271 150 C271 134 271 123 273 117 Z")
TAIL_BLUE = ("M303 127 C317 140 329 168 335 210 C342 258 347 304 348 330 "
             "C342 339 330 341 320 336 C315 280 310 200 306 152 "
             "C304 140 303 132 303 127 Z")
NECK = "M168 258 C188 252 206 244 219 235 L223 267 C206 282 188 290 178 288 C172 278 169 268 168 258 Z"
DRESS = ("M174 305 C160 322 148 350 141 383 C134 410 126 432 118 450 "
         "L328 450 C330 402 326 348 312 306 C304 282 294 264 282 254 "
         "C248 262 206 280 176 306 Z")
BACK = ("M216 278 C246 262 270 254 282 254 C296 263 306 282 312 306 "
        "C326 348 330 402 328 450 L266 450 C258 390 244 328 218 280 Z")
COLLAR = ("M167 313 C196 289 238 268 282 256 C286 259 287 263 285 267 "
          "C246 276 210 294 186 315 C179 316 170 315 167 313 Z")
EAR = ("M227 197 C237 193 245 199 245 209 C245 219 238 227 230 226 "
       "C225 217 224 205 227 197 Z")
# small cap where the yellow tail leaves the knot (v13 shape)
TAIL_CAP = ("M268 122 C282 108 302 108 312 124 C314 138 312 150 306 156 "
            "C294 148 280 146 270 150 C266 140 266 130 268 122 Z")

# measured eyes: (opening path, centre, iris centre, iris rx, ry, highlight)
EYES = [
    ("M120 170 Q124 163 133 163.5 Q141 164 142 170.5 Q139 177 130.5 177 Q122.5 176 120 170 Z",
     (131, 170), (134, 170.5), 5.8, 6.6, (131.6, 167.4)),
    ("M163 178 Q168 170 181 170.5 Q193 171 195 177.5 Q191 186 179.5 186 Q167.5 185 163 178 Z",
     (179, 178), (183.5, 178.5), 7.4, 7.8, (180.2, 175)),
]

# ---------------- helpers ----------------
_seed = 20261219
def rnd():
    global _seed
    _seed = (_seed * 16807) % 2147483647
    return (_seed - 1) / 2147483646

def hex2rgb(h):
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    ca, cb = hex2rgb(a), hex2rgb(b)
    return "#%02x%02x%02x" % tuple(round(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))

def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))

def sstep(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)

def gauss(x, y, cx, cy, sx, sy):
    return math.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2))

def palette(stops, t):
    """stops: [(pos, hex), ...] sorted; t in [0,1] darkness."""
    t = clamp(t)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]; p1, c1 = stops[i + 1]
        if t <= p1:
            return mix(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
    return stops[-1][1]

# palettes: light -> dark
PAL = dict(
    skin=[(0, "#eed6c0"), (0.2, "#e2c2a6"), (0.38, "#d3a888"), (0.54, "#bf9371"),
          (0.68, "#a67c5a"), (0.8, "#8a6447"), (0.9, "#6f4f36"),
          (1, "#543b28")],
    blue=[(0, "#93aec2"), (0.4, "#658cae"), (0.72, "#3d648c"),
          (1, C["blue_dark"])],
    yel=[(0, "#ecd3a0"), (0.42, "#d9b478"), (0.74, "#b08a4e"),
         (1, C["yel_shad"])],
    tailb=[(0, C["tail_blue_hi"]), (0.5, C["tail_blue"]),
           (1, C["tail_blue_dark"])],
    dress=[(0, "#b8924e"), (0.45, "#8f6f36"), (0.78, "#6e5527"),
           (1, C["dress_shad"])],
    back=[(0, C["back_hi"]), (0.6, C["back"]), (1, "#292619")],
    collar=[(0, "#e6dfca"), (0.55, "#cfc7ae"), (1, "#9a927c")],
    bg=[(0, "#3a2f1a"), (0.55, C["bg2"]), (1, C["bg"])],
)

def parse_poly(d, seg=14):
    """Sample an M/C/L/Z path into a polygon (exact skeleton, no coarse poly)."""
    toks = re.findall(r"[MCLZ]|-?\d+\.?\d*", d)
    pts, i, cmd, cur, start = [], 0, None, (0, 0), (0, 0)
    while i < len(toks):
        if toks[i] in "MCLZ":
            cmd = toks[i]; i += 1
            if cmd == "Z":
                cur = start
                continue
        if cmd == "M":
            cur = start = (float(toks[i]), float(toks[i + 1])); i += 2
            pts.append(cur); cmd = "L"
        elif cmd == "L":
            cur = (float(toks[i]), float(toks[i + 1])); i += 2
            pts.append(cur)
        elif cmd == "C":
            p0 = cur
            p1 = (float(toks[i]), float(toks[i + 1]))
            p2 = (float(toks[i + 2]), float(toks[i + 3]))
            p3 = (float(toks[i + 4]), float(toks[i + 5])); i += 6
            for k in range(1, seg + 1):
                t = k / seg; u = 1 - t
                pts.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                            u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
            cur = p3
    return pts

def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside

def dist_poly(x, y, poly):
    best = 1e9
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else clamp(((x - x1) * dx + (y - y1) * dy) / L2)
        d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
        if d < best:
            best = d
    return best

class Strokes:
    """Opaque strokes merged by (colour, width) into multi-M paths."""
    def __init__(self):
        self.groups = {}
        self.count = 0
    def add(self, x, y, ang, length, colour, width):
        dx, dy = math.cos(ang) * length / 2, math.sin(ang) * length / 2
        d = f"M{x-dx:.1f} {y-dy:.1f}L{x+dx:.1f} {y+dy:.1f}"
        self.groups.setdefault((colour, round(width, 1)), []).append(d)
        self.count += 1
    def svg(self):
        return "".join(
            f'<path d="{"".join(ds)}" fill="none" stroke="{colour}" '
            f'stroke-width="{width}" stroke-linecap="round"/>'
            for (colour, width), ds in sorted(self.groups.items()))

# ---------------- density modelling ----------------
def paint_region(st, path_d, pal, shade, angle, n_candidates,
                 length=(8, 12), width=2.7, excl=(), fringe=0,
                 fringe_len=(2.5, 4.5), base_t=0.38, contrast=0.088, fill=0.0):
    """Flat base is drawn by caller. Here: candidate points uniformly over
    the region; each becomes a dark stroke with probability rising with
    shade() darkness, a light stroke with probability falling with it, or
    nothing (base shows through). Tone = stroke density, not opacity.
    fringe: extra strokes sampled on the boundary and offset outward,
    accepted with probability decaying with offset -> edge thins out."""
    poly = parse_poly(path_d)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    placed = tries = 0
    while placed < n_candidates and tries < n_candidates * 30:
        tries += 1
        x = x0 + rnd() * (x1 - x0); y = y0 + rnd() * (y1 - y0)
        if not in_poly(x, y, poly):
            continue
        if any(a <= x <= b and c <= y <= e for a, c, b, e in excl):
            continue
        placed += 1
        t = clamp(shade(x, y) + (rnd() - 0.5) * 0.045)
        p_dark = clamp((t - 0.10) / 0.80) * 0.97
        p_light = clamp((0.66 - t) / 0.66) * 0.90
        r = rnd()
        if r < fill:
            col_t = clamp(t + (rnd() - 0.5) * 0.055)
        elif r < fill + p_dark * (1 - fill):
            col_t = clamp(t + contrast + (rnd() - 0.5) * 0.04)
        elif r < fill + (p_dark + p_light) * (1 - fill):
            col_t = clamp(t - contrast + (rnd() - 0.5) * 0.04)
        else:
            continue  # base tone shows: the density gap is the mid-tone
        # shorten strokes near the boundary so the edge is set by the
        # fringe density falloff, not by stroke ends poking out
        d_edge = dist_poly(x, y, poly)
        lf = 0.35 + 0.65 * clamp(d_edge / 6)
        ln = (length[0] + rnd() * (length[1] - length[0])) * lf
        col = palette(pal, round(col_t * 48) / 48)
        st.add(x, y, angle(x, y) + (rnd() - 0.5) * 0.16, ln, col,
               width * (0.85 + rnd() * 0.3))
    if fringe:
        # signed area -> outward normal side
        area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
                   - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))
        sgn = 1 if area > 0 else -1
        segs = []
        total = 0
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            segs.append((a, b, ln)); total += ln
        for _ in range(fringe):
            pick = rnd() * total
            for a, b, ln in segs:
                pick -= ln
                if pick <= 0:
                    break
            u = rnd()
            bx, by = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            if by > H - 4:  # canvas bottom edge is a crop, not a form edge
                continue
            # outward normal (rotate tangent by -90deg * orientation)
            tx, ty = (b[0] - a[0]) / (ln or 1), (b[1] - a[1]) / (ln or 1)
            nx, ny = ty * sgn, -tx * sgn
            off = -math.log(1 - rnd() * 0.97) * 1.5  # mostly 0-3px out
            if rnd() > math.exp(-off / 1.9):
                continue  # density decays with distance from the edge
            x, y = bx + nx * off, by + ny * off
            t = clamp(shade(bx, by))
            col = palette(pal, round(clamp(t + 0.04) * 48) / 48)
            ln2 = fringe_len[0] + rnd() * (fringe_len[1] - fringe_len[0])
            st.add(x, y, math.atan2(ty, tx) + (rnd() - 0.5) * 0.35, ln2, col,
                   width * 0.8)
    return poly

def tangent(cx, cy):
    return lambda x, y: math.atan2(y - cy, x - cx) + math.pi / 2

# shade fields: darkness t(x,y) in [0,1], light from front-left
def shade_face(x, y):
    t = sstep(160, 228, x) * 1.05                     # terminator to shadow cheek
    t += sstep(232, 262, y) * 0.22                    # jaw underside
    t += (1 - sstep(118, 138, x)) * 0.3               # far cheek edge turns away
    t += gauss(x, y, 208, 175, 28, 42) * 0.42         # temple/eye-socket side
    t += gauss(x, y, 176, 140, 60, 13) * 0.3          # under the scarf band
    t += gauss(x, y, 131, 161, 15, 8) * 0.22 + gauss(x, y, 180, 169, 20, 9) * 0.26  # eye sockets
    t -= gauss(x, y, 148, 156, 30, 18) * 0.3          # forehead light
    t -= gauss(x, y, 152, 208, 26, 30) * 0.26         # cheek light
    return 0.17 + t * 0.7

def shade_blue(x, y):
    t = sstep(108, 272, x) * 0.78 + sstep(150, 214, y) * 0.26
    t += gauss(x, y, 200, 160, 38, 32) * 0.78         # sampled dark patch
    t -= gauss(x, y, 150, 102, 36, 18) * 0.26         # pale light top-left
    return 0.1 + t * 0.84

def shade_knot(x, y):
    fold = 0.5 + 0.5 * math.sin((x * 0.55 + y * 1.5) * 0.105)
    return 0.1 + fold * 0.66 + sstep(238, 292, x) * 0.34 + sstep(128, 162, y) * 0.2

def shade_tail_y(x, y):
    fold = 0.5 + 0.5 * math.sin((x - 272) * 0.38 + math.sin(y * 0.013) * 2.2)
    t = 0.16 + fold * 0.5
    t += (1 - sstep(124, 168, y)) * 0.3               # shadow under the cap
    t += sstep(300, 356, y) * 0.14
    return t

def shade_tail_b(x, y):
    fold = 0.5 + 0.5 * math.sin((x - 304) * 0.5 + math.sin(y * 0.018) * 1.4)
    return 0.18 + 0.62 * (1 - sstep(128, 336, y)) + fold * 0.2  # dark top, pale hem

def shade_dress(x, y):
    fold = 0.5 + 0.5 * math.sin(x * 0.21 + math.sin(y * 0.015) * 2.0)
    t = sstep(148, 292, x) * 0.55 + fold * 0.42 + sstep(372, 450, y) * 0.3
    t -= gauss(x, y, 186, 348, 42, 66) * 0.3          # sleeve light
    return t

def shade_back(x, y):
    fold = 0.5 + 0.5 * math.sin(x * 0.14 + y * 0.01)
    return 0.16 + fold * 0.3 + sstep(300, 450, y) * 0.28 + sstep(300, 330, x) * 0.24

def shade_neck(x, y):
    return 0.62 + (1 - sstep(238, 272, y)) * 0.3 + sstep(196, 222, x) * 0.2

def shade_collar(x, y):
    return 0.28 + sstep(190, 286, x) * 0.55

# feature exclusion zones on the face (eyes, nose tip, mouth)
EXCL = []

def features(detail=3):
    """Opaque fixed shapes only; socket/brow modelling as short strokes."""
    s = []
    st = Strokes()
    if detail == 1:
        st = Strokes(); s.append(st.svg())
    # blush: pink stroke density on the lit cheek, thinning outward
    for _ in range(0):
        x = 122 + rnd() * 66; y = 182 + rnd() * 52
        g = gauss(x, y, 146, 208, 24, 26)
        if rnd() < g * 0.028:
            st.add(x, y, math.pi / 2 - 0.5 + (rnd() - 0.5) * 0.4, 3.5 + rnd() * 3,
                   mix(C["blush"], C["skin"], 0.965 + rnd() * 0.03), 1.0)
    # brow + socket shadow strokes
    for cx, cy, w in [(131, 170, 22), (179, 178, 32)]:
        for _ in range(0):
            x = cx + (rnd() - 0.5) * w * 1.15
            y = cy - w * 0.34 + (rnd() - 0.5) * 6
            if rnd() < 0.1:
                st.add(x, y, (rnd() - 0.5) * 0.35, 4 + rnd() * 4,
                       mix(C["skin"], C["skin_mid"], 0.3 + rnd() * 0.5), 1.1)
        for _ in range(0):  # brow: almost invisible in original, omitted
            x = cx + (rnd() - 0.5) * w
            y = cy - 11 + (rnd() - 0.5) * 3.4
            if rnd() < 0.05:
                st.add(x, y, -0.08 + (rnd() - 0.5) * 0.3, 3.5 + rnd() * 3,
                       mix(C["skin_mid"], C["skin_shad"], rnd() * 0.55), 1.0)
    s.append(st.svg())
    # nose: opaque shadow wedge (colour is the final tone, not a veil),
    # nostril shadow, lit ridge stroke
    s.append(f'<path d="M150 190 C148 199 146 206 144 211 C148 215 153 215 156 212 '
             f'C156 204 154 195 154 186 Z" fill="{mix(C["skin"], C["skin_mid"], 0.08)}"/>'
             f'<ellipse cx="145" cy="214" rx="3.2" ry="1.6" fill="{mix(C["skin_deep"], C["skin_shad"], 0.55)}"/>'
             f'<path d="M142 188 C140 198 137 206 135 211" fill="none" stroke="{mix(C["skin_hi"], C["skin"], 0.72)}" '
             f'stroke-width="1.8" stroke-linecap="round"/>')
    # eyes: measured iris offset (sclera left, iris toward right corner),
    # iris clipped by the opening, upper lid line over the iris top
    for i, (shape, (cx, cy), (ix, iy), irx, iry, (hx, hy)) in enumerate(EYES):
        s.append(f'<clipPath id="eye{i}"><path d="{shape}"/></clipPath>'
                 f'<path d="{shape}" fill="#d9c8ab"/>'
                 f'<g clip-path="url(#eye{i})">'
                 f'<ellipse cx="{cx-irx*1.15:.0f}" cy="{cy+0.5}" rx="{irx*0.95:.1f}" ry="{iry*0.72:.1f}" fill="#f4ecd9"/>'
                 f'<ellipse cx="{ix}" cy="{iy}" rx="{irx}" ry="{iry}" fill="#574639"/>'
                 f'<ellipse cx="{ix}" cy="{iy}" rx="{irx*0.42:.1f}" ry="{iry*0.5:.1f}" fill="#150e07"/>'
                 f'<path d="M{cx-irx*2.2:.0f} {cy-iry-1:.0f} Q{cx} {cy-iry-3.4:.0f} {cx+irx*2.4:.0f} {cy-iry+0.5:.0f} '
                 f'L{cx+irx*2.4:.0f} {cy-iry-6:.0f} L{cx-irx*2.2:.0f} {cy-iry-6:.0f} Z" '
                 f'fill="{mix(C["skin"], C["skin_mid"], 0.45)}"/></g>'
                 f'<path d="M{cx-irx*1.95:.0f} {cy-1} Q{cx} {cy-iry-2.6:.0f} {cx+irx*2.05:.0f} {cy-1.5}" fill="none" '
                 f'stroke="{mix(C["skin_deep"], C["skin_shad"], 0.62)}" stroke-width="0.9" stroke-linecap="round"/>'
                 f'<path d="M{cx-irx*1.5:.0f} {cy+iry+0.6:.0f} Q{cx} {cy+iry+2.2:.0f} {cx+irx*1.6:.0f} {cy+iry-0.4:.0f}" '
                 f'fill="none" stroke="{mix(C["skin_shad"], C["skin_mid"], 0.68)}" stroke-width="0.75" stroke-linecap="round"/>'
                 f'<circle cx="{hx}" cy="{hy}" r="1.5" fill="#ffffff"/>')
    # mouth: parted lips, opaque
    s.append(f'<path d="M131 232 C139 227 150 227 157 231 C151 235 139 236 132 235 Z" '
             f'fill="{mix(C["lips_dark"], C["lips"], 0.45)}"/>'
             f'<path d="M132 235 C141 236.5 151 236.5 157 233.5 C152 237.5 144 238.5 138 237.8 '
             f'C134.5 237.4 132.4 236.4 132 235 Z" fill="{mix("#4a2a22", C["lips_dark"], 0.45)}"/>'
             f'<path d="M133 239 C141 237 152 238 158 236 C157 246 149 252 141 251 '
             f'C137 249 133 245 134 240 Z" fill="{mix(C["lips"], C["skin_mid"], 0.28)}"/>'
             f'<ellipse cx="144" cy="245" rx="4.6" ry="1.7" fill="{C["lips_hi"]}"/>')
    return "".join(s)

def pearl(detail=3):
    """Flat dark body, a few arc strokes for the turn of form, one
    highlight dot, pale lower-rim stroke. No gradient sphere."""
    st = Strokes()
    for i in range(20 if detail > 1 else 0):  # short arcs, denser/darker toward lower right
        a = rnd() * 2 * math.pi
        rr = 0.35 + rnd() * 0.6
        x = 237 + math.cos(a) * 7.4 * rr
        y = 241 + math.sin(a) * 9.4 * rr
        dark_side = clamp(0.5 + (math.cos(a) * 0.5 + math.sin(a) * 0.7))
        if rnd() < 0.25 + dark_side * 0.6:
            col = mix(C["pearl"], C["pearl_dark"], dark_side)
        else:
            col = mix("#b8ab94", C["pearl"], 0.3 + rnd() * 0.6)
        st.add(x, y, a + math.pi / 2, 3.5 + rnd() * 3, col, 1.7)
    return (f'<ellipse cx="237" cy="229" rx="3.6" ry="5.4" fill="{C["dark"]}"/>'
            f'<ellipse cx="237" cy="241" rx="7.8" ry="9.8" fill="{mix(C["pearl"], C["pearl_dark"], 0.68)}"/>'
            + st.svg()
            + f'<ellipse cx="233.9" cy="237" rx="1.4" ry="2" fill="#ffffff"/>'
            f'<path d="M231.5 249 Q237 254 243.5 249" fill="none" stroke="#c9bda6" '
            f'stroke-width="1.05" stroke-linecap="round"/>')

def build3():
    s = [f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>']
    # background: flat field, lighter horizontal strokes denser near the
    # head (glow by density, not by a radial gradient)
    st = Strokes()
    for _ in range(5200):
        x, y = rnd() * W, rnd() * H
        g = gauss(x, y, 210, 210, 190, 230)
        if rnd() < 0.004 + g * 0.03:
            st.add(x, y, (rnd() - 0.5) * 0.2, 6 + rnd() * 6,
                   palette(PAL["bg"], round((0.8 + rnd() * 0.2) * 48) / 48), 2.1)
    s.append(st.svg())

    def region(path_d, pal_name, shade, angle, n, base_t, **kw):
        base = palette(PAL[pal_name], base_t)
        s.append(f'<path d="{path_d}" fill="{base}"/>')
        st = Strokes()
        paint_region(st, path_d, PAL[pal_name], shade, angle, n,
                     base_t=base_t, **kw)
        s.append(st.svg())
        return st.count

    total = 0
    # occlusion order as v13
    total += region(KNOT, "yel", shade_knot, tangent(238, 112), 5200, 0.42,
                    length=(4.5, 7.5), width=1.4, fringe=700, contrast=0.07, fill=0.55)
    total += region(NECK, "skin", shade_neck, lambda x, y: math.pi / 2 - 0.35, 2600, 0.7,
                    length=(3.5, 5.5), width=1.05, fringe=300, contrast=0.06, fill=0.7)
    total += region(DRESS, "dress", shade_dress,
                    lambda x, y: math.pi / 2 + 0.28, 14000, 0.44,
                    length=(5.5, 9), width=1.45, fringe=1200, contrast=0.07, fill=0.55)
    total += region(BACK, "back", shade_back,
                    lambda x, y: math.pi / 2 + 0.18, 7000, 0.45,
                    length=(5.5, 9), width=1.45, fringe=750, contrast=0.07, fill=0.55)
    total += region(COLLAR, "collar", shade_collar, lambda x, y: -0.42, 2200, 0.5,
                    length=(4, 6.5), width=1.2, fringe=180, contrast=0.06, fill=0.65)
    total += region(TAIL_BLUE, "tailb", shade_tail_b,
                    lambda x, y: math.pi / 2 + math.sin(y * 0.02) * 0.08,
                    3800, 0.5, length=(6, 9.5), width=1.4, fringe=900, contrast=0.07, fill=0.55)
    total += region(TAIL_YEL, "yel",
                    lambda x, y: (shade_tail_y(x, y) if y <= 330 else 0.55),
                    lambda x, y: math.pi / 2 + math.sin(y * 0.02) * 0.08,
                    6600, 0.42, length=(6, 9.5), width=1.4, fringe=1000, contrast=0.07, fill=0.55)
    # pale-blue hem band of the yellow tail: flat shape + its own strokes
    hem = "M272 332 C288 337 306 337 318 332 L316 356 C302 361 288 360 280 355 Z"
    total += region(hem, "tailb", lambda x, y: 0.3 + sstep(332, 360, y) * 0.3,
                    lambda x, y: math.pi / 2, 900, 0.42,
                    length=(4.5, 7), width=1.25)
    total += region(TAIL_CAP, "yel", shade_knot, tangent(290, 150), 1500, 0.42,
                    length=(4, 6.5), width=1.3, fringe=180, contrast=0.07, fill=0.55)
    total += region(FACE, "skin", shade_face, tangent(178, 202), 26000, 0.33,
                    length=(3.5, 5.5), width=1.05, excl=EXCL, fringe=450, contrast=0.05, fill=0.82)
    total += region(SCARF_BLUE, "blue", shade_blue, tangent(194, 154), 11500, 0.46,
                    length=(5, 8), width=1.35, fringe=850, contrast=0.065, fill=0.6)
    # ear: flat + inner shadow strokes
    s.append(f'<path d="{EAR}" fill="{mix(C["skin_shad"], C["skin_mid"], 0.15)}"/>')
    st = Strokes()
    for _ in range(16):
        x = 228 + rnd() * 15; y = 198 + rnd() * 26
        if gauss(x, y, 237, 211, 6, 9) > rnd():
            st.add(x, y, math.pi / 2 + (rnd() - 0.5) * 0.5, 4 + rnd() * 4,
                   mix(C["skin_deep"], C["skin_shad"], rnd()), 1.8)
    s.append(st.svg())
    s.append(features())
    s.append(pearl())
    print("region strokes:", total)
    return "".join(s)

def flat_base(shadow_blocks=True):
    """Tier-1 skeleton: flat opaque shapes in occlusion order."""
    def base(pal, t):
        return palette(PAL[pal], t)
    s = [f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>']
    for path_d, pal, t in [(KNOT, "yel", 0.42), (NECK, "skin", 0.72),
                           (DRESS, "dress", 0.44), (BACK, "back", 0.45),
                           (COLLAR, "collar", 0.42), (TAIL_BLUE, "tailb", 0.5),
                           (TAIL_YEL, "yel", 0.42)]:
        s.append(f'<path d="{path_d}" fill="{base(pal, t)}"/>')
    hem = "M272 332 C288 337 306 337 318 332 L316 356 C302 361 288 360 280 355 Z"
    s.append(f'<path d="{hem}" fill="{base("tailb", 0.42)}"/>')
    s.append(f'<path d="{TAIL_CAP}" fill="{base("yel", 0.42)}"/>')
    s.append(f'<path d="{FACE}" fill="{base("skin", 0.3)}"/>')
    if shadow_blocks:
        # flat shadow-side blocks (tier1 colour areas, softened in tier2/3)
        s.append(f'<path d="M198 148 C216 162 229 183 233 205 C231 225 219 239 203 249 '
                 f'C197 218 195 181 198 148 Z" fill="{base("skin", 0.68)}"/>')
    s.append(f'<path d="{SCARF_BLUE}" fill="{base("blue", 0.46)}"/>')
    if shadow_blocks:
        s.append(f'<path d="M196 132 C214 128 232 140 242 160 C248 178 246 198 240 211 '
                 f'C228 190 210 170 192 157 C190 147 191 138 196 132 Z" fill="{base("blue", 0.85)}"/>')
    s.append(f'<path d="{EAR}" fill="{mix(C["skin_shad"], C["skin_mid"], 0.15)}"/>')
    return s

def build1():
    s = flat_base()
    s.append(features(detail=1))
    s.append(pearl(detail=1))
    return "".join(s)

def build2():
    """Tier1 skeleton + opaque tone-step shapes (clipped per region) and
    fold lines. No sparse stroke field: at tier-2 counts density strokes
    read as speckles against this painting's invisible grain."""
    s = flat_base()
    def base(pal, t):
        return palette(PAL[pal], t)
    clips = "".join(f'<clipPath id="c{i}"><path d="{d}"/></clipPath>'
                    for i, d in enumerate([FACE, SCARF_BLUE, KNOT, DRESS,
                                           TAIL_YEL, TAIL_BLUE, BACK, NECK]))
    s.append(clips)
    # (clip index, palette, t, shape) tone steps, light then dark
    steps = [
        (0, "skin", 0.22, "M128 146 C142 136 162 134 176 142 C168 156 150 162 136 158 C128 154 125 150 128 146 Z"),  # forehead light
        (0, "skin", 0.25, "M128 192 C140 186 154 190 158 202 C156 216 144 224 134 220 C126 212 124 198 128 192 Z"),   # cheek light
        (0, "skin", 0.82, "M210 156 C224 170 232 190 233 208 C231 226 220 240 206 249 C202 218 203 184 210 156 Z"), # deep shadow cheek
        (0, "skin", 0.6, "M150 248 C168 256 190 254 204 244 C196 256 176 262 160 260 C152 256 148 252 150 248 Z"),   # jaw underside
        (1, "blue", 0.3, "M128 124 C140 102 162 88 186 84 C178 100 158 114 140 120 C132 123 126 126 128 124 Z"),   # scarf light
        (1, "blue", 0.95, "M232 118 C248 132 256 154 254 178 C252 194 247 206 241 212 C238 180 235 148 232 118 Z"),# scarf dark edge
        (2, "yel", 0.28, "M190 82 C212 66 240 60 262 66 C244 76 218 84 196 88 Z"),                                   # knot light band
        (2, "yel", 0.58, "M206 96 C230 84 256 84 276 96 C254 104 228 104 210 102 Z"),                                # knot fold shadow
        (3, "dress", 0.3, "M168 330 C186 316 206 314 216 328 C214 368 202 410 186 442 L150 442 C152 400 158 358 168 330 Z"), # sleeve light
        (3, "dress", 0.72, "M232 306 C252 330 264 372 268 420 L268 450 L236 450 C234 400 232 350 232 306 Z"),         # dress fold shadow
        (4, "yel", 0.66, "M284 150 C290 210 292 280 292 340 L282 340 C280 276 280 210 284 150 Z"),                    # tail fold
        (4, "yel", 0.3, "M298 150 C304 214 306 282 306 338 L296 338 C295 276 295 212 298 150 Z"),                     # tail light fold
        (5, "tailb", 0.78, "M308 150 C318 200 324 262 326 322 L316 322 C313 262 310 204 308 150 Z"),                  # blue tail shadow
        (6, "back", 0.8, "M292 290 C306 330 314 390 314 450 L286 450 C286 396 288 340 292 290 Z"),                     # back dark edge
        (7, "skin", 0.85, "M168 258 C188 252 206 244 219 235 L221 252 C204 264 186 270 172 268 Z"),                  # neck shadow
    ]
    for ci, pal, t, d in steps:
        s.append(f'<g clip-path="url(#c{ci})"><path d="{d}" fill="{base(pal, t)}"/></g>')
    # fold lines: opaque, tone-close
    folds = [
        ("M196 92 C222 76 252 74 280 90", "yel", 0.55, 2.2),
        ("M288 160 C292 224 294 290 294 344", "yel", 0.6, 1.8),
        ("M302 160 C306 224 308 286 308 340", "yel", 0.3, 1.8),
        ("M196 330 C202 372 200 414 192 448", "dress", 0.62, 2.4),
        ("M226 318 C234 362 236 408 234 448", "dress", 0.66, 2.4),
        ("M150 356 C144 390 136 422 126 448", "dress", 0.55, 2.2),
        ("M186 312 C214 294 248 280 282 268", "collar", 0.62, 1.6),
    ]
    for d, pal, t, w in folds:
        s.append(f'<path d="{d}" fill="none" stroke="{base(pal, t)}" stroke-width="{w}" stroke-linecap="round"/>')
    s.append(features(detail=2))
    s.append(pearl(detail=2))
    return "".join(s)

def subpaths(svg):
    n = sum(d.count("M") for d in re.findall(r' d="([^"]*)"', svg))
    n += len(re.findall(r"<(circle|ellipse|rect)[ >]", svg))
    return n

def main():
    global _seed
    for name, fn in [("tier1", build1), ("tier2", build2), ("tier3", build3)]:
        _seed = 20261219
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
               f'width="{W}" height="{H}">{fn()}</svg>\n')
        assert "Gradient" not in svg and "opacity" not in svg and "filter" not in svg
        path = os.path.join(OUT, name + ".svg")
        with open(path, "w") as f:
            f.write(svg)
        print(path, len(svg), "bytes,", subpaths(svg), "subpaths")

if __name__ == "__main__":
    main()
