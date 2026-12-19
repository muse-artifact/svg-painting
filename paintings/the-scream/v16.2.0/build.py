#!/usr/bin/env python3
"""The Scream (1893) v16.2.0 redraw, tiers 1-3, per painting-to-svg-method.md v16.2.0.

Source image: gallery-split/multifile/assets/the-scream/original.jpg
(1100x1366), uncropped; canvas 380x472; red board strip x>=352 kept.
Feature table + portrait appendix: features.md in this directory.

Techniques from the 1.4 lookup: horizontal wave-band field (sky,
fjord), contour arcs (shore slope), VP-converging strokes (deck),
rail-parallel strokes (fence panel), vertical sine folds (body),
low-contrast flat field (face). Broken edges: expanded clips, strokes
may overflow. Coarse grain (1.4): stroke width >=3, long sweeps,
opened colour steps. No gradients, no semi-transparent overlay, no
blur anywhere (guide 4/5.1): soft transitions are opaque pre-mixed
colours + stroke density.

Gaze (1.2/1.5 dual-coordinate, face crop enlarged, brow/hair masked):
viewer-left eye disc centre (186,262), pupil centred in disc;
viewer-right eye disc centre (211,261), pupil centred (the dark mark
at ~(210,264) is a crack, not a pupil). Viewer coordinates: pupils
centred, no clock offset, gaze straight at viewer. Figure's own
coordinates: looking straight forward out of the picture, neither to
her/his own left nor right. Face x173-229, top y231, chin y307;
nostrils (196,272)/(204,271); mouth oval centre (199,288), 12x19.
Rail measured to (352,418) at the right edge (v14 ended at y338,
too shallow); shore slope therefore runs down to the rail.
Colours: median pixel samples from original.jpg, saturation raised
moderately for age greying.
Transparency判定 (16.2.0 1.4/5.1): no transparent material.
Thin paint showing ground, sky/fjord colour, water reflection and
shadow are explicitly not transparent material; no occluded complete
form can be named, so no semi-transparent overlay is used anywhere.
Form shaping: opaque pre-mixed colour + stroke density (no single
gradient either; colour bands are the colour surface itself).
Review-return revision: banded fjord field, broken pale-water expanse
(no clean oval), shore arcs parallel to the boundary, multiple parallel
sub-rails + VP deck diagonals in every tier, narrowed hands with cheek
boundary lines and filled forearms elbow-to-wrist, signature moved to
the bottom-left corner and enlarged.
"""
import math, os

W, H, SCENE = 380, 472, 352
OUT = os.path.dirname(os.path.abspath(__file__))
C = dict(beige="#b39c7a", cream="#c3ab84", red="#8f4230", red2="#9a5138",
         orange="#9c6a42", yellow="#ad843f", teal="#5d7268",
         hill="#4a4d5c", fjord="#3e465c", fjord_mid="#4d566c",
         fjord_light="#7c8698", water_yel="#a0824e", water_pale="#b39d72",
         shore="#4f5249", shore_mid="#7a7666", shore_dark="#4e5348",
         deck="#6d5c48", deck_dark="#5f4d3a", deck_light="#9c8668",
         fence="#463528", fence_mid="#574231", rail_lit="#a8843f",
         face="#a89066", face_light="#c2aa7a", face_shadow="#9f875c",
         hollow="#7c6540", dark="#382c20", body="#47434a", body2="#5a5a68",
         body_brown="#524236", people="#363842", strip="#98563f",
         strip_dark="#7d4432", sig="#6b3a24")

def mix(a, b, t):
    pa = [int(a[i:i+2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(pa[i] + (pb[i]-pa[i])*t) for i in range(3))

# ---- measured geometry -------------------------------------------------------
# rail: (38,198) -> (352,418); fence panel below it, deck to its left/below
def rail_y(x):
    return 198 + (418 - 198) * (x - 38) / (352 - 38)

FENCE = ("M38 198 L352 418 L352 472 L228 472 C185 405 112 292 56 226 "
         "C48 214 42 205 38 198 Z")
DECK = ("M0 206 L38 198 C42 205 48 214 56 226 C112 292 185 405 228 472 "
        "L0 472 Z")
# shore slope: left boundary arc from right edge down to the rail
SHORE = ("M352 178 C332 196 312 218 297 244 C284 266 276 288 278 308 "
         "C280 330 284 348 288 360 L352 418 Z")
FJORD = ("M0 140 C70 130 150 126 215 128 C270 130 318 140 352 152 "
         "L352 178 C332 196 312 218 297 244 C284 266 276 288 278 308 "
         "C272 330 280 348 288 360 L150 280 C100 252 45 224 0 208 Z")
BODY = ("M158 328 C150 360 156 402 150 472 L240 472 C243 428 237 390 240 352 "
        "C241 330 230 315 213 309 C193 303 166 312 158 328 Z")
HEAD = ("M173 258 C174 241 186 230 201 230 C217 230 229 242 230 259 "
        "C229 277 223 295 213 305 C207 311 196 311 190 304 "
        "C180 293 173 276 173 258 Z")

DEFS = ('<defs>'
        '<clipPath id="skyreg"><rect width="352" height="152"/></clipPath>'
        f'<clipPath id="fjordreg"><path d="{FJORD}" transform="translate(0 -5)"/></clipPath>'
        f'<clipPath id="shorereg"><path d="{SHORE}" transform="translate(-3 -2)"/></clipPath>'
        f'<clipPath id="deckreg"><path d="{DECK}"/></clipPath>'
        f'<clipPath id="fencereg"><path d="{FENCE}"/></clipPath>'
        f'<clipPath id="bodyreg"><path d="{BODY}"/></clipPath>'
        f'<clipPath id="facereg"><path d="{HEAD}"/></clipPath>'
        '<clipPath id="stripreg"><rect x="350" width="30" height="472"/></clipPath>'
        '</defs>')

def sky_y(x, y, amp, phase):
    """Wave band centreline: sag in the middle, rise at both ends."""
    return y + amp * math.sin(x / 62 + phase) + 9 * math.exp(-((x - 185) / 135) ** 2) - x * 0.012

def wave_band(y, thick, amp, phase, color):
    top = " ".join(f"{x} {sky_y(x, y, amp, phase):.1f}" for x in range(-8, 361, 23))
    bot = " ".join(f"{x} {sky_y(x, y + thick, amp, phase + 0.45):.1f}"
                   for x in range(360, -9, -23))
    return f'<path d="M{top} L{bot} Z" fill="{color}"/>'

def sky(detail=False):
    s = [f'<rect width="{SCENE}" height="154" fill="{mix(C["cream"], C["beige"], 0.4)}"/>']
    bands = [(-16, 18, C["beige"]), (-4, 15, C["red"]), (9, 13, C["orange"]),
             (20, 12, mix(C["cream"], C["orange"], 0.35)), (30, 17, C["red2"]),
             (46, 12, mix(C["yellow"], C["cream"], 0.3)), (56, 16, C["red"]),
             (71, 11, C["yellow"]), (80, 15, C["orange"]),
             (94, 12, mix(C["cream"], C["yellow"], 0.4)), (104, 14, C["red2"]),
             (117, 11, C["yellow"]), (127, 12, mix(C["orange"], C["yellow"], 0.4))]
    for i, (y, t, col) in enumerate(bands):
        s.append(wave_band(y, t, 8.5 - i * 0.3, i * 1.05, mix(col, C["beige"], 0.26)))
    if detail:
        for y, col in [(16, C["teal"]), (38, C["teal"]), (88, C["teal"]),
                       (52, C["cream"]), (110, C["cream"]), (122, C["teal"])]:
            pts = " ".join(f"{x} {sky_y(x, y, 5, y):.1f}" for x in range(4, 350, 26))
            s.append(f'<polyline points="{pts}" fill="none" '
                     f'stroke="{mix(col, C["orange"], 0.45)}" stroke-width="3.0" '
                     f'stroke-linecap="round"/>')
    return "".join(s)

SHORE_B = [(352,172),(332,183),(310,201),(292,226),(278,252),(270,278),
           (270,304),(288,332),(312,362),(334,392),(350,416)]

def shore_arcs(detail=False):
    """Near-vertical wavy arcs down the shore slope (順形體), clipped."""
    offs = range(2, 84, 6) if detail else range(4, 82, 11)
    cols = ["#7d7a68", "#4c4f4a", "#686a5c", "#8a8672", "#454e4c", "#5f6054"]
    out = []
    for i, off in enumerate(offs):
        x0 = 270 + off
        top = 306 - off * 1.55
        bot = rail_y(x0) + 6
        pts = " ".join(f"{x0 + 7*math.sin((y-top)/46 + i*1.7):.0f} {y:.0f}"
                       for y in range(int(top), int(bot), 26))
        dash = f' stroke-dasharray="92 14 60 12" stroke-dashoffset="{i*29}"'
        out.append(f'<polyline points="{pts}" fill="none" stroke="{cols[i % 6]}" '
                   f'stroke-width="{4.4 if detail else 6.2}" stroke-linecap="round"{dash} '
                   f'clip-path="url(#shorereg)"/>')
    return "".join(out)

def water_broken(detail=False):
    """Pale water as a broad broken expanse: overlapping horizontal lens
    patches of shifting width/centre (no single oval outline), softer
    concentric arc segments over them, fjord strokes crossing the rim."""
    patches = [(14,154,212,188,mix(C["water_pale"], C["fjord"], 0.30)),
               (28,170,226,204,mix(C["water_yel"], C["fjord"], 0.24)),
               (48,148,192,174,mix(C["cream"], C["fjord"], 0.30))]
    out = []
    for x0, y0, x1, y1, col in patches:
        out.append(f'<path d="M{x0} {(y0+y1)/2:.0f} C{x0+34} {y0} {x1-34} {y0+1} {x1} {(y0+y1)/2:.0f} '
                   f'C{x1-40} {y1} {x0+38} {y1} {x0} {(y0+y1)/2:.0f} Z" fill="{col}"/>')
    for yy, x0, x1 in [(168,52,196),(176,36,214),(184,58,206),(192,44,198),(199,74,188)]:
        out.append(f'<path d="M{x0} {yy} C{x0+40} {yy-3} {x1-40} {yy+3} {x1} {yy}" fill="none" '
                   f'stroke="{mix(C["fjord"], C["water_pale"], 0.35)}" stroke-width="4.2" '
                   f'stroke-linecap="round" stroke-dasharray="52 18 34 22"/>')
    rings = []
    cols = [mix(C["water_yel"], C["water_pale"], 0.3),
            mix(C["fjord_light"], C["water_pale"], 0.55),
            mix(C["water_yel"], C["fjord"], 0.25),
            mix(C["fjord_mid"], C["water_pale"], 0.45)]
    for i, (rx, ry) in enumerate(rings):
        cx = 124 + (i % 3 - 1) * 7
        out.append(f'<ellipse cx="{cx}" cy="{182+(i%2)*3-1}" rx="{rx}" ry="{ry}" fill="none" '
                   f'stroke="{cols[i % 4]}" stroke-width="{3.8 if detail else 4.6}" '
                   f'stroke-dasharray="{30+i*17} {22+i*5} {78-i*8} {26+i*4}" '
                   f'stroke-dashoffset="{i*41}" transform="rotate(-2 {cx} 182)"/>')
    for d, col in [("M26 166 C66 160 118 159 166 164", C["fjord_mid"]),
                   ("M198 174 C218 178 230 187 234 196", C["hill"]),
                   ("M40 200 C82 207 140 208 190 202", C["fjord_light"]),
                   ("M60 182 C100 177 150 177 192 182", mix(C["fjord_mid"], C["water_pale"], 0.3))]:
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3.6" '
                   f'stroke-linecap="round" stroke-dasharray="44 20"/>')
    return "".join(out)

def fjord(detail=False):
    bands = []
    step = 10 if detail else 14
    cols = [C["fjord"], C["hill"], C["fjord_mid"], "#3a4256",
            mix(C["fjord_light"], C["fjord"], 0.35), C["fjord"]]
    for i, y in enumerate(range(124, 306, step)):
        bands.append(wave_band(y, step - 1.5, 3.2, i * 0.8, cols[i % 6]))
    s = [f'<path d="{FJORD}" fill="{C["fjord"]}"/>',
         f'<g clip-path="url(#fjordreg)">{"".join(bands)}</g>',
         # far hill strip and right hill dome over the bands, arc-hatched
         f'<path d="M0 146 C70 134 160 129 235 130 C165 140 80 150 0 160 Z" fill="{C["hill"]}"/>',
         f'<path d="M215 132 C270 122 325 130 352 146 L352 176 C315 168 262 152 215 132 Z" '
         f'fill="{mix(C["hill"], C["fjord"], 0.35)}"/>',
         f'<path d="M8 152 C80 142 160 138 224 138 M228 142 C278 134 322 142 350 154" '
         f'fill="none" stroke="{mix(C["fjord_light"], C["hill"], 0.4)}" stroke-width="3" '
         f'stroke-dasharray="60 18"/>',
         # dark tongue sweeping down centre-right toward the head
         f'<path d="M205 168 C252 160 312 168 352 184 C312 186 280 202 266 228 '
         f'C258 244 256 256 258 266 C238 236 216 202 205 168 Z" '
         f'fill="{mix(C["hill"], C["fjord"], 0.6)}"/>',
         f'<path d="M222 186 C262 180 306 186 340 198 M232 214 C262 206 292 210 314 222" '
         f'fill="none" stroke="{mix(C["fjord_light"], C["hill"], 0.45)}" stroke-width="3.4" '
         f'stroke-dasharray="46 14"/>',
         water_broken(detail),
         f'<path d="{SHORE}" fill="{C["shore"]}"/>', shore_arcs(detail)]
    if detail:
        for bx in (122, 142):  # two tiny boats on the pale water
            s.append(f'<path d="M{bx-6} 177 L{bx+6} 177 L{bx+3} 180 L{bx-3} 180 Z" fill="{C["hill"]}"/>'
                     f'<path d="M{bx} 177 L{bx} 171 M{bx+3} 177 L{bx+3} 173" '
                     f'stroke="{C["hill"]}" stroke-width="1.4"/>')
        s.append(f'<path d="M322 158 L330 158 L330 166 L322 166 Z M334 154 L340 154 L340 164 L334 164 Z" '
                 f'fill="{mix(C["cream"], C["fjord"], 0.35)}"/>')
    return "".join(s)

VP = (20, 196)
def rails(detail=False):
    """Top rail plus parallel sub-rails converging to the VP, posts
    spanning top rail to lowest sub-rail."""
    s = []
    dys = (28, 54, 82) if detail else (34, 68)
    for dy in dys:
        pts = " ".join(f"{x} {rail_y(x) + dy * (0.22 + 0.78 * x / 352):.0f}"
                       for x in range(42, 356, 26))
        s.append(f'<polyline points="{pts}" fill="none" stroke="#2e2118" '
                 f'stroke-width="{6.5 if detail else 7.5}" stroke-linecap="round" '
                 f'clip-path="url(#fencereg)"/>')
        pts = " ".join(f"{x} {rail_y(x) + dy * (0.22 + 0.78 * x / 352) - 4:.0f}"
                       for x in range(42, 356, 26))
        s.append(f'<polyline points="{pts}" fill="none" '
                 f'stroke="{mix(C["rail_lit"], C["fence"], 0.35)}" stroke-width="2" '
                 f'clip-path="url(#fencereg)"/>')
    x = 52.0
    while x < 350:
        y = rail_y(x)
        bot = min(470.0, y + dys[-1] * (0.22 + 0.78 * x / 352) + 4)
        wid = 2.6 + (x - 52) * 0.028
        s.append(f'<path d="M{x:.0f} {y-2:.0f} L{x:.0f} {bot:.0f}" fill="none" '
                 f'stroke="#2e2118" stroke-width="{wid:.1f}" stroke-linecap="round"/>')
        x += 34 + (x - 52) * 0.45
    s.append(f'<path d="M34 {rail_y(34):.0f} L354 420" fill="none" stroke="#33261b" '
             f'stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<path d="M34 {rail_y(34)-5:.0f} L354 414" fill="none" '
             f'stroke="{C["rail_lit"]}" stroke-width="3.6" stroke-linecap="round"/>')
    return "".join(s)

def bridge(detail=False, rails_only=False):
    if rails_only:
        return rails(detail)
    s = [f'<path d="{DECK}" fill="{C["deck"]}"/>',
         f'<path d="M0 330 C44 372 84 424 104 472 L0 472 Z" '
         f'fill="{mix(C["deck_light"], C["deck"], 0.7)}"/>']
    # deck diagonal strokes converging to the VP, every tier
    dcols = [mix(C["deck_dark"], C["deck"], 0.25), mix(C["deck_light"], C["deck"], 0.35),
             "#6d6a72", "#4a3828", mix("#8a97ad", C["deck"], 0.55)]
    step = 19 if detail else 30
    for i, bx in enumerate(range(-14, 232, step)):
        s.append(f'<path d="M{VP[0]+6} {VP[1]+14} L{bx} 474" fill="none" '
                 f'stroke="{dcols[i % 5]}" stroke-width="{3.0 if detail else 4.2}" '
                 f'stroke-dasharray="150 26" stroke-dashoffset="{i*37}" '
                 f'clip-path="url(#deckreg)"/>')
    s.append(f'<path d="{FENCE}" fill="{C["fence"]}"/>')
    ang = math.atan2(418 - 198, 352 - 38)
    for dy, col, wdt in [(16, mix(C["fence_mid"], C["fence"], 0.25), 10),
                         (42, "#6a5138", 11),
                         (70, mix("#8a5f36", C["fence"], 0.35), 12)]:
        x0, y0 = 60, rail_y(60) + dy * 0.55
        x1, y1 = x0 + 330 * math.cos(ang), y0 + 330 * math.sin(ang)
        s.append(f'<path d="M{x0} {y0:.0f} L{x1:.0f} {y1:.0f}" fill="none" '
                 f'stroke="{col}" stroke-width="{wdt}" clip-path="url(#fencereg)"/>')
    if detail:
        s.append(f'<path d="M252 {rail_y(252)+52:.0f} L352 {418+34}" fill="none" '
                 f'stroke="{mix("#a85a30", C["fence"], 0.35)}" stroke-width="5" '
                 f'clip-path="url(#fencereg)"/>')
    s.append(rails(detail))
    return "".join(s)

def bg_people(detail=False):
    s = []
    for x, y, h, wdt in [(9, 174, 66, 8), (29, 178, 72, 10)]:
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{wdt*0.55:.0f}" ry="8" fill="{C["people"]}"/>'
                 f'<path d="M{x-wdt} {y+7} C{x-wdt-1} {y+h*0.5:.0f} {x-wdt+2} {y+h*0.82:.0f} '
                 f'{x-wdt+3} {y+h} L{x-2} {y+h} L{x} {y+h*0.7:.0f} L{x+3} {y+h} '
                 f'L{x+wdt-2} {y+h} C{x+wdt} {y+h*0.6:.0f} {x+wdt} {y+18} {x+wdt-3} {y+7} '
                 f'C{x+3} {y+2} {x-4} {y+2} {x-wdt} {y+7} Z" fill="{C["people"]}"/>')
    return "".join(s)

def face(detail=False, features_only=False):
    # Appendix measurements: eyes (186,262)/(211,261) pupils centred =
    # straight at viewer (dual coords in features.md); nostrils
    # (196,272)/(204,271); mouth centre (199,288) 12x19, slight tilt.
    s = ([] if features_only else [f'<path d="{HEAD}" fill="{C["face"]}"/>']) + [
        f'<path d="M216 238 C224 248 227 262 224 280 C221 294 216 302 211 305 '
        f'C217 282 217 258 216 238 Z" fill="{mix(C["face_shadow"], C["face"], 0.4)}"/>',
        f'<ellipse cx="186" cy="284" rx="6" ry="11" fill="{mix(C["hollow"], C["face"], 0.82)}" '
        f'transform="rotate(9 186 284)"/>',
        f'<ellipse cx="215" cy="282" rx="4.5" ry="9" fill="{mix(C["hollow"], C["face"], 0.8)}" '
        f'transform="rotate(-8 215 282)"/>',
        f'<circle cx="186" cy="262" r="4.4" fill="{mix(C["face_light"], C["face"], 0.65)}"/>',
        f'<circle cx="186" cy="262" r="4.6" fill="none" '
        f'stroke="{mix(C["hollow"], C["face"], 0.72)}" stroke-width="0.9"/>',
        f'<circle cx="186" cy="262" r="0.65" fill="{C["dark"]}"/>',
        f'<circle cx="211" cy="261" r="3.9" fill="{mix(C["face_light"], C["face"], 0.68)}"/>',
        f'<circle cx="211" cy="261" r="4.1" fill="none" '
        f'stroke="{mix(C["hollow"], C["face"], 0.7)}" stroke-width="0.9"/>',
        f'<circle cx="211" cy="261" r="0.6" fill="{C["dark"]}"/>',
        f'<ellipse cx="196" cy="272" rx="1.5" ry="2" fill="{mix(C["dark"], C["face"], 0.2)}"/>',
        f'<ellipse cx="204" cy="271" rx="1.3" ry="1.8" fill="{mix(C["dark"], C["face"], 0.2)}"/>',
        f'<g transform="rotate(4 199 288)">'
        f'<ellipse cx="199" cy="288" rx="5.2" ry="9.5" fill="{mix("#5a4030", C["face"], 0.35)}"/>'
        f'<ellipse cx="199" cy="289" rx="3.1" ry="7.2" fill="{mix("#38281e", C["face"], 0.3)}"/>'
        f'<path d="M193.6 282 A6.5 11 0 0 0 198 299" fill="none" '
        f'stroke="{mix("#e8d8ae", C["face"], 0.25)}" stroke-width="1.6"/></g>']
    if detail:
        s.append(f'<path d="M184 242 C194 234 210 233 220 241" fill="none" '
                 f'stroke="{mix(C["face_light"], C["face"], 0.35)}" stroke-width="2.6" '
                 f'stroke-linecap="round"/>')
        s.append(f'<path d="M179 264 C181 277 184 289 188 297" fill="none" '
                 f'stroke="{mix(C["face_shadow"], C["face"], 0.3)}" stroke-width="3.0"/>')
    return "".join(s)

def hands(detail=False):
    """Narrow hands (about 13 wide) pressed to the cheeks, drawn over
    the face, darker than the face with a dark boundary line along the
    cheek so hand and cheek read as separate forms."""
    s = [f'<path d="M183 247 C177 254 176 272 178 292 C180 306 182 316 185 322 '
         f'C188 326 191 324 191 318 C190 306 189 282 188 264 C187 254 186 248 183 247 Z" '
         f'fill="#a38a5e"/>',
         f'<path d="M220 245 C226 252 227 268 226 286 C225 300 223 310 220 316 '
         f'C217 320 214 318 214 312 C214 300 215 278 216 262 C217 252 217 247 220 245 Z" '
         f'fill="#97805a"/>',
         # cheek boundaries
         f'<path d="M191.5 258 C192.5 282 192.5 306 190.5 327" fill="none" '
         f'stroke="#6d5638" stroke-width="2.1" stroke-linecap="round"/>',
         f'<path d="M213.5 256 C212.5 280 213 303 215 321" fill="none" '
         f'stroke="#5f4a30" stroke-width="2.1" stroke-linecap="round"/>',
         # outer hand edges against the dark ground
         f'<path d="M177.5 258 C176.5 282 178.5 308 183 328" fill="none" '
         f'stroke="#7c6540" stroke-width="1.8"/>',
         f'<path d="M226.5 256 C227.5 280 225.5 304 221.5 320" fill="none" '
         f'stroke="#6d5638" stroke-width="1.8"/>']
    if detail:
        s.append(f'<path d="M182 258 C181 284 182 310 185 330 M186.5 260 C186.5 286 187 310 188.5 328" '
                 f'fill="none" stroke="{mix(C["hollow"], "#a68c5e", 0.25)}" stroke-width="1.5"/>')
        s.append(f'<path d="M221 258 C222 282 221 304 219 319 M217.5 262 C217 286 217.5 306 218.5 318" '
                 f'fill="none" stroke="{mix(C["hollow"], "#97805a", 0.25)}" stroke-width="1.5"/>')
    return "".join(s)

def figure(detail=False, head_only=False, with_hands=True):
    # forearms as filled forms from elbow (158,378)/(239,370) to wrist
    arms = (f'<path d="M149 374 C158 352 169 336 181 325 L190 334 '
            f'C180 350 171 367 166 384 C159 389 151 385 149 374 Z" fill="#3a3840"/>'
            f'<path d="M244 365 C236 345 227 331 219 322 L211 332 '
            f'C219 347 227 362 231 377 C238 380 244 375 244 365 Z" fill="#3a3840"/>'
            f'<path d="M154 378 C165 354 176 338 187 328" fill="none" '
            f'stroke="{mix(C["body_brown"], C["body"], 0.4)}" stroke-width="2.6" '
            f'stroke-linecap="round"/>'
            f'<path d="M240 370 C231 348 222 334 214 326" fill="none" '
            f'stroke="{mix(C["body_brown"], C["body"], 0.4)}" stroke-width="3.0" '
            f'stroke-linecap="round"/>'
            f'<path d="M192 305 L211 304 L201 319 Z" fill="{C["face_shadow"]}"/>')
    tail = arms + face(detail) + (hands(detail) if with_hands else "")
    if head_only:
        return tail
    s = (f'<path d="{BODY}" fill="{C["body"]}"/>'
         f'<ellipse cx="158" cy="378" rx="12" ry="34" fill="{C["body"]}" '
         f'transform="rotate(6 158 378)"/>'
         f'<ellipse cx="239" cy="370" rx="12" ry="30" fill="{C["body"]}" '
         f'transform="rotate(-6 239 370)"/>')
    if detail:
        for i, x in enumerate((166, 178, 188, 201, 213, 225, 236)):
            s += (f'<path d="M{x} 340 C{x-9} 386 {x+9} 430 {x-4} 470" fill="none" '
                  f'stroke="{mix(C["body2"], C["body"], 0.5) if i % 2 else mix(C["body_brown"], C["body"], 0.5)}" '
                  f'stroke-width="3.2" stroke-linecap="round"/>')
    return s + tail

def strip(detail=False):
    s = [f'<rect x="{SCENE}" width="{W-SCENE}" height="{H}" fill="{C["strip"]}"/>',
         f'<rect x="{SCENE}" width="3" height="{H}" fill="{C["strip_dark"]}"/>']
    if detail:
        for x, t in [(360, 0.5), (368, 0.6), (375, 0.45)]:
            s.append(f'<path d="M{x} 0 C{x-2} 150 {x+2} 320 {x-1} 472" fill="none" '
                     f'stroke="{mix(C["strip_dark"], C["strip"], t)}" stroke-width="3.2"/>')
        s.append(f'<path d="M377 0 L377 472" stroke="{mix("#c9a888", C["strip"], 0.4)}" stroke-width="2.2"/>')
    return "".join(s)

def signature(detail=False):
    if not detail:  # tier1: position strokes in the bottom-left corner
        return (f'<path d="M10 458 C24 454 44 454 62 457 M12 464 C28 461 48 461 66 463" '
                f'fill="none" stroke="#6b3a24" stroke-width="2.6" stroke-linecap="round"/>')
    strokes = [  # traced handwriting "E Munch 1893" (6.2), bottom-left
        "M16 450 C12 452 11 456 13 458 C15 460 18 459 17 456 C14 457 12 460 13 463 "
        "C14 466 18 466 20 464",
        "M24 464 C25 458 27 451 29 451 C31 451 30 458 31 463 C33 457 36 451 38 452 "
        "C40 453 39 459 40 464",
        "M43 456 C42 460 43 464 45 464 C47 464 49 460 49 455 C49 459 50 463 52 464",
        "M55 464 C55 459 56 455 58 455 C60 455 61 459 61 464",
        "M67 456 C64 454 62 457 63 460 C64 463 67 464 69 462",
        "M72 464 C73 458 75 450 77 450 C75 455 75 460 76 464 C78 459 81 455 83 456 "
        "C85 457 84 461 85 464",
        "M90 464 C91 458 93 452 95 452 C93 456 92 460 92 464",
        "M99 453 C102 451 105 453 103 456 C101 458 98 458 98 461 C98 464 103 465 104 462",
        "M108 464 C112 460 114 455 112 452 C110 450 107 452 108 455 C109 458 112 458 114 456",
        "M118 453 C121 451 124 453 122 456 C120 458 118 458 118 461 C118 464 123 464 124 461"]
    inner = "".join(f'<path d="{d}" fill="none" stroke="#5f3a28" stroke-width="2.4" '
                    f'stroke-linecap="round"/>' for d in strokes)
    return f'<g transform="translate(-2 126) scale(0.62)">{inner}</g>'

def tier(detail=False):
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        DEFS, f'<rect width="{W}" height="{H}" fill="{C["beige"]}"/>',
        sky(detail), fjord(detail), bridge(detail), bg_people(detail),
        figure(detail), strip(detail), signature(detail), '</svg>'])

# ---- tier 3: rule-generated long sweeping strokes (coarse grain) -------------
class RNG:
    def __init__(self, seed=1893): self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

def tier3():
    r = RNG()
    groups = {k: {} for k in ("sky", "fjord", "water", "shore", "deck", "fence",
                              "body", "face", "strip")}
    BASE = dict(sky="#9a7350", fjord=C["fjord"], water=C["water_pale"], shore=C["shore"],
                deck=C["deck"], fence=C["fence"], body=C["body"],
                face=C["face"], strip=C["strip"])
    def add(region, pts, color, width, strength):
        color = mix(color, BASE[region], max(0.0, 1 - strength * 1.5))
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    sky_bands = [(C["cream"], C["orange"]), (C["red"], C["orange"]),
                 (C["red2"], C["cream"]), (C["yellow"], C["red"]),
                 (C["red"], C["red2"]), (C["yellow"], C["orange"])]
    for _ in range(900):  # sky wave-band field, colour by y band
        y = r() * 140; x = -18 + r() * 295; ln = 85 + r() * 115
        band = min(int(y / 24), 5)
        col = sky_bands[band][0] if r() < 0.7 else sky_bands[band][1]
        u = r()
        if u < 0.05: col = C["teal"]
        elif u < 0.13: col = C["cream"]
        elif u < 0.17: col = "#6d7a72"
        pts = [(x + ln * i / 6, sky_y(x + ln * i / 6, y, 9, band)) for i in range(7)]
        add("sky", pts, col, 2.6 if col in (C["teal"], C["cream"], "#6d7a72") else (3.2 if r() < 0.5 else 4.6), 0.78)

    fjord_pal = [C["fjord"], C["hill"], "#333b4f", "#3a4256",
                 C["fjord_mid"], mix(C["fjord_light"], C["fjord"], 0.45)]
    for _ in range(1350):  # fjord banded field: y snapped to band rows,
        band = int(r() * 16)  # colour cycles by row so bands stay readable
        y = 128 + band * 11 + r() * 5
        x = -18 + r() * 295; ln = 85 + r() * 115
        col = fjord_pal[band % 6] if r() < 0.80 else fjord_pal[int(r() * 6)]
        pts = [(x + ln * i / 6, y + ln * i / 6 * 0.16 + 4 * math.sin((x + ln * i / 6) / 40)) for i in range(7)]
        if any(((px - 126) / 94) ** 2 + ((py - 183) / 24) ** 2 < 1 for px, py in pts) and r() < 0.72:
            continue  # most fjord strokes avoid pale water, some cross it
        add("fjord", pts, col, 3.8 if r() < 0.5 else 5.2, 0.85)

    for _ in range(95):  # pale water: horizontal wavy strips, broken
        x = 8 + r() * 150; y = 156 + r() * 48; ln = 42 + r() * 96
        col = [C["water_yel"], C["water_pale"], C["water_pale"], C["fjord_mid"],
               C["cream"]][int(r() * 5)]
        pts = [(x + ln * i / 6, y + 3.2 * math.sin(i * 1.1 + x * 0.1)) for i in range(7)]
        add("water", pts, col, 3.4, 0.72)

    shore_pal = ["#6d6a5c", "#7a7666", "#3f423e", "#4a524c", "#595a4e", "#43463f", "#656254"]
    for _ in range(430):  # shore near-vertical wavy strokes down slope
        x = 268 + r() * 84
        top = 306 - (x - 270) * 1.55
        y = top + r() * max(10.0, rail_y(x) - top - 30)
        ln = 42 + r() * 66
        pts = [(x + 6 * math.sin(i * 0.9 + x * 0.2), y + ln * i / 5) for i in range(6)]
        add("shore", pts, shore_pal[int(r() * 7)], 4.8, 0.85)

    deck_pal = [C["deck"], "#4a3828", "#96805e", "#66543f", "#7d6c56", "#554331", "#5d6068"]
    for _ in range(560):  # deck rays from vanishing point
        bx = r() * 215; t = 0.16 + r() * 0.72
        x = VP[0] + (bx - VP[0]) * t; y = VP[1] + (472 - VP[1]) * t
        dx, dy = bx - x, 472 - y; ln = math.hypot(dx, dy) or 1
        seg = 52 + r() * 70
        pts = [(x + dx / ln * seg * i / 4, y + dy / ln * seg * i / 4) for i in range(5)]
        add("deck", pts, deck_pal[int(r() * 7)], 4.8, 0.90)

    fence_pal = [C["fence"], C["fence_mid"], "#5a4630", "#7a4a2c", "#6d5136"]
    ang = math.atan2(418 - 198, 352 - 38)
    placed = 0
    while placed < 800:  # fence strokes parallel to rail, inside panel
        x = 52 + r() * 262
        y_hi = min(468.0, 226 + (x - 56) * 1.43)
        if y_hi - rail_y(x) < 14:
            continue
        y = rail_y(x) + 8 + r() * (y_hi - rail_y(x) - 12)
        placed += 1
        ln = 48 + r() * 72
        pts = [(x + ln * math.cos(ang) * i / 4, y + ln * math.sin(ang) * i / 4)
               for i in range(5)]
        col = fence_pal[int(r() * 5)]
        add("fence", pts, col, 5.2, 0.85)

    for _ in range(400):  # body vertical sine folds
        x = 150 + r() * 94; y = 312 + r() * 96; ln = 58 + r() * 82
        pts = [(x + 3.6 * math.sin(i * 1.15 + x * 0.35), y + ln * i / 6) for i in range(7)]
        add("body", pts, [C["body"], "#4c4852", "#222028", C["body_brown"], "#5d554c", "#343a4e"][int(r() * 6)], 4.6, 0.92)

    for _ in range(340):  # face low-contrast flat field, ellipse tangent
        a = r() * 2 * math.pi; d = math.sqrt(r()) * 0.94
        x = 201 + 25 * d * math.cos(a); y = 269 + 37 * d * math.sin(a)
        dx, dy = -math.sin(a), math.cos(a)
        pts = [(x + dx * i * 3.6, y + dy * i * 3.6) for i in range(3)]
        add("face", pts, [C["face"], C["face_light"], C["face_shadow"]][int(r() * 3)],
            3.0, 0.3)

    for _ in range(170):  # red strip vertical streaks
        x = 352 + r() * 27; y = r() * 400; ln = 42 + r() * 74
        pts = [(x + math.sin(i * 1.3 + x) * 1.4, y + ln * i / 4) for i in range(5)]
        add("strip", pts, [C["strip"], C["strip_dark"], "#a86a50"][int(r() * 3)], 3.8, 0.6)

    def render(g):
        return "".join(f'<path d="{" ".join(v)}" fill="none" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>'
                       for (c, w), v in g.items())
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        DEFS, f'<rect width="{W}" height="{H}" fill="{C["beige"]}"/>',
        sky(), fjord(), bridge(), bg_people(), figure(),
        f'<g clip-path="url(#skyreg)">{render(groups["sky"])}</g>',
        f'<g clip-path="url(#fjordreg)">{render(groups["fjord"])}</g>',
        water_broken(detail=True),
        f'<g clip-path="url(#fjordreg)">{render(groups["water"])}</g>',
        f'<g clip-path="url(#shorereg)">{render(groups["shore"])}</g>',
        f'<g clip-path="url(#deckreg)">{render(groups["deck"])}</g>',
        f'<g clip-path="url(#fencereg)">{render(groups["fence"])}</g>',
        bridge(detail=True, rails_only=True), bg_people(),
        f'<path d="{BODY}" fill="{C["body"]}"/>',
        f'<g clip-path="url(#bodyreg)">{render(groups["body"])}</g>',
        figure(head_only=True, with_hands=False),
        f'<g clip-path="url(#facereg)">{render(groups["face"])}</g>',
        hands(detail=True), face(detail=True, features_only=True),
        strip(), f'<g clip-path="url(#stripreg)">{render(groups["strip"])}</g>',
        signature(detail=True), '</svg>'])

if __name__ == "__main__":
    for name, svg in [("tier1.svg", tier(False)), ("tier2.svg", tier(True)),
                      ("tier3.svg", tier3())]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        n = svg.count("M") + sum(svg.count(f"<{t}") for t in
                                 ("circle", "ellipse", "rect", "polygon", "polyline"))
        print(name, "subpaths~", n, "bytes", len(svg),
              "gradient", "Gradient" in svg, "opacity", "opacity" in svg)
