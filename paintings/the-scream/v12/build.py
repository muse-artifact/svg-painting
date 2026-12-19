#!/usr/bin/env python3
"""The Scream (1893) v12 redraw, tiers 1-3, per painting-to-svg-method.md v12.

Source image: gallery original.jpg 1100x1366. The red strip at the right
edge (x>=~1020, a frame/board edge in the photo) is cropped out, so the
canvas is 380 x round(380*1366/1020) = 380x509. Coordinates grid-measured
on the original, x scaled by 380/0.927, y by 509. Colors sampled then
saturation-raised (aged, greyish source).

v12 improvements over the previous version:
- face: skull-like pinched temples, long narrow jaw, asymmetric cheeks,
  raised eye discs with crescent shadow, cheek hollows, tilted mouth
  (no symmetric ellipse + dot eyes icon look)
- railing perspective: rails converge to a vanishing point at left,
  post spacing/width grow geometrically toward the viewer, deck plank
  lines converge to the same point
- right-edge red strip removed (cropped, scene runs to the edge)
- background figures softened (blur filter, low contrast, no hard outline)
- signature per text grading: tier1 simplified stroke block, tier2
  visually traced letterforms, tier3 reuses tier2 shape as fixed shape
"""
import math, os

W, H = 380, 509
OUT = os.path.dirname(os.path.abspath(__file__))
C = dict(sky_pale="#c7ad7f", red="#a83c26", red2="#b04a2c", orange="#c06a34",
         yellow="#cf9a3e", teal="#4f857c", fjord="#2e4468", fjord_mid="#4a648c",
         fjord_light="#93a7bd", water_yel="#c8a452", shore="#6e7062",
         shore_dark="#3c4148", deck="#977c58", deck_dark="#63503c",
         rail="#3a2e26", rail_light="#d9a84a", rail_mid="#5e4630",
         face="#c2a878", face_shadow="#ab8f5e", hollow="#7d6642",
         dark="#4a3a28", body="#262b3d", body2="#39435e", people="#232c42",
         sig="#8a4a34")

DEFS = ('<defs>'
        '<filter id="soft" x="-60%" y="-60%" width="220%" height="220%">'
        '<feGaussianBlur stdDeviation="2.6"/></filter>'
        '<filter id="soft2" x="-60%" y="-60%" width="220%" height="220%">'
        '<feGaussianBlur stdDeviation="1.6"/></filter>'
        '<clipPath id="skyreg"><rect width="380" height="158"/></clipPath>'
        '<clipPath id="fjordreg"><path d="M0 150 C70 138 150 132 230 128 '
        'C300 124 350 122 380 126 L380 210 C330 196 280 210 240 232 '
        'C190 258 120 262 60 252 C30 246 10 238 0 232 Z"/></clipPath>'
        '<clipPath id="shorereg"><path d="M380 126 L380 509 L300 509 '
        'C292 420 282 340 262 282 C250 246 238 232 240 232 '
        'C280 210 330 196 380 210 Z"/></clipPath>'
        '<clipPath id="deckreg"><path d="M0 208 L24 206 L310 402 L258 509 '
        'L0 509 Z"/></clipPath>'
        '<clipPath id="bodyreg"><path d="M172 340 C162 380 168 420 164 460 '
        'L166 509 L258 509 C260 470 254 430 256 392 C257 368 254 350 248 338 '
        'C238 324 228 316 216 315 C200 314 182 326 172 340 Z"/></clipPath>'
        '<clipPath id="facereg"><path d="M186 258 C188 240 202 230 218 231 '
        'C236 232 247 244 248 262 C249 278 244 292 238 306 '
        'C233 318 228 326 219 327 C209 328 202 320 197 308 '
        'C191 294 184 276 186 258 Z"/></clipPath>'
        '</defs>')

# ---- sky: wavy horizontal bands -------------------------------------------
def sky(detail=False):
    bands = [(16, C["red"], 20), (38, C["orange"], 17), (60, C["red2"], 22),
             (84, C["yellow"], 15), (102, C["orange"], 17), (120, C["red"], 20),
             (138, C["yellow"], 14)]
    s = [f'<rect width="{W}" height="158" fill="{C["sky_pale"]}"/>']
    for i, (y, col, w) in enumerate(bands):
        ph = i * 7
        s.append(f'<path d="M-6 {y} C80 {y-15+ph%9} 170 {y+13} 260 {y-6} '
                 f'C320 {y-16} 360 {y-10} 386 {y-14}" fill="none" stroke="{col}" '
                 f'stroke-width="{w}" stroke-linecap="round"/>')
        if detail:
            s.append(f'<path d="M-6 {y+9} C90 {y-3} 190 {y+19} 290 {y+3} '
                     f'C330 {y-3} 365 {y+1} 386 {y-4}" fill="none" stroke="{col}" '
                     f'stroke-width="3" stroke-dasharray="17 7" '
                     f'stroke-linecap="round" opacity="0.7"/>')
    if detail:
        s.append(f'<path d="M26 30 C90 22 160 28 235 20" fill="none" '
                 f'stroke="{C["teal"]}" stroke-width="4.5" stroke-linecap="round" opacity="0.75"/>')
        s.append(f'<path d="M120 96 C180 90 250 96 320 88" fill="none" '
                 f'stroke="{C["teal"]}" stroke-width="3.5" stroke-linecap="round" opacity="0.55"/>')
    return "".join(s)

# ---- fjord + right shore slope --------------------------------------------
def fjord(detail=False):
    s = [f'<rect y="120" width="{W}" height="{H-120}" fill="{C["shore"]}"/>',
         # dark far hills / fjord body
         f'<path d="M0 150 C70 138 150 132 230 128 C300 124 350 122 380 126 '
         f'L380 210 C330 196 280 210 240 232 C190 258 120 262 60 252 '
         f'C30 246 10 238 0 232 Z" fill="{C["fjord"]}"/>',
         # pale water band, left
         f'<path d="M0 164 C70 156 170 154 258 160 C230 176 190 190 140 196 '
         f'C90 202 34 200 0 194 Z" fill="{C["fjord_light"]}" opacity="0.75"/>'
         f'<path d="M0 196 C60 206 150 208 215 200 C160 222 70 228 0 220 Z" '
         f'fill="{C["fjord_mid"]}" opacity="0.8"/>',
         f'<path d="M14 196 C80 186 170 186 232 196 C180 214 96 220 40 212 '
         f'C24 209 14 203 14 196 Z" fill="{C["water_yel"]}" opacity="0.55"/>',
         # right shore slope (pale, sweeping curve)
         f'<path d="M380 205 C330 200 288 216 262 252 C282 330 294 420 300 509 '
         f'L380 509 Z" fill="{C["shore"]}"/>',
         f'<path d="M380 205 C330 200 288 216 262 252 C270 300 280 360 286 420 '
         f'C268 350 256 292 252 258 C282 224 330 208 380 205 Z" '
         f'fill="{C["shore_dark"]}" opacity="0.45"/>']
    if detail:
        s.append(f'<path d="M120 232 C190 214 270 206 340 196 C290 226 210 244 '
                 f'150 246 C128 246 114 240 120 232 Z" fill="{C["fjord_mid"]}" opacity="0.55"/>')
        s.append(f'<path d="M230 168 C290 158 340 156 378 162 C340 180 280 186 '
                 f'240 182 C226 180 220 172 230 168 Z" fill="{C["fjord_mid"]}" opacity="0.5"/>')
        for i, y in enumerate(range(170, 248, 11)):  # water shimmer
            x0 = (i * 37) % 60
            s.append(f'<path d="M{x0} {y} C{x0+80} {y-6-(i%3)*2} {x0+170} {y+5} '
                     f'{min(x0+250,376)} {y-4}" fill="none" '
                     f'stroke="{C["fjord_light"] if i % 2 else C["water_yel"]}" '
                     f'stroke-width="2.2" stroke-dasharray="{11+(i*3)%17} {5+i%6}" '
                     f'stroke-linecap="round" opacity="0.45"/>')
        for i in range(6):  # shore contour arcs following the slope
            x = 368 - i * 15
            s.append(f'<path d="M{x} {214+i*10} C{x-34} {268+i*12} {x-40} {350+i*14} '
                     f'{x-26} 505" fill="none" stroke="{C["shore_dark"] if i%3 else C["teal"]}" '
                     f'stroke-width="2.4" stroke-dasharray="34 9" opacity="0.5"/>')
        # two small boats on the pale water
        for bx in (128, 152):
            s.append(f'<path d="M{bx-9} 188 L{bx+9} 188 L{bx+5} 192 L{bx-5} 192 Z" '
                     f'fill="{C["fjord"]}"/>'
                     f'<path d="M{bx} 188 L{bx} 180 M{bx+4} 188 L{bx+4} 182" '
                     f'stroke="{C["fjord"]}" stroke-width="1.6"/>')
    return "".join(s)

# ---- bridge deck + railing (one-point perspective) ------------------------
VP = (6, 202)          # vanishing point, far left
RAIL_END = (384, 452)  # top rail exits right edge
def rail_y(x):         # top-rail centreline y at x
    return VP[1] + (RAIL_END[1] - VP[1]) * (x - VP[0]) / (RAIL_END[0] - VP[0])

def bridge(detail=False, rails_only=False):
    s = [] if rails_only else [
         f'<path d="M0 208 L24 206 L310 402 L258 509 L0 509 Z" fill="{C["deck"]}"/>',
         # shaded strip of deck along the railing
         f'<path d="M24 206 L310 402 L258 509 L196 509 C180 420 120 300 52 232 Z" '
         f'fill="{C["deck_dark"]}" opacity="0.5"/>',
         # dark structure below the rail, right of the figure
         f'<path d="M238 356 L384 452 L384 509 L286 509 C268 458 252 406 238 356 Z" '
         f'fill="{C["rail"]}"/>']
    if detail and not rails_only:  # deck plank lines converging to VP
        for bx in range(4, 262, 34):
            s.append(f'<path d="M{VP[0]+14} {VP[1]+16} L{bx} 509" fill="none" '
                     f'stroke="{C["deck_dark"]}" stroke-width="1.8" opacity="0.45"/>')
    # rails: top (lit), mid, low -- all converge toward VP, widths grow
    for dy, col, w0, w1 in [(0, C["rail_light"], 3, 13), (26, C["rail"], 2.5, 11),
                            (56, C["rail_mid"], 2, 9)]:
        s.append(f'<path d="M{VP[0]+16} {rail_y(VP[0]+16)+dy*0.25:.0f} '
                 f'L{RAIL_END[0]} {RAIL_END[1]+dy}" fill="none" stroke="{col}" '
                 f'stroke-width="{(w0+w1)/2:.0f}" stroke-linecap="round"/>')
    # posts: spacing and width grow geometrically toward viewer
    t, x = 0.0, 30.0
    while x < 372:
        y = rail_y(x)
        hgt = 26 + (x - 30) * 0.30
        wid = 3 + (x - 30) * 0.035
        s.append(f'<path d="M{x:.0f} {y-2:.0f} L{x:.0f} {y+hgt:.0f}" fill="none" '
                 f'stroke="{C["rail"]}" stroke-width="{wid:.1f}" stroke-linecap="round"/>')
        x += 26 + (x - 30) * 0.34
    if detail and not rails_only:  # panel diagonals below rail, right side
        for x in (262, 306, 348):
            y = rail_y(x)
            s.append(f'<path d="M{x} {y+58:.0f} L{x+34} 505" fill="none" '
                     f'stroke="#241c16" stroke-width="5" opacity="0.7"/>')
    if detail:  # lit edge on near posts + diagonal brace shadows
        for x in (196, 268, 352):
            y = rail_y(x)
            s.append(f'<path d="M{x+5} {y+4:.0f} L{x+5} {y+52+(x-196)*0.2:.0f}" fill="none" '
                     f'stroke="{C["rail_light"]}" stroke-width="2.4" opacity="0.7"/>')
    return "".join(s)

# ---- background figures: soft, low contrast -------------------------------
def bg_people(detail=False):
    s = []
    for x, y, h, wdt in [(14, 176, 86, 11), (38, 180, 92, 13)]:
        s.append(f'<g filter="url(#soft)" opacity="0.88">'
                 f'<ellipse cx="{x}" cy="{y}" rx="{wdt*0.55:.0f}" ry="10" fill="{C["people"]}"/>'
                 f'<path d="M{x-wdt} {y+8} C{x-wdt-2} {y+h*0.5:.0f} {x-wdt+1} {y+h*0.8:.0f} '
                 f'{x-wdt+3} {y+h} L{x-2} {y+h} L{x} {y+h*0.72:.0f} L{x+3} {y+h} '
                 f'L{x+wdt-2} {y+h} C{x+wdt} {y+h*0.6:.0f} {x+wdt} {y+22} {x+wdt-3} {y+8} '
                 f'C{x+4} {y+2} {x-5} {y+2} {x-wdt} {y+8} Z" fill="{C["people"]}"/></g>')
    if detail:  # faint rim light so they read as figures, not blobs
        s.append(f'<path d="M49 190 C51 220 51 248 49 268" fill="none" '
                 f'stroke="{C["fjord_light"]}" stroke-width="2" opacity="0.5" '
                 f'filter="url(#soft2)"/>')
    return "".join(s)

# ---- main figure -----------------------------------------------------------
HEAD = ('M186 258 C188 240 202 230 218 231 C236 232 247 244 248 262 '
        'C249 278 244 292 238 306 C233 318 228 326 219 327 '
        'C209 328 202 320 197 308 C191 294 184 276 186 258 Z')
BODY = ('M172 340 C162 380 168 420 164 460 C162 480 164 496 166 509 '
        'L258 509 C260 470 254 430 256 392 C257 368 254 350 248 338 '
        'C238 324 228 316 216 315 C200 314 182 326 172 340 Z')

def face(detail=False):
    """Skull-like asymmetric head: broad cranium, pinched temples, long jaw.
    Left cheek fuller, right side straighter; eyes are raised discs with
    crescent shadow, not dots; mouth a tilted oval."""
    s = [f'<path d="{HEAD}" fill="{C["face"]}"/>',
         # right-side shadow, following the straighter contour
         f'<path d="M232 238 C243 246 248 258 247 274 C246 292 240 308 232 318 '
         f'C238 292 238 262 232 238 Z" fill="{C["face_shadow"]}" opacity="0.65"/>',
         # cheek hollows (soft)
         f'<ellipse cx="199" cy="296" rx="8" ry="13" fill="{C["hollow"]}" '
         f'opacity="0.45" filter="url(#soft2)" transform="rotate(12 199 296)"/>',
         f'<ellipse cx="235" cy="293" rx="6" ry="11" fill="{C["hollow"]}" '
         f'opacity="0.5" filter="url(#soft2)" transform="rotate(-10 235 293)"/>',
         # brow ridge shadow arcs
         f'<path d="M192 266 C196 260 206 259 211 264" fill="none" '
         f'stroke="{C["hollow"]}" stroke-width="2.4" opacity="0.6" stroke-linecap="round"/>',
         f'<path d="M224 263 C229 258 237 258 241 262" fill="none" '
         f'stroke="{C["hollow"]}" stroke-width="2.2" opacity="0.6" stroke-linecap="round"/>',
         # eye discs: pale raised roundels, crescent shadow, offset pupil
         f'<circle cx="201" cy="275" r="6.4" fill="#d8c08e"/>',
         f'<path d="M195.5 279 A6.4 6.4 0 0 0 206.5 279 A7.6 7.6 0 0 1 195.5 279 Z" '
         f'fill="{C["hollow"]}" opacity="0.75"/>',
         f'<circle cx="203" cy="272.5" r="1.3" fill="{C["dark"]}"/>',
         f'<circle cx="232" cy="272" r="5.4" fill="#d3ba88"/>',
         f'<path d="M227.4 275.6 A5.4 5.4 0 0 0 236.6 275.6 A6.4 6.4 0 0 1 227.4 275.6 Z" '
         f'fill="{C["hollow"]}" opacity="0.8"/>',
         f'<circle cx="230.4" cy="270" r="1.2" fill="{C["dark"]}"/>',
         # nostrils, asymmetric; faint nose bridge lines
         f'<ellipse cx="212" cy="290" rx="2.1" ry="2.8" fill="{C["dark"]}" opacity="0.85"/>',
         f'<ellipse cx="221" cy="289" rx="1.7" ry="2.3" fill="{C["dark"]}" opacity="0.85"/>',
         f'<path d="M209 276 C208 282 209 286 210 289 M224 274 C225 280 224 285 223 288" '
         f'fill="none" stroke="{C["hollow"]}" stroke-width="1.5" opacity="0.55"/>',
         # mouth: tilted oval, dark interior, lit rim on lower-left
         f'<g transform="rotate(7 217 307)">'
         f'<ellipse cx="217" cy="307" rx="6.4" ry="11.5" fill="#5a4030"/>'
         f'<ellipse cx="217" cy="308" rx="4.2" ry="9" fill="#3c2a20"/>'
         f'<path d="M211 300 A7 13 0 0 0 216 320" fill="none" stroke="#e8d8ae" '
         f'stroke-width="1.8" opacity="0.8"/></g>',
         # chin / jaw shadow under mouth
         f'<path d="M205 322 C212 328 224 328 231 321" fill="none" '
         f'stroke="{C["hollow"]}" stroke-width="2" opacity="0.5" stroke-linecap="round"/>']
    if detail:  # cranium highlight sweep + temple pinch shading
        s.append(f'<path d="M196 248 C206 238 224 236 236 244" fill="none" '
                 f'stroke="#e2cd9c" stroke-width="2.6" opacity="0.6" stroke-linecap="round"/>')
        s.append(f'<path d="M188 272 C190 284 194 296 199 305" fill="none" '
                 f'stroke="{C["face_shadow"]}" stroke-width="2.4" opacity="0.7"/>')
    return "".join(s)

def hands(detail=False):
    """Long pale hands pressed to cheeks, merging into the face contour;
    left hand longer, right hand narrower (asymmetry)."""
    s = [f'<path d="M190 252 C181 258 177 272 179 290 C181 310 186 332 191 348 '
         f'C194 356 201 356 203 348 C205 330 203 306 200 286 C198 270 196 258 190 252 Z" '
         f'fill="#b39868"/>'
         f'<path d="M199 262 C202 288 204 318 203 346" fill="none" '
         f'stroke="{C["hollow"]}" stroke-width="2.2" opacity="0.65"/>',
         f'<path d="M244 250 C252 257 255 271 253 288 C251 306 247 326 243 340 '
         f'C240 348 234 347 233 339 C232 322 234 300 237 282 C239 268 240 256 244 250 Z" '
         f'fill="#a98c5c"/>'
         f'<path d="M235 260 C233 286 232 314 233 338" fill="none" '
         f'stroke="{C["hollow"]}" stroke-width="2" opacity="0.65"/>']
    if detail:  # finger separations, faint
        s.append(f'<path d="M188 268 C187 292 189 318 193 340 M195 264 C195 290 197 316 199 338" '
                 f'fill="none" stroke="{C["hollow"]}" stroke-width="1.4" opacity="0.55"/>')
        s.append(f'<path d="M246 266 C247 290 245 314 242 334" fill="none" '
                 f'stroke="{C["hollow"]}" stroke-width="1.4" opacity="0.6"/>')
    return "".join(s)

def figure(detail=False, head_only=False):
    body = f'<path d="{BODY}" fill="{C["body"]}"/>'
    arms = (f'<path d="M180 354 C172 324 174 294 184 266" fill="none" '
            f'stroke="#1e2438" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M242 352 C249 322 248 294 240 266" fill="none" '
            f'stroke="#1e2438" stroke-width="9" stroke-linecap="round"/>'
            # pale neck triangle below chin
            f'<path d="M206 324 L228 323 L217 340 Z" fill="{C["face_shadow"]}"/>')
    if head_only:
        return arms + hands(detail) + face(detail)
    s = body + arms + hands(detail) + face(detail)
    if detail:
        for i, x in enumerate((184, 197, 206, 221, 233, 246)):  # wavy body folds
            s += (f'<path d="M{x} 352 C{x-8} 402 {x+8} 452 {x-4} 505" fill="none" '
                  f'stroke="{C["body2"] if i % 2 else "#171c2c"}" stroke-width="3.2" '
                  f'stroke-linecap="round" opacity="0.7"/>')
    return s

# ---- signature: tier1 simplified block, tier2 traced letterforms ----------
def signature(detail=False):
    if not detail:  # tier1: position/colour block only, no letterforms
        return (f'<path d="M18 496 C34 490 58 490 76 494" fill="none" '
                f'stroke="{C["sig"]}" stroke-width="3" stroke-linecap="round" opacity="0.8"/>')
    # tier2/3 fixed shape: visually traced cursive "E Munch 1893", bottom-left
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
    inner = "".join(f'<path d="{d}" fill="none" stroke="{C["sig"]}" stroke-width="1.9" '
                    f'stroke-linecap="round"/>' for d in strokes)
    # strokes drawn at y~488-507; scale down to original's small signature
    return f'<g transform="translate(6 108) scale(0.78)" opacity="0.55">{inner}</g>'

def tier(detail=False):
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}">', DEFS,
        f'<rect width="{W}" height="{H}" fill="{C["sky_pale"]}"/>',
        sky(detail), fjord(detail), bridge(detail), bg_people(detail),
        figure(detail), signature(detail), '</svg>'])

# ---- tier 3: rule-generated strokes ---------------------------------------
class RNG:  # Park-Miller, fixed seed
    def __init__(self, seed=1893): self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

def tier3():
    """Generators (5.4/5.5): horizontal wave-band field (sky, fjord);
    contour-parallel arcs (shore slope); VP-converging strokes (deck);
    vertical sine folds (body); ellipse-tangent low-contrast (face).
    Fixed shapes on top: hands, face, signature (tier2 shapes)."""
    r = RNG()
    groups = {k: {} for k in ("sky", "fjord", "shore", "deck", "body", "face")}
    def add(region, pts, color, width):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    sky_pal = [C["red"], C["orange"], C["yellow"], C["red2"], C["sky_pale"], C["teal"]]
    for _ in range(1900):  # sky wave bands, colour by band
        y = r() * 150; x = r() * W; band = int(y / 21)
        col = sky_pal[band % 5] if r() < 0.84 else sky_pal[int(r() * 6)]
        pts = [(x + i * 11, y + math.sin((x + i * 11) / 48 + band * 1.3) * 4.2)
               for i in range(5)]
        add("sky", pts, col, 3.0 if r() < 0.5 else 4.2)

    fjord_pal = [C["fjord"], "#3d587e", "#7d94b0", "#b39658", "#4c668c"]
    for _ in range(1500):  # fjord shimmer, paler at left
        y = 128 + r() * 118; x = r() * W
        col = fjord_pal[int(r() * 5)] if x > 120 else fjord_pal[2 + int(r() * 3)]
        pts = [(x + i * 10, y + math.sin((x + i * 10) / 40) * 2.6) for i in range(5)]
        add("fjord", pts, col, 2.8)

    shore_pal = ["#6e7062", "#7f8172", "#4a4e52", "#5d7a72", "#62665c"]
    for _ in range(1100):  # shore slope contour arcs
        t = r(); x = 252 + r() * 126; y = 205 + t * 300
        pts = [(x + math.sin(i * 1.1 + t * 9) * 3.2, y + i * 8) for i in range(5)]
        add("shore", pts, shore_pal[int(r() * 5)], 2.8)

    deck_pal = [C["deck"], C["deck_dark"], "#ac9068", "#7d6750", "#7d6750"]
    for _ in range(540):  # deck strokes converging toward VP
        bx = r() * 258; t = 0.25 + r() * 0.75
        x = VP[0] + 14 + (bx - VP[0] - 14) * t
        y = VP[1] + 16 + (509 - VP[1] - 16) * t
        dx, dy = bx - x, 509 - y
        ln = math.hypot(dx, dy) or 1
        pts = [(x + dx / ln * i * 9, y + dy / ln * i * 9) for i in range(5)]
        add("deck", pts, deck_pal[int(r() * 5)], 3.0)

    for _ in range(650):  # body vertical sine folds
        x = 168 + r() * 90; y = 336 + r() * 158
        pts = [(x + math.sin(i * 1.2 + x * 0.4) * 3.0, y + i * 9) for i in range(5)]
        add("body", pts, ["#2e3752", "#39435e", "#1a2034"][int(r() * 3)], 3.0)

    for _ in range(420):  # face: ellipse-tangent, low contrast, fine width
        a = r() * 2 * math.pi; d = math.sqrt(r()) * 0.95
        x = 217 + 29 * d * math.cos(a); y = 279 + 46 * d * math.sin(a)
        dx, dy = -math.sin(a), math.cos(a)
        pts = [(x + dx * i * 3.2, y + dy * i * 3.2) for i in range(3)]
        add("face", pts, [C["face"], "#d8c08e", C["face_shadow"]][int(r() * 3)], 1.5)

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
        bridge(rails_only=True), bg_people(),  # rails/posts above strokes
        figure(),                       # body base back above deck strokes
        f'<g clip-path="url(#bodyreg)">{render(groups["body"])}</g>',
        figure(head_only=True),         # fixed hands/face base
        f'<g clip-path="url(#facereg)" opacity="0.55">{render(groups["face"])}</g>',
        face(detail=True),              # fixed facial features last
        signature(detail=True), '</svg>'])

if __name__ == "__main__":
    for name, svg in [("tier1.svg", tier(False)), ("tier2.svg", tier(True)),
                      ("tier3.svg", tier3())]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        # subpath count: M commands + basic shapes
        n = svg.count("M") + sum(svg.count(f"<{t}") for t in
                                 ("circle", "ellipse", "rect", "polygon"))
        print(name, "subpaths~", n, "bytes", len(svg))
