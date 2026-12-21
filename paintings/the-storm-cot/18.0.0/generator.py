#!/usr/bin/env python3
"""Cot The Storm, guide 18.0.0 revision. Fixed seed; static SVG outputs.

L1 identification/skeleton/body construction are retained.  This revision
rebuilds tier 1-3 as closed forms (not construction strokes): diagonal
veil/skirt, separated legs, shaped rain cloth, waist hand, gaze anchors,
and low-contrast form-following tier-3 strokes.
"""
import math
import os

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 380, 575
_seed = 20261221

def rnd():
    global _seed
    _seed = (_seed * 16807) % 2147483647
    return (_seed - 1) / 2147483646

def path(d, fill, opacity=None, stroke=None, width=None):
    a = f' d="{d}" fill="{fill}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    if stroke:
        a += (f' stroke="{stroke}" stroke-width="{width}" '
              'stroke-linecap="round" stroke-linejoin="round"')
    return f'<path{a}/>'

def line(d, color, width, opacity=None):
    a = (f' d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
         'stroke-linecap="round" stroke-linejoin="round"')
    if opacity is not None:
        a += f' opacity="{opacity}"'
    return f'<path{a}/>'

def ellipse(cx, cy, rx, ry, fill, opacity=None, rotate=0):
    a = f' cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    if rotate:
        a += f' transform="rotate({rotate} {cx} {cy})"'
    return f'<ellipse{a}/>'

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">{body}</svg>\n')

def tapered(points, widths, fill, opacity=None):
    """Closed, tapered limb/form through measured joint points."""
    left, right = [], []
    for i, (x, y) in enumerate(points):
        if i == 0:
            dx, dy = points[1][0] - x, points[1][1] - y
        elif i == len(points) - 1:
            dx, dy = x - points[i - 1][0], y - points[i - 1][1]
        else:
            dx, dy = points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        w = widths[i] / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    pts = left + right[::-1]
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
    return path(d, fill, opacity)

# Retained L1 skeleton (10 paths), unchanged.
SKELETON = [
    ('M58 108 C95 62 150 48 205 66 C258 84 282 140 268 205 C300 250 322 278 318 292 C290 300 262 292 248 300 C292 340 330 380 362 402 C340 420 300 408 272 420 C282 462 282 500 258 528 L205 532 C180 500 168 455 158 420 C120 430 82 420 58 385 C40 320 42 190 58 108 Z', '#e33'),
    ('M52 118 C110 92 160 70 220 82 C258 92 276 130 264 180', '#fa0'),
    ('M70 150 C130 178 200 190 252 232 C262 262 250 288 232 300', '#fa0'),
    ('M92 176 C105 158 140 156 152 176 C168 162 200 166 208 190 C214 214 196 234 176 232 C160 244 128 244 112 228 C94 220 84 196 92 176 Z', '#0af'),
    ('M168 238 C158 300 178 360 205 420 C218 460 220 500 212 532', '#f0f'),
    ('M92 238 C108 290 122 330 150 352 C138 300 132 262 124 232', '#08f'),
    ('M0 292 C45 282 82 310 96 360 C104 420 88 480 60 520 L0 540 Z', '#0a0'),
    ('M0 548 C110 512 240 492 380 452 L380 575 L0 575 Z', '#cc0'),
    ('M238 392 C282 388 326 392 360 406', '#f0f'),
    ('M158 352 C150 420 172 482 198 528 C214 470 220 410 216 360', '#08f'),
]

CLOTH = ('M40 132 C46 112 66 104 86 112 C108 94 136 84 166 82 '
         'C202 80 238 94 260 122 C276 146 278 184 264 222 '
         'C254 252 238 282 220 300 L188 288 C172 248 148 214 120 190 '
         'C94 168 64 150 40 144 Z')
# Diagonal, wind-driven skirt.  Its left edge leaves a real background gap
# between the man's front leg and the woman's standing leg.
DRESS = ('M166 236 C190 224 220 228 238 248 C248 272 244 296 238 318 '
         'C262 336 292 362 314 390 C330 410 334 432 322 450 '
         'C308 440 302 460 286 466 C276 450 262 468 248 462 '
         'C244 486 232 502 216 500 C204 472 198 438 192 402 '
         'C184 362 176 322 168 288 C162 264 160 248 166 236 Z')

DEFS = f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#050b14"/><stop offset=".58" stop-color="#0a151e"/>
<stop offset="1" stop-color="#211c15"/></linearGradient>
<linearGradient id="cloth" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#e6c27e"/><stop offset=".42" stop-color="#bd8438"/>
<stop offset="1" stop-color="#76481d"/></linearGradient>
<linearGradient id="veil" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#fffaf0"/><stop offset=".58" stop-color="#eee0c8"/>
<stop offset="1" stop-color="#c9b28d"/></linearGradient>
<linearGradient id="skin-man" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#b97f5d"/><stop offset=".58" stop-color="#e7b98f"/>
<stop offset="1" stop-color="#c98f68"/></linearGradient>
<linearGradient id="skin-woman" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#d8a17d"/><stop offset=".55" stop-color="#f3cda9"/>
<stop offset="1" stop-color="#dda87f"/></linearGradient>
<clipPath id="clip-cloth"><path d="{CLOTH}"/></clipPath>
<clipPath id="clip-dress"><path d="{DRESS}"/></clipPath>
<clipPath id="clip-canvas"><rect width="380" height="575"/></clipPath>
</defs>'''

def background():
    return [
        DEFS,
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        path('M0 84 C58 38 126 30 190 18 C260 6 326 18 380 8 L380 278 C316 252 258 270 202 254 C126 232 48 258 0 238 Z', '#0a1824'),
        path('M242 238 C300 220 348 226 380 214 L380 452 C338 426 296 438 264 410 C246 356 240 296 242 238 Z', '#2b251c'),
        path('M0 292 C52 276 96 306 108 362 C114 430 92 512 48 575 L0 575 Z', '#14201b'),
        path('M0 575 L0 538 C92 510 196 496 278 472 C322 459 356 448 380 440 L380 575 Z', '#80694a'),
        path('M18 575 C104 532 226 510 336 482 L380 510 L380 575 Z', '#b39464'),
        path('M0 288 L36 282 L58 326 L50 430 L68 522 L30 575 L0 575 Z', '#37352d'),
        path('M14 338 C42 302 88 304 104 344 C114 402 94 468 56 506 C30 464 6 402 14 338 Z', '#1c2c21'),
    ]

def cloth_forms():
    return [
        path(CLOTH, 'url(#cloth)'),
        path('M126 92 C138 66 162 52 184 60 C178 76 162 90 140 98 Z', '#c9974a'),
        path('M140 84 C154 66 172 58 184 60 C172 74 156 84 140 90 Z', '#e6c27e', .8),
        # Angular fold planes, not a smooth balloon silhouette.
        path('M88 116 C122 92 166 82 214 92 C176 112 128 126 92 136 Z', '#e9cd8d', .72),
        path('M104 112 C140 88 184 78 228 90 C188 104 142 118 108 132 Z', '#9a652b', .5),
        path('M176 96 C218 116 248 156 258 206 C226 166 198 130 176 96 Z', '#8a5925', .5),
        path('M96 150 C142 176 188 218 218 268 L190 286 C158 232 124 192 88 164 Z', '#a96f2e', .62),
        path('M132 142 C178 154 222 186 248 230 C208 198 166 170 132 142 Z', '#dcb36c', .45),
        # Small attached waist flap; pointed and connected, not a free tail.
    ]

def man_forms():
    e = []
    # Raised arm and torso as closed tapered forms.
    e.append(tapered([(68, 118), (58, 178), (82, 238)], [15, 17, 24], 'url(#skin-man)'))
    e.append(path('M82 232 C102 218 136 222 150 246 C156 288 150 330 134 358 C112 348 92 308 84 266 C80 250 79 240 82 232 Z', 'url(#skin-man)'))
    e.append(path('M92 244 C108 282 118 320 122 352 C104 322 94 284 92 244 Z', '#a97855', .55))
    # Hair/face: three-quarter turn toward the woman (viewer right).
    e.append(path('M91 190 C88 160 112 146 136 152 C156 158 164 180 154 202 C146 220 124 230 108 222 C94 216 88 206 91 190 Z', '#0b1017'))
    e.append(path('M112 184 C124 172 144 174 152 190 C156 206 148 224 134 230 C120 232 108 220 106 204 C105 196 107 189 112 184 Z', '#e0aa80'))
    e.append(path('M92 182 C104 158 138 150 156 168 C138 160 110 164 96 186 Z', '#151b24'))
    # Fur skirt, sash and flute.
    e.append(path('M112 318 C146 302 196 312 216 344 C210 386 182 408 150 400 C122 384 106 350 112 318 Z', '#38271b'))
    e.append(path('M104 292 C122 324 122 362 100 394 C84 360 88 318 104 292 Z', '#15110d'))
    e.append(tapered([(126, 322), (176, 332)], [10, 9], '#14555c'))
    e.append(ellipse(160, 342, 15, 10, '#c8a06a', rotate=18))
    # Front leg, clearly left of the woman's standing leg.
    e.append(tapered([(154, 348), (146, 420), (166, 466), (194, 502)], [40, 29, 22, 17], 'url(#skin-man)'))
    e.append(path('M182 498 C196 500 210 508 211 516 C198 522 180 521 172 514 C174 506 177 501 182 498 Z', '#dda87f'))
    e.append(ellipse(66, 116, 12, 9, '#dda87f', rotate=-20))
    return e

def woman_under_veil():
    e = []
    # Rear leg first; it crosses behind the fluttering hem.
    e.append(tapered([(244, 356), (290, 394), (342, 404)], [31, 23, 16], 'url(#skin-woman)'))
    e.append(path('M338 392 C352 390 366 400 364 412 C354 418 340 412 336 402 Z', '#eec39f'))
    # Complete occluded body before the translucent veil: chest, waist,
    # hip, thigh and standing leg remain separately readable through it.
    e.append(path('M166 238 C190 224 222 232 238 256 C246 284 240 312 226 336 C210 348 190 344 180 326 C166 298 160 264 166 238 Z', '#e9b992'))
    e.append(path('M180 318 C202 306 228 314 238 338 C232 366 216 384 198 380 C184 364 178 340 180 318 Z', '#dda87f'))
    e.append(tapered([(218, 348), (226, 420), (228, 468), (230, 510)], [34, 25, 20, 15], 'url(#skin-woman)'))
    # Darker form boundaries under the veil (hip/thigh and knee), drawn as
    # short curved bands rather than construction lines.
    e.append(path('M190 342 C208 356 226 356 240 344 C228 368 204 372 192 358 Z', '#b97f5d', .58))
    e.append(path('M214 418 C226 410 240 414 244 426 C234 436 218 434 212 426 Z', '#c98f68', .5))
    e.append(path('M216 508 C230 508 244 515 245 524 C232 531 214 530 206 522 C208 515 211 510 216 508 Z', '#eec39f'))
    return e

def veil_forms():
    return [
        # One translucent veil layer over the already-drawn body/leg.
        path(DRESS, 'url(#veil)', .5),
        # Bodice/sleeve highlights and a few broad fold planes.
        path('M166 238 C192 226 224 234 240 258 C236 286 220 308 198 314 C178 292 166 264 166 238 Z', '#fffaf0', .38),
        path('M228 242 C252 238 272 254 276 274 C258 288 236 284 226 266 Z', '#fffaf0', .42),
        path('M184 330 C208 374 238 420 282 452 C244 446 206 402 184 330 Z', '#d8c3a0', .34),
        path('M238 318 C266 348 298 386 320 430 C288 408 256 366 238 318 Z', '#fff6e6', .3),
        path('M202 424 C218 456 226 482 218 500 C206 476 200 450 202 424 Z', '#cbb894', .36),
        path('M246 442 C272 430 302 436 322 450 C302 464 270 464 248 456 Z', '#fff6e6', .5),
        path('M214 466 C236 454 262 458 278 472 C258 486 230 484 216 476 Z', '#e8dcc4', .5),
    ]

def arms_hands_heads(tier):
    e = []
    # Woman's raised arm.
    e.append(tapered([(232, 248), (236, 194), (190, 154)], [19, 16, 13], 'url(#skin-woman)'))
    e.append(path('M174 146 C186 140 200 146 202 156 C194 166 178 164 172 156 Z', '#f0c8a4'))
    # Man's forearm emerges behind her waist; hand rests at her waist side,
    # with a wrist and finger mass (not a chest oval).
    e.append(tapered([(236, 272), (224, 286)], [16, 14], '#dda87f'))
    e.append(path('M214 278 C226 276 236 284 236 294 C228 302 214 302 206 296 C202 288 206 280 214 278 Z', '#e2ac84'))
    for pts in [[(214,286),(200,290)],[(214,292),(201,297)],[(216,298),(205,304)]]:
        e.append(tapered(pts,[6,4.5],'#e2ac84'))
    if tier >= 2:
        for d in ['M206 292 C214 290 222 291 230 295',
                  'M207 298 C215 297 222 298 228 301']:
            e.append(line(d, '#a97855', 1.1, .6))
    # Woman's arm around man's neck: forearm and hand at his left shoulder.
    e.append(tapered([(164, 248), (132, 252), (108, 230)], [15, 13, 11], '#eec39f'))
    e.append(path('M96 216 C106 210 116 216 116 228 C110 238 98 238 94 230 Z', '#eec39f'))
    # Woman hair behind/around face, then a turned face form.
    e.append(path('M142 196 C144 168 170 154 194 164 C214 174 220 200 208 224 C202 242 194 262 182 278 C174 262 166 282 158 292 C148 264 144 230 142 196 Z', '#7a5230'))
    e.append(path('M154 190 C166 176 188 176 198 192 C203 206 198 224 185 232 C169 236 155 226 151 210 C150 202 151 195 154 190 Z', '#f2c9a6'))
    e.append(path('M146 188 C156 164 192 156 210 178 C190 168 162 172 148 196 Z', '#96683c'))
    e.append(path('M150 216 C146 240 150 264 160 282 C152 258 152 236 160 220 Z', '#8a5c34'))
    return e

def faces(tier):
    """Anchors only at tier 1; readable gaze/mouth shapes from tier 2."""
    e = []
    if tier == 1:
        # Soft eye/mouth shadows, no symbol face.
        e.append(path('M160 202 C165 199 171 200 174 203 C169 206 163 206 160 202 Z', '#8a5c48', .65))
        e.append(path('M181 200 C186 197 192 198 195 201 C190 204 184 204 181 200 Z', '#8a5c48', .65))
        e.append(path('M168 222 C174 220 182 221 186 224 C180 227 172 226 168 222 Z', '#a34a3c', .7))
        return e
    # Woman: gaze to viewer's upper-left (10-11 o'clock in features.md).
    # Almond eye whites with pupils offset left/up; mouth small, not smiling.
    for cx, cy in [(166, 203), (187, 201)]:
        e.append(path(f'M{cx-6} {cy} C{cx-2} {cy-4} {cx+4} {cy-4} {cx+7} {cy} '
                      f'C{cx+3} {cy+3} {cx-3} {cy+3} {cx-6} {cy} Z', '#fff6ea'))
        e.append(ellipse(cx - 2.2, cy - 1.2, 2.1, 2.5, '#2a1c14'))
        e.append(line(f'M{cx-6} {cy-1} C{cx-1} {cy-5} {cx+4} {cy-5} {cx+7} {cy-1}',
                      '#6b4426', 1.3, .85))
    e.append(line('M159 195 C164 192 170 192 174 194', '#6b4426', 1.7, .9))
    e.append(line('M181 193 C186 190 192 190 196 193', '#6b4426', 1.7, .9))
    e.append(path('M176 204 C174 211 172 216 170 219 C174 221 178 220 180 218',
                  '#d8a17d', .8))
    e.append(path('M167 224 C173 221 182 222 187 225 C182 229 172 229 167 224 Z', '#9c4638'))
    e.append(line('M168 225 C174 223 182 224 186 225', '#6e2f28', 1.1, .8))
    # Man: gaze toward woman (viewer right), slight smile only.
    for cx, cy in [(126, 202), (141, 200)]:
        e.append(path(f'M{cx-5} {cy} C{cx-1} {cy-3} {cx+4} {cy-3} {cx+6} {cy} '
                      f'C{cx+2} {cy+2.5} {cx-2} {cy+2.5} {cx-5} {cy} Z', '#f7e8d8'))
        e.append(ellipse(cx + 1.8, cy - .4, 1.9, 2.3, '#241812'))
    e.append(line('M120 194 C125 191 130 191 134 193', '#241812', 1.6, .85))
    e.append(line('M136 192 C141 189 146 190 149 192', '#241812', 1.6, .85))
    e.append(path('M128 221 C134 224 142 223 147 219 C142 227 132 227 128 221 Z', '#8a4636'))
    return e

def details():
    e = []
    # Short, clipped fold bands following cloth/veil flow.  No long straight
    # construction-like lines across bodies.
    cloth_folds = [
        'M76 132 C112 116 154 108 196 114 C158 128 114 138 82 144 Z',
        'M112 166 C148 190 182 226 204 266 C172 228 140 196 104 176 Z',
        'M196 112 C222 148 238 194 240 240 C222 196 208 152 196 112 Z',
        'M154 86 C168 126 174 172 168 218 C154 174 148 128 154 86 Z',
    ]
    for d in cloth_folds:
        e.append(f'<g clip-path="url(#clip-cloth)">{path(d, "#7c4d1e", .34)}</g>')
    veil_folds = [
        'M184 286 C200 340 224 398 258 446 C226 408 198 350 184 286 Z',
        'M226 300 C252 344 286 392 318 430 C282 400 248 352 226 300 Z',
        'M198 410 C214 446 222 476 218 498 C204 470 196 440 198 410 Z',
        'M176 252 C196 282 214 300 236 310 C212 316 188 292 176 252 Z',
    ]
    for d in veil_folds:
        e.append(f'<g clip-path="url(#clip-dress)">{path(d, "#bfae8f", .3)}</g>')
    # Hair curls as small overlapping masses along the hair edge.
    for cx, cy, rr, color in [
            (152, 182, 9, '#8a5c34'), (168, 170, 10, '#96683c'),
            (190, 174, 9, '#7a5230'), (204, 192, 8, '#6b4426'),
            (104, 178, 10, '#11161d'), (124, 164, 11, '#151b24'),
            (146, 176, 9, '#0b1017')]:
        e.append(ellipse(cx, cy, rr, rr * .78, color, .92, rotate=-12))
    # Foliage as clustered leaf masses; ground plants as short blades.
    for i in range(64):
        x = 6 + rnd() * 100
        y = 304 + rnd() * 224
        rr = 3 + rnd() * 6
        e.append(ellipse(round(x, 1), round(y, 1), round(rr, 1),
                         round(rr * .55, 1),
                         ['#24382a', '#31492f', '#46522e'][i % 3],
                         .88, rotate=int(rnd() * 120 - 60)))
    for i in range(22):
        x = 288 + rnd() * 84
        y = 502 + rnd() * 62
        e.append(line(f'M{x:.0f} {y:.0f} C{x+7:.0f} {y-14:.0f} '
                      f'{x+16:.0f} {y-18:.0f} {x+24:.0f} {y-27:.0f}',
                      '#2c3d2a', 1.8, .85))
    for i in range(18):
        x = 120 + rnd() * 84
        y = 328 + rnd() * 58
        e.append(line(f'M{x:.0f} {y:.0f} C{x+2:.0f} {y+6:.0f} {x+3:.0f} {y+10:.0f} {x+5:.0f} {y+14:.0f}',
                      '#241812', 1.7, .5))
    e.append(line('M318 26 L342 42 M332 20 L352 33', '#d8c9a0', 1.2, .55))
    for cx, cy in [(70, 552), (150, 540), (262, 528)]:
        e.append(ellipse(cx, cy, 15, 5.5, '#9a8262', .75))
    return e

def inside(x, y, poly):
    hit = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit

def mix(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def stroke_field(poly, count, dark, light, angle_fn, clip):
    """High-coverage, low-contrast strokes whose direction follows form."""
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    groups = {}
    made = guard = 0
    while made < count and guard < count * 40:
        guard += 1
        x = min(xs) + rnd() * (max(xs) - min(xs))
        y = min(ys) + rnd() * (max(ys) - min(ys))
        if not inside(x, y, poly):
            continue
        tx = (x - min(xs)) / max(1, max(xs) - min(xs))
        ty = (y - min(ys)) / max(1, max(ys) - min(ys))
        color = mix(light, dark, max(0, min(1, tx * .45 + ty * .55)))
        angle = angle_fn(x, y) + (rnd() - .5) * .34
        length = 3.5 + rnd() * 4.5
        d = (f'M{x:.1f} {y:.1f} L{x + length * math.cos(angle):.1f} '
             f'{y + length * math.sin(angle):.1f}')
        groups.setdefault(color, []).append(d)
        made += 1
    return ''.join(
        f'<g clip-path="url(#{clip})"><path d="{" ".join(parts)}" fill="none" '
        f'stroke="{color}" stroke-width=".65" stroke-linecap="round" opacity=".1"/></g>'
        for color, parts in groups.items())

def tier3_strokes():
    cloth = [(43, 128), (145, 70), (207, 80), (272, 146),
             (248, 258), (222, 298), (122, 190)]
    dress = [(164, 234), (240, 256), (252, 350), (326, 432),
             (258, 462), (214, 500), (196, 390), (164, 300)]
    background_poly = [(0, 0), (380, 0), (380, 575), (0, 575)]
    return [
        # Background: almost invisible tonal variation only.
        stroke_field(background_poly, 1700, '#07101a', '#1b2930',
                     lambda x, y: .18, 'clip-canvas'),
        # Cloth strokes sweep from the raised hands down/right with folds.
        stroke_field(cloth, 1500, '#8a5a24', '#e8c98a',
                     lambda x, y: .55 + (y - 60) / 520, 'clip-cloth'),
        # Veil strokes run diagonally with the skirt's wind direction.
        stroke_field(dress, 1900, '#cbb894', '#fffaf0',
                     lambda x, y: 1.02 + (x - 160) / 420, 'clip-dress'),
    ]

def build(tier):
    e = []
    e += background()
    e += cloth_forms()
    e += man_forms()
    e += woman_under_veil()
    e += veil_forms()
    e += arms_hands_heads(tier)
    if tier >= 2:
        e += details()
    e += faces(tier)
    if tier == 3:
        e += tier3_strokes()
        # Restore fixed facial/hand anchors above the texture field.
        e += faces(2)
        e.append(path('M214 278 C226 276 236 284 236 294 C228 302 214 302 206 296 C202 288 206 280 214 278 Z', '#e2ac84', .92))
    return svg(''.join(e))

if __name__ == '__main__':
    for tier in (1, 2, 3):
        with open(os.path.join(OUT, f'tier{tier}.svg'), 'w') as f:
            f.write(build(tier))
    with open(os.path.join(OUT, 'skeleton.svg'), 'w') as f:
        f.write(svg(''.join(line(d, c, 2.5) for d, c in SKELETON)))
    print('done')
