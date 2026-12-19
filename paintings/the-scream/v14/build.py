#!/usr/bin/env python3
"""The Scream (1893) v14 redraw, tiers 1-3, per painting-to-svg-method.md v14.

Feature table: features.md in this directory. Techniques come from the
1.4 lookup: horizontal wave-band field (sky, fjord), contour arcs
(shore slope), VP-converging strokes (deck), rail-parallel strokes
(fence panel), vertical sine folds (body), low-contrast flat field
(face). Broken edges: strokes may overflow region boundaries; clips
are expanded shapes, not tight silhouettes. Coarse grain: long wide
sweeping opaque strokes, not short dashes. v14: no gradients,
no semi-transparent overlays, no blur (guide 4/5.1); soft transitions
are opaque colours pre-mixed toward the local base plus high-coverage
stroke density. Eye gaze measured on original.jpg face crop: eye
centres (187,260) and (214,260) on the 380x472 canvas, pupils centred
in the pale discs = gaze straight at the viewer; nostrils (197,274),
(204,274); mouth centre (200,289).

Canvas 380x472 = original.jpg 1100x1366 ratio, uncropped; the red
board strip at the right edge (x>=352) is kept as in the photo.
Composition coordinates adapted from the v12 measurements (scaled
0.927) with fence panel, pale water oval and figure proportions
corrected against the original. Colors sampled from the original
(median), saturation raised moderately for age greying.
"""
import math, os

W, H, SCENE = 380, 472, 352
OUT = os.path.dirname(os.path.abspath(__file__))
C = dict(sky_pale="#bfa37e", red="#9e4630", red2="#a84f32", orange="#a86434",
         yellow="#c08f3e", cream="#cdb088", teal="#5d7a6e",
         hill="#3c4458", fjord="#3a4a66", fjord_mid="#52667f",
         fjord_light="#7e8ea3", water_yel="#b8934c", water_pale="#c8ae7e",
         shore="#716e5e", shore_mid="#747668", shore_dark="#4c5049",
         deck="#7d6750", deck_dark="#5f4c38", deck_light="#a38a64",
         fence="#3e2f24", fence_mid="#4e3a2a", rail_lit="#c99a4a",
         face="#b39a6c", face_light="#c4ab7c", face_shadow="#a68a5c",
         hollow="#7d6642", dark="#3a2c20", body="#33313a", body2="#4a4a58",
         body_brown="#4f4034", people="#34363c", strip="#96543f",
         strip_dark="#7c4232", sig="#7c4a34")

def mix(a, b, t):
    """Opaque pre-mix of hex a toward hex b by t (replaces opacity)."""
    pa=[int(a[i:i+2],16) for i in (1,3,5)]; pb=[int(b[i:i+2],16) for i in (1,3,5)]
    return "#%02x%02x%02x" % tuple(round(pa[i]+(pb[i]-pa[i])*t) for i in range(3))

# ---- shared region shapes (also used, expanded, as clips) -----------------
FENCE = ("M14 194 L352 338 L352 472 L202 472 C188 425 174 386 158 348 "
         "C110 300 55 250 14 214 Z")          # solid fence panel below rail
DECK = ("M0 198 L14 214 C55 250 110 300 158 348 C174 386 188 425 "
        "202 472 L0 472 Z")
SHORE = ("M352 196 C320 192 285 205 262 232 C248 252 244 282 252 308 "
         "L352 352 Z")
FJORD = ("M0 148 C60 138 130 132 200 130 C262 128 316 130 352 138 "
         "L352 196 C320 192 285 205 262 232 C248 252 244 282 252 308 "
         "L214 292 C150 262 60 232 0 214 Z")
BODY = ("M160 322 C151 356 156 400 153 436 C152 450 153 462 154 472 "
        "L240 472 C243 430 240 386 239 348 C238 326 230 312 215 307 "
        "C197 301 169 308 160 322 Z")
HEAD = ("M175 252 C176 235 188 227 201 227 C215 227 226 238 227 254 "
        "C226 270 222 284 216 296 C211 305 206 310 200 310 "
        "C193 310 187 303 183 293 C178 280 175 266 177 252 Z")

DEFS = ('<defs>'
        # expanded clips: broken edges, strokes may overflow a little
        '<clipPath id="skyreg"><rect width="352" height="158"/></clipPath>'
        f'<clipPath id="fjordreg"><path d="{FJORD}" '
        'transform="translate(0 -6)"/></clipPath>'
        f'<clipPath id="shorereg"><path d="{SHORE}" '
        'transform="translate(-3 -2)"/></clipPath>'
        f'<clipPath id="deckreg"><path d="{DECK}"/></clipPath>'
        f'<clipPath id="fencereg"><path d="{FENCE}"/></clipPath>'
        f'<clipPath id="bodyreg"><path d="{BODY}"/></clipPath>'
        f'<clipPath id="facereg"><path d="{HEAD}"/></clipPath>'
        '<clipPath id="stripreg"><rect x="350" width="30" height="472"/></clipPath>'
        '</defs>')

def wave_band(y, thick, amp, phase, color, opacity=1.0):
    color = mix(color, C["sky_pale"], 1-opacity)
    """Filled wavy horizontal ribbon across the scene width."""
    top = " ".join(f"{x} {y + amp*math.sin(x/58 + phase):.1f}"
                   for x in range(-8, 361, 24))
    bot = " ".join(f"{x} {y + thick + amp*math.sin(x/58 + phase + 0.5):.1f}"
                   for x in range(360, -9, -24))
    return (f'<path d="M{top} L{bot} Z" fill="{color}" '
            f'/>')

# ---- sky: overlapping wavy bands (broken edges, no hard boundary) ----------
def sky(detail=False):
    s = [f'<rect width="{SCENE}" height="160" fill="{C["sky_pale"]}"/>']
    bands = [(-14, 20, C["cream"]), (-2, 24, C["red"]), (18, 20, C["orange"]),
             (34, 16, C["cream"]), (46, 24, C["red2"]), (68, 16, C["yellow"]),
             (82, 24, C["red"]), (104, 14, C["yellow"]), (116, 20, C["orange"]),
             (134, 14, C["yellow"])]
    for i, (y, t, col) in enumerate(bands):
        s.append(wave_band(y, t, 10 - i * 0.6, i * 1.15, col, 0.92))
    if detail:  # long thin teal / pale streaks inside the bands
        for y, col, op in [(20, C["teal"], .55), (44, C["teal"], .4),
                           (98, C["teal"], .45), (60, C["cream"], .6),
                           (118, C["cream"], .55)]:
            pts = " ".join(f"{x} {y + 5*math.sin(x/52 + y):.1f}"
                           for x in range(6, 350, 28))
            s.append(f'<polyline points="{pts}" fill="none" '
                     f'stroke="{mix(col, C["orange"], 1-op)}" '
                     f'stroke-width="2.2" stroke-linecap="round"/>')
    return "".join(s)

# ---- fjord, pale water, shore slope ---------------------------------------
def fjord(detail=False):
    s = [f'<path d="{FJORD}" fill="{C["fjord"]}"/>',
         # far hill silhouette strip under the sky, left/centre
         f'<path d="M0 150 C70 138 160 132 240 131 C180 142 90 150 0 162 Z" '
         f'fill="{C["hill"]}"/>',
         # pale yellow water oval, left-centre (bright reflection)
         f'<path d="M30 184 C72 172 148 170 192 179 C208 183 204 193 184 200 '
         f'C138 212 64 212 38 202 C24 196 20 189 30 184 Z" '
         f'fill="{C["water_pale"]}"/>',
         f'<path d="M44 188 C84 178 148 178 182 186 C150 198 84 200 54 196 '
         f'C42 194 38 191 44 188 Z" fill="{mix(C["water_yel"], C["water_pale"], 0.25)}"/>',
         # dark fjord tongue sweeping down centre-right
         f'<path d="M196 176 C240 168 300 172 352 186 C306 184 268 198 '
         f'244 228 C232 244 230 262 236 280 C214 246 200 210 196 176 Z" '
         f'fill="{mix(C["hill"], C["fjord"], 0.15)}"/>',
         f'<path d="{SHORE}" fill="{C["shore"]}"/>',
         f'<path d="M352 196 C320 192 285 205 262 232 C254 244 250 260 252 274 '
         f'C266 238 300 212 352 204 Z" fill="{mix(C["shore_dark"], C["shore"], 0.55)}"/>']
    if detail:
        s.append(f'<ellipse cx="110" cy="190" rx="84" ry="17" fill="none" '
                 f'stroke="{mix(C["water_yel"], C["water_pale"], 0.3)}" stroke-width="3" '
                 f'stroke-dasharray="60 18"/>')
        # concentric water rings around the pale oval
        for i, (rx, ry) in enumerate([(96, 20), (112, 26), (128, 32)]):
            s.append(f'<ellipse cx="112" cy="190" rx="{rx}" ry="{ry}" '
                     f'fill="none" stroke="{mix(C["water_yel"], C["fjord"], 0.45) if i % 2 else mix(C["fjord_light"], C["fjord"], 0.4)}" '
                     f'stroke-width="2.2" stroke-dasharray="46 14"/>')
        # shore contour arcs following the slope
        for i in range(5):
            r0 = 160 + i * 22
            pts = []
            for a_deg in range(-46, 16, 8):
                a = math.radians(a_deg)
                pts.append(f"{92 + r0*math.cos(a):.0f} {332 + r0*math.sin(a):.0f}")
            s.append(f'<polyline points="{" ".join(pts)}" fill="none" '
                     f'stroke="{mix(C["shore_dark"], C["shore"], 0.35) if i % 2 else mix(C["teal"], C["shore"], 0.4)}" '
                     f'stroke-width="2.6" stroke-linecap="round"/>')
        # two tiny boats on the pale water
        for bx in (120, 138):
            s.append(f'<path d="M{bx-6} 185 L{bx+6} 185 L{bx+3} 188 L{bx-3} 188 Z" '
                     f'fill="{C["hill"]}"/>'
                     f'<path d="M{bx} 185 L{bx} 179 M{bx+3} 185 L{bx+3} 181" '
                     f'stroke="{C["hill"]}" stroke-width="1.4"/>')
    return "".join(s)

# ---- bridge: deck + solid fence panel, one-point perspective --------------
VP = (8, 190)
def rail_y(x):
    return 194 + (338 - 194) * (x - 14) / (352 - 14)

def bridge(detail=False, rails_only=False):
    s = []
    if not rails_only:
        s.append(f'<path d="{DECK}" fill="{C["deck"]}"/>')
        s.append(f'<path d="M0 320 C50 360 100 420 128 472 L0 472 Z" '
                 f'fill="{mix(C["deck_light"], C["deck"], 0.72)}"/>')
        s.append(f'<path d="{FENCE}" fill="{C["fence"]}"/>')
        # plank bands inside the fence, parallel to the rail
        for dy, col, op in [(16, mix(C["fence_mid"], C["fence"], .2), .8), (38, "#38291e", .8),
                            (62, mix(C["fence_mid"], C["fence"], .45), .55)]:
            s.append(f'<path d="M20 {rail_y(20)+dy*0.35:.0f} L352 {338+dy}" '
                     f'fill="none" stroke="{col}" stroke-width="{10 if dy<40 else 13}" '
                     f'clip-path="url(#fencereg)"/>')
        if detail:  # deck plank lines converging to VP
            for bx in range(2, 205, 28):
                s.append(f'<path d="M{VP[0]+10} {VP[1]+14} L{bx} 472" fill="none" '
                         f'stroke="{mix(C["deck_dark"], C["deck"], 0.45)}" stroke-width="1.7" '
                         f'clip-path="url(#deckreg)"/>')
    # posts, spacing/width growing toward viewer
    x = 34.0
    while x < 348:
        y = rail_y(x); hgt = min(16 + (x - 34) * 0.26, 62); wid = 3 + (x - 34) * 0.03
        s.append(f'<path d="M{x:.0f} {y-2:.0f} L{x:.0f} {y+hgt:.0f}" fill="none" '
                 f'stroke="#2e2118" stroke-width="{wid:.1f}" stroke-linecap="round"/>')
        x += 24 + (x - 34) * 0.36
    # top rail: dark body with a lit upper edge (backlit)
    s.append(f'<path d="M12 {rail_y(12):.0f} L354 340" fill="none" '
             f'stroke="#33261b" stroke-width="9" stroke-linecap="round"/>')
    s.append(f'<path d="M12 {rail_y(12)-4:.0f} L354 335" fill="none" '
             f'stroke="{C["rail_lit"]}" stroke-width="3.4" stroke-linecap="round"/>')
    if detail:  # orange streak along lower plank, right side
        s.append(f'<path d="M238 {rail_y(238)+44:.0f} L352 {338+52}" fill="none" '
                 f'stroke="{mix("#a85a30", C["fence"], 0.35)}" stroke-width="4" '
                 f'clip-path="url(#fencereg)"/>')
    return "".join(s)

# ---- background figures -----------------------------------------------------
def bg_people(detail=False):
    s = []
    for x, y, h, wdt in [(10, 174, 68, 8), (30, 178, 74, 10)]:
        s.append(f'<g>'
                 f'<ellipse cx="{x}" cy="{y}" rx="{wdt*0.55:.0f}" ry="8" fill="{C["people"]}"/>'
                 f'<path d="M{x-wdt} {y+7} C{x-wdt-1} {y+h*0.5:.0f} {x-wdt+2} {y+h*0.82:.0f} '
                 f'{x-wdt+3} {y+h} L{x-2} {y+h} L{x} {y+h*0.7:.0f} L{x+3} {y+h} '
                 f'L{x+wdt-2} {y+h} C{x+wdt} {y+h*0.6:.0f} {x+wdt} {y+18} {x+wdt-3} {y+7} '
                 f'C{x+3} {y+2} {x-4} {y+2} {x-wdt} {y+7} Z" fill="{C["people"]}"/></g>')
    return "".join(s)

# ---- main figure -------------------------------------------------------------
def face(detail=False, features_only=False):
    # Measured on original crop: eyes (187,260)/(214,260), pupils centred
    # in pale discs (gaze straight at viewer), nostrils (197,274)/(204,274),
    # mouth centre (200,289). No blur/opacity: hollows are pre-mixed tints.
    s = ([] if features_only else [f'<path d="{HEAD}" fill="{C["face"]}"/>']) + [
         f'<path d="M214 234 C222 242 226 254 224 270 C222 286 217 299 211 306 '
         f'C216 282 216 256 214 234 Z" fill="{mix(C["face_shadow"], C["face"], 0.4)}"/>',
         f'<ellipse cx="187" cy="282" rx="6" ry="10" '
         f'fill="{mix(C["hollow"], C["face"], 0.8)}" transform="rotate(10 187 282)"/>',
         f'<ellipse cx="214" cy="280" rx="4.5" ry="8" '
         f'fill="{mix(C["hollow"], C["face"], 0.78)}" transform="rotate(-8 214 280)"/>',
         # pale eye discs, thin hollow ring, centred dark pupil = straight gaze
         f'<circle cx="187" cy="260" r="4.4" fill="{C["face_light"]}"/>',
         f'<circle cx="187" cy="260" r="4.4" fill="none" '
         f'stroke="{mix(C["hollow"], C["face"], 0.55)}" stroke-width="0.8"/>',
         f'<circle cx="187" cy="260" r="0.8" fill="{C["dark"]}"/>',
         f'<circle cx="214" cy="260" r="3.9" fill="{C["face_light"]}"/>',
         f'<circle cx="214" cy="260" r="3.9" fill="none" '
         f'stroke="{mix(C["hollow"], C["face"], 0.5)}" stroke-width="0.8"/>',
         f'<circle cx="214" cy="260" r="0.75" fill="{C["dark"]}"/>',
         f'<ellipse cx="197" cy="274" rx="1.7" ry="2.2" fill="{mix(C["dark"], C["face"], 0.2)}"/>',
         f'<ellipse cx="204" cy="274" rx="1.4" ry="1.9" fill="{mix(C["dark"], C["face"], 0.2)}"/>',
         f'<g transform="rotate(5 200 289)">'
         f'<ellipse cx="200" cy="289" rx="5.2" ry="9.2" fill="{mix("#5a4030", C["face"], 0.35)}"/>'
         f'<ellipse cx="200" cy="290" rx="3.4" ry="7.0" fill="{mix("#38281e", C["face"], 0.3)}"/>'
         f'<path d="M195.2 283 A6 11 0 0 0 199 300" fill="none" '
         f'stroke="{mix("#e8d8ae", C["face"], 0.25)}" stroke-width="1.5"/></g>']
    if detail:
        s.append(f'<path d="M186 240 C195 232 210 231 219 238" fill="none" '
                 f'stroke="{mix(C["face_light"], C["face"], 0.35)}" stroke-width="2.4" '
                 f'stroke-linecap="round"/>')
        s.append(f'<path d="M180 262 C182 274 185 285 189 293" fill="none" '
                 f'stroke="{mix(C["face_shadow"], C["face"], 0.3)}" stroke-width="2.2"/>')
    return "".join(s)

def hands(detail=False):
    """Long pale hands pressed to the cheeks, merging into the contour."""
    s = [f'<path d="M180 244 C172 250 169 264 171 282 C173 298 176 312 180 322 '
         f'C183 329 189 328 190 322 C192 312 191 290 188 272 C186 258 185 248 180 244 Z" '
         f'fill="#9d855c"/>',
         f'<path d="M222 242 C229 248 232 261 230 277 C228 292 225 306 221 315 '
         f'C218 322 213 321 212 315 C211 305 213 285 216 268 C218 255 218 246 222 242 Z" '
         f'fill="#8f7550"/>']
    if detail:
        s.append(f'<path d="M178 258 C177 280 179 304 183 324 M184 254 C184 278 186 302 188 322" '
                 f'fill="none" stroke="{mix(C["hollow"], "#a89064", 0.45)}" stroke-width="1.3"/>')
        s.append(f'<path d="M224 256 C225 278 223 300 220 316" fill="none" '
                 f'stroke="{mix(C["hollow"], "#9a7f56", 0.4)}" stroke-width="1.3"/>')
    return "".join(s)

def figure(detail=False, head_only=False):
    arms = (f'<path d="M168 336 C161 308 163 280 172 256" fill="none" '
            f'stroke="#232838" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M228 334 C234 306 233 280 226 256" fill="none" '
            f'stroke="#232838" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M192 308 L212 307 L202 322 Z" fill="{C["face_shadow"]}"/>')
    if head_only:
        return arms + hands(detail) + face(detail)
    s = (f'<path d="{BODY}" fill="{C["body"]}"/>'
         f'<ellipse cx="161" cy="368" rx="10" ry="32" fill="{C["body"]}" '
         f'transform="rotate(6 160 368)"/>'
         f'<ellipse cx="235" cy="362" rx="10" ry="28" fill="{C["body"]}" '
         f'transform="rotate(-6 236 362)"/>')
    if detail:  # wavy vertical folds, blue-grey and brown
        for i, x in enumerate((167, 179, 188, 201, 212, 224, 234)):
            s += (f'<path d="M{x} 334 C{x-9} 378 {x+9} 424 {x-4} 468" fill="none" '
                  f'stroke="{mix(C["body2"], C["body"], 0.55) if i % 2 else mix(C["body_brown"], C["body"], 0.55)}" '
                  f'stroke-width="2.8" stroke-linecap="round"/>')
    return s + arms + hands(detail) + face(detail)

# ---- red board strip, right edge --------------------------------------------
def strip(detail=False):
    s = [f'<rect x="{SCENE}" width="{W-SCENE}" height="{H}" fill="{C["strip"]}"/>',
         f'<rect x="{SCENE}" width="3" height="{H}" fill="{C["strip_dark"]}"/>']
    if detail:
        for x, op in [(360, .5), (368, .4), (375, .55)]:
            s.append(f'<path d="M{x} 0 C{x-2} 150 {x+2} 320 {x-1} 472" fill="none" '
                     f'stroke="{mix(C["strip_dark"], C["strip"], 1-op)}" stroke-width="3"/>')
        s.append(f'<path d="M377 0 L377 472" stroke="{mix("#c9a888", C["strip"], 0.4)}" stroke-width="2"/>')
    return "".join(s)

# ---- signature: tier1 block, tier2 traced, tier3 fixed ----------------------
def signature(detail=False):
    if not detail:
        return (f'<path d="M16 460 C30 455 50 455 66 459" fill="none" '
                f'stroke="{mix(C["sig"], C["deck"], 0.25)}" stroke-width="2.6" stroke-linecap="round"/>')
    strokes = [
        "M20 502 C16 494 22 488 27 491 C31 494 26 499 21 498 C27 497 32 500 30 504",
        "M36 504 C37 496 40 490 43 490 C45 490 44 498 45 503 C47 496 51 490 54 491 "
        "C56 492 55 499 56 504",
        "M60 496 C59 501 60 504 63 504 C66 504 68 499 68 495 C68 500 69 504 72 504",
        "M76 504 C76 498 78 494 81 494 C84 494 84 499 85 504",
        "M89 504 C90 498 93 493 96 494 C93 497 92 501 94 504",
        "M100 504 C101 496 104 489 107 488 C105 494 104 500 105 504 C108 500 112 499 114 502",
        "M122 504 C124 497 128 491 131 491 C128 496 126 501 126 505",
        "M136 494 C141 490 146 492 144 496 C142 499 137 499 137 502 C137 506 143 506 145 503",
        "M150 491 C155 490 158 493 156 497 C154 500 150 501 151 504 C152 507 157 506 159 503",
        "M164 492 C169 490 172 493 170 497 C168 500 164 501 165 504 C166 507 171 506 173 503",
    ]
    inner = "".join(f'<path d="{d}" fill="none" stroke="{C["sig"]}" stroke-width="2.2" '
                    f'stroke-linecap="round"/>' for d in strokes)
    return f'<g transform="translate(4 222) scale(0.42)">{inner}</g>'

def tier(detail=False):
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}">', DEFS,
        f'<rect width="{W}" height="{H}" fill="{C["sky_pale"]}"/>',
        sky(detail), fjord(detail), bridge(detail), bg_people(detail),
        figure(detail), strip(detail), signature(detail), '</svg>'])

# ---- tier 3: rule-generated long sweeping strokes ---------------------------
class RNG:  # Park-Miller, fixed seed
    def __init__(self, seed=1893): self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

def tier3():
    r = RNG()
    groups = {k: {} for k in
              ("sky", "fjord", "shore", "deck", "fence", "body", "face", "strip")}
    BASE = dict(sky="#a86a3e", fjord=C["fjord"], shore=C["shore"],
                deck=C["deck"], fence=C["fence"], body=C["body"],
                face=C["face"], strip=C["strip"])
    def add(region, pts, color, width, opacity):
        # opaque: pre-mix toward region base; density, not alpha, blends
        color = mix(color, BASE[region], max(0.0, 1 - opacity * 1.55))
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    # sky: horizontal wave-band field, colour by y band, long sweeps
    sky_bands = [(C["cream"], C["orange"]), (C["red"], C["orange"]),
                 (C["red2"], C["cream"]), (C["yellow"], C["red"]),
                 (C["red"], C["red2"]), (C["yellow"], C["orange"])]
    for _ in range(950):
        y = r() * 148; x = -16 + r() * 290; ln = 80 + r() * 110
        band = min(int(y / 25), 5)
        col = sky_bands[band][0] if r() < 0.72 else sky_bands[band][1]
        if r() < 0.012: col = C["teal"]
        pts = [(x + ln * i / 6, y + 8 * math.sin((x + ln * i / 6) / 58 + band))
               for i in range(7)]
        add("sky", pts, col, 2.4 if col == C["teal"] else (5.0 if r() < 0.5 else 6.6), 0.52)

    # fjord: same field, smaller amplitude; colour by position
    fjord_pal = [C["fjord"], C["fjord_mid"], C["hill"], C["fjord_light"]]
    for _ in range(1150):
        y = 132 + r() * 150; x = -16 + r() * 290; ln = 70 + r() * 100
        in_water = ((x + ln / 2 - 104) / 70) ** 2 + ((y - 190) / 22) ** 2 < 1
        if in_water:
            ln *= 0.55
            col = [C["water_yel"], C["water_pale"], C["fjord_light"], C["fjord_mid"]][int(r() * 4)]
        elif x > 210:
            col = fjord_pal[int(r() * 3)]
        else:
            col = fjord_pal[int(r() * 4)]
        pts = [(x + ln * i / 6, y + 3 * math.sin((x + ln * i / 6) / 46))
               for i in range(7)]
        add("fjord", pts, col, 4.4 if r() < 0.5 else 5.8, 0.56)

    # shore: contour arcs around a centre left of the slope
    shore_pal = ["#5c6055", "#3f4a44", C["shore_dark"], "#2f4f47", "#96967e"]
    placed = 0
    while placed < 1150:  # uniform points in the slope, stroke along arc
        x = 238 + r() * 116; y = 198 + r() * 152
        bx = 250 + max(0.0, 242 - y) * 0.45
        if x < bx or y > rail_y(x) + 4:
            continue
        rad = math.hypot(x - 92, y - 332)
        a0 = math.atan2(y - 332, x - 92)
        sweep = (58 + r() * 62) / rad
        pts = [(92 + rad * math.cos(a0 + sweep * (i / 6 - 0.5)),
                332 + rad * math.sin(a0 + sweep * (i / 6 - 0.5)))
               for i in range(7)]
        add("shore", pts, shore_pal[int(r() * 5)], 5.2, 0.7)
        placed += 1

    # deck: strokes along rays from the vanishing point
    deck_pal = [C["deck"], C["deck_dark"], "#93805f", "#6d5942", "#6a6258"]
    for _ in range(680):
        bx = r() * 205; t = 0.18 + r() * 0.7
        x = VP[0] + (bx - VP[0]) * t; y = VP[1] + (472 - VP[1]) * t
        dx, dy = bx - x, 472 - y; ln = math.hypot(dx, dy) or 1
        seg = 34 + r() * 46
        pts = [(x + dx / ln * seg * i / 4, y + dy / ln * seg * i / 4)
               for i in range(5)]
        add("deck", pts, deck_pal[int(r() * 5)], 3.8, 0.6)

    # fence: strokes parallel to the rail
    fence_pal = [C["fence"], C["fence_mid"], "#32241a", "#8a4f2c", "#6d5136"]
    ang = math.atan2(338 - 194, 352 - 14)
    for _ in range(540):
        x = 16 + r() * 280; y = rail_y(x) + 6 + r() * 105
        ln = 44 + r() * 66
        pts = [(x + ln * math.cos(ang) * i / 4, y + ln * math.sin(ang) * i / 4)
               for i in range(5)]
        col = fence_pal[int(r() * 4)] if r() < 0.92 else fence_pal[4]
        add("fence", pts, col, 4.4, 0.6)

    # body: vertical sine folds
    for _ in range(560):
        x = 152 + r() * 90; y = 312 + r() * 110; ln = 42 + r() * 66
        pts = [(x + 3.4 * math.sin(i * 1.15 + x * 0.35), y + ln * i / 6)
               for i in range(7)]
        add("body", pts, [C["body"], C["body"], C["body2"], C["body_brown"],
                          "#23232e"][int(r() * 5)], 4.4, 0.56)

    # face: low-contrast flat field, ellipse-tangent fine strokes
    for _ in range(300):
        a = r() * 2 * math.pi; d = math.sqrt(r()) * 0.94
        x = 201 + 23 * d * math.cos(a); y = 269 + 39 * d * math.sin(a)
        dx, dy = -math.sin(a), math.cos(a)
        pts = [(x + dx * i * 3.4, y + dy * i * 3.4) for i in range(3)]
        add("face", pts, [C["face"], C["face_light"], C["face_shadow"]][int(r() * 3)],
            1.4, 0.3)

    # red strip: vertical streaks
    for _ in range(150):
        x = 352 + r() * 27; y = r() * 400; ln = 40 + r() * 70
        pts = [(x + math.sin(i * 1.3 + x) * 1.4, y + ln * i / 4) for i in range(5)]
        add("strip", pts, [C["strip"], C["strip_dark"], "#a86a50"][int(r() * 3)],
            3.6, 0.6)

    def render(g):
        return "".join(f'<path d="{" ".join(v)}" fill="none" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>'
                       for (c, w), v in g.items())
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}">', DEFS,
        f'<rect width="{W}" height="{H}" fill="{C["sky_pale"]}"/>',
        sky(), fjord(), bridge(), bg_people(), figure(),
        f'<g clip-path="url(#skyreg)">{render(groups["sky"])}</g>',
        f'<g clip-path="url(#fjordreg)">{render(groups["fjord"])}</g>',
        f'<g clip-path="url(#shorereg)">{render(groups["shore"])}</g>',
        f'<g clip-path="url(#deckreg)">{render(groups["deck"])}</g>',
        f'<g clip-path="url(#fencereg)">{render(groups["fence"])}</g>',
        bridge(rails_only=True), bg_people(),
        f'<path d="{BODY}" fill="{C["body"]}"/>',
        f'<g clip-path="url(#bodyreg)">{render(groups["body"])}</g>',
        figure(head_only=True),
        f'<g clip-path="url(#facereg)">{render(groups["face"])}</g>',
        face(detail=True, features_only=True),
        strip(),
        f'<g clip-path="url(#stripreg)">{render(groups["strip"])}</g>',
        signature(detail=True), '</svg>'])

if __name__ == "__main__":
    for name, svg in [("tier1.svg", tier(False)), ("tier2.svg", tier(True)),
                      ("tier3.svg", tier3())]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        n = svg.count("M") + sum(svg.count(f"<{t}") for t in
                                 ("circle", "ellipse", "rect", "polygon", "polyline"))
        print(name, "subpaths~", n, "bytes", len(svg))
