#!/usr/bin/env python3
"""Girl with a Pearl Earring (Vermeer), tiers 1-3, guide v12. Canvas 380x450.
Original: ~/workspace/gallery-split/multifile/assets/pearl-earring/original.jpg
(1100x1303). Coordinates measured on 5% grid overlays (full + face crop);
colours pixel-sampled (median 11x11) then saturation raised (aged surface).
Measured anchors (% of W/H -> canvas): face left edge x=31.5% (120),
chin (40%,58.5%)=(152,263), eyes (35.5%,38%)=(135,171) / (47%,39.5%)=(179,178),
nose tip (37%,48%)=(141,216), mouth x 33-43%, y 51-55.5%,
ear (62%,47.5%), pearl centre (62.5%,54.5%)=(238,245),
yellow tail hem y=80% (360), blue tail hem y=75.5% (340),
collar tip (44%,69%)=(167,311), scarf top y=18.5% (83), knot top y=11.5% (52).
v12 improvements over previous version: soft blurred feature layers instead of
line work; face gradient dark end stops at a mid tone + translucent blurred
shadow layers; tier-3 face strokes along ellipse tangents with compressed
colour mixing; scarf tail shortened to measured hems with irregular cloth
folds; chin / left cheek edge re-measured for the look-back turn.
"""
import math, os

W, H = 380, 450
OUT = os.path.dirname(os.path.abspath(__file__))

C = dict(
    bg="#241c11", bg2="#33291a",
    blue_hi="#a9c3db", blue="#5d86ae", blue_mid="#406c96", blue_dark="#2a5178",
    blue_patch="#31597f",
    yel_hi="#f2ddae", yel="#e0c48c", yel_mid="#c8a96a", yel_shad="#9a7c46",
    tail_blue="#7d9db8", tail_blue_hi="#b9cdd9", tail_blue_dark="#4d6d8a",
    skin_hi="#f4d8c2", skin="#e6c19e", skin_mid="#cfa27c", skin_shad="#a67c58",
    skin_deep="#7d5a3e", blush="#e8a58f",
    lips="#b96a58", lips_dark="#7e4038", lips_hi="#d99a86",
    dress_hi="#cfa355", dress="#a97f3e", dress_mid="#9a7438", dress_shad="#6e5527",
    back="#4c4830", back_hi="#605c3e",
    collar="#efe9dc", collar_shad="#c9c0ac",
    pearl="#8d8272", pearl_dark="#4e453c", dark="#2a1c10",
)

# ---- measured outline shapes (shared skeleton, all tiers) ----
FACE = ("M126 144 C140 130 164 126 186 136 C209 147 226 170 232 196 "
        "C235 214 232 230 221 240 C204 253 179 262 159 264 "
        "C147 264 138 257 132 245 C124 229 120 205 121 181 "
        "C122 165 123 153 126 144 Z")
SCARF_BLUE = ("M122 134 C124 110 144 90 174 82 C205 74 234 85 249 107 "
              "C261 126 263 154 257 181 C254 196 249 207 242 211 "
              "C226 187 205 163 183 148 C160 133 138 128 120 132 Z")
KNOT = ("M174 92 C194 70 220 58 245 58 C265 58 280 72 286 94 "
        "C292 112 291 132 288 148 L260 139 C250 112 231 95 207 89 "
        "C195 86 184 87 174 92 Z")
TAIL_YEL = ("M272 118 C286 111 302 115 309 130 C314 182 317 262 320 330 "
            "C321 344 320 355 315 359 C301 362 287 361 279 356 "
            "C275 300 271 210 270 150 C270 134 270 124 272 118 Z")
TAIL_BLUE = ("M302 128 C318 141 331 170 337 212 C344 260 349 306 350 331 "
             "C343 340 330 342 319 337 C314 280 309 200 305 152 "
             "C303 140 302 133 302 128 Z")
NECK = "M178 260 C194 254 208 248 218 242 L220 262 C208 274 194 282 186 282 Z"
DRESS = ("M178 304 C162 326 150 362 139 400 C131 423 123 440 117 450 "
         "L328 450 C330 402 326 348 312 306 C304 282 294 264 282 254 "
         "C248 262 206 280 176 306 Z")
BACK = ("M214 282 C246 266 272 256 282 254 C294 264 304 282 312 306 "
        "C326 348 330 402 328 450 L262 450 C254 392 240 330 214 282 Z")
COLLAR = ("M170 312 C197 287 238 265 283 253 C287 258 288 264 286 268 "
          "C245 277 207 295 184 317 C178 316 172 315 170 312 Z")
EAR = ("M228 198 C238 194 246 200 246 210 C246 220 239 228 231 227 "
       "C226 218 225 206 228 198 Z")

FACE_POLY = [(124,140),(184,140),(226,174),(233,200),(220,246),(160,266),
             (130,248),(120,208),(120,184)]
SCARF_POLY = [(121,129),(176,82),(234,86),(258,150),(258,184),(243,215),
              (186,152),(140,129)]
KNOT_POLY = [(172,90),(216,50),(268,52),(291,94),(290,148),(262,140),(206,88)]
TAILY_POLY = [(274,118),(306,130),(316,330),(312,358),(280,356),(272,150)]
TAILB_POLY = [(300,128),(334,210),(347,332),(318,338),(303,152)]
DRESS_POLY = [(176,306),(140,404),(117,450),(328,450),(312,306),(282,254),(206,280)]


def defs():
    return f"""<defs>
<radialGradient id="bgG" cx="0.62" cy="0.34" r="0.95">
 <stop offset="0" stop-color="{C['bg2']}"/><stop offset="1" stop-color="{C['bg']}"/>
</radialGradient>
<linearGradient id="faceG" x1="0" y1="0" x2="1" y2="0.25">
 <stop offset="0" stop-color="{C['skin_hi']}"/>
 <stop offset="0.55" stop-color="{C['skin']}"/>
 <stop offset="1" stop-color="{C['skin_mid']}"/>
</linearGradient>
<linearGradient id="blueG" x1="0" y1="0" x2="1" y2="0.7">
 <stop offset="0" stop-color="{C['blue_hi']}"/>
 <stop offset="0.5" stop-color="{C['blue']}"/>
 <stop offset="1" stop-color="{C['blue_dark']}"/>
</linearGradient>
<linearGradient id="yelG" x1="0" y1="0" x2="1" y2="0.3">
 <stop offset="0" stop-color="{C['yel_shad']}"/>
 <stop offset="0.35" stop-color="{C['yel']}"/>
 <stop offset="0.7" stop-color="{C['yel_hi']}"/>
 <stop offset="1" stop-color="{C['yel_mid']}"/>
</linearGradient>
<linearGradient id="tailBlueG" x1="0" y1="0" x2="0.4" y2="1">
 <stop offset="0" stop-color="{C['tail_blue_dark']}"/>
 <stop offset="0.75" stop-color="{C['tail_blue']}"/>
 <stop offset="1" stop-color="{C['tail_blue_hi']}"/>
</linearGradient>
<linearGradient id="dressG" x1="0" y1="0" x2="1" y2="0.5">
 <stop offset="0" stop-color="{C['dress_hi']}"/>
 <stop offset="0.55" stop-color="{C['dress']}"/>
 <stop offset="1" stop-color="{C['dress_shad']}"/>
</linearGradient>
<radialGradient id="pearlG" cx="0.38" cy="0.34" r="0.85">
 <stop offset="0" stop-color="#e6dfd0"/>
 <stop offset="0.45" stop-color="{C['pearl']}"/>
 <stop offset="1" stop-color="{C['pearl_dark']}"/>
</radialGradient>
<filter id="soft2" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="2"/></filter>
<filter id="soft4" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="4"/></filter>
<filter id="soft8" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="8"/></filter>
<filter id="soft1" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="1.1"/></filter>
<clipPath id="faceClip"><path d="{FACE}"/></clipPath>
<clipPath id="scarfClip"><path d="{SCARF_BLUE}"/></clipPath>
<clipPath id="dressClip"><path d="{DRESS}"/></clipPath>
<clipPath id="tailYClip"><path d="{TAIL_YEL}"/></clipPath>
<clipPath id="tailBClip"><path d="{TAIL_BLUE}"/></clipPath>
<clipPath id="knotClip"><path d="{KNOT}"/></clipPath>
</defs>"""


def features():
    """Soft features: blurred translucent layers, minimal line work.
    Gaze toward viewer-left; far (left) eye narrower."""
    s = []
    # blush + cheek light
    s.append(f'<g clip-path="url(#faceClip)" filter="url(#soft8)">'
             f'<ellipse cx="136" cy="205" rx="17" ry="24" fill="{C["blush"]}" opacity="0.4"/>'
             f'<ellipse cx="172" cy="212" rx="20" ry="26" fill="{C["blush"]}" opacity="0.3"/>'
             f'<ellipse cx="150" cy="152" rx="30" ry="17" fill="#f8e3d0" opacity="0.55"/></g>')
    # nose: soft shadow wedge right of bridge, tip shadow, nostril blob
    s.append(f'<g filter="url(#soft2)">'
             f'<path d="M152 182 C150 196 146 208 141 216 C147 221 156 221 161 217 '
             f'C157 205 155 193 155 182 Z" fill="{C["skin_shad"]}" opacity="0.45"/>'
             f'<ellipse cx="144" cy="218" rx="11" ry="5.5" fill="{C["skin_deep"]}" opacity="0.7"/>'
             f'<ellipse cx="138" cy="211" rx="6" ry="8" fill="{C["skin_hi"]}" opacity="0.7"/></g>')
    # eyes
    for cx, cy, w, iris_dx in [(135, 171, 26, -2), (179, 178, 34, -1)]:
        s.append(f'<g filter="url(#soft1)">'
                 f'<path d="M{cx-w/2:.0f} {cy} Q{cx} {cy-w*0.34:.0f} {cx+w/2:.0f} {cy-1} '
                 f'Q{cx} {cy+w*0.3:.0f} {cx-w/2:.0f} {cy} Z" fill="#f1e8da"/>'
                 f'<ellipse cx="{cx+iris_dx}" cy="{cy}" rx="{w*0.21:.1f}" ry="{w*0.23:.1f}" fill="#4b3826"/>'
                 f'<ellipse cx="{cx+iris_dx}" cy="{cy}" rx="{w*0.1:.1f}" ry="{w*0.13:.1f}" fill="#150e07"/>'
                 f'<path d="M{cx-w/2:.0f} {cy-1} Q{cx} {cy-w*0.4:.0f} {cx+w/2:.0f} {cy-2}" fill="none" '
                 f'stroke="{C["skin_deep"]}" stroke-width="2.4" stroke-linecap="round" opacity="0.65"/>'
                 f'<ellipse cx="{cx}" cy="{cy-w*0.42:.0f}" rx="{w*0.52:.0f}" ry="4.5" '
                 f'fill="{C["skin_shad"]}" opacity="0.35"/></g>')
        s.append(f'<circle cx="{cx+iris_dx-2}" cy="{cy-2.5}" r="1.7" fill="#ffffff" opacity="0.95"/>')
        # faint brow smudge, no line
        s.append(f'<ellipse cx="{cx}" cy="{cy-13}" rx="{w*0.55:.0f}" ry="3.2" '
                 f'fill="{C["skin_deep"]}" opacity="0.16" filter="url(#soft2)"/>')
    # mouth: parted lips, soft shapes
    s.append(f'<g filter="url(#soft1)">'
             f'<path d="M129 233 C137 228 149 228 158 232 C151 237 139 238 132 237 Z" '
             f'fill="{C["lips"]}"/>'
             f'<path d="M131 237 C140 239 150 239 157 235 C153 241 144 243 137 242 '
             f'C133 241 131 239 131 237 Z" fill="{C["lips_dark"]}" opacity="0.9"/>'
             f'<path d="M133 242 C141 240 152 241 157 239 C156 248 148 253 141 252 '
             f'C136 251 132 247 133 242 Z" fill="{C["lips"]}"/>'
             f'<ellipse cx="145" cy="247" rx="7" ry="2.6" fill="{C["lips_hi"]}" opacity="0.85"/></g>')
    return "".join(s)


def face_shadows():
    """Translucent blurred shadow layers over the mid-tone gradient end."""
    return (f'<g clip-path="url(#faceClip)" filter="url(#soft8)">'
            f'<ellipse cx="226" cy="205" rx="28" ry="58" fill="{C["skin_deep"]}" opacity="0.52"/>'
            f'<path d="M150 268 C185 264 214 252 232 232 L236 272 L150 276 Z" '
            f'fill="{C["skin_shad"]}" opacity="0.4"/>'
            f'<ellipse cx="128" cy="196" rx="10" ry="42" fill="{C["skin_shad"]}" opacity="0.3"/>'
            f'</g>')


def pearl():
    return (f'<ellipse cx="238" cy="244" rx="9.5" ry="11.5" fill="url(#pearlG)"/>'
            f'<ellipse cx="234" cy="239" rx="2.8" ry="3.8" fill="#ffffff" opacity="0.95" '
            f'filter="url(#soft1)"/>'
            f'<path d="M231 252 Q238 258 246 252" fill="none" stroke="#ddd4c2" '
            f'stroke-width="1.8" stroke-linecap="round" opacity="0.65" filter="url(#soft1)"/>')


def base(detail=1):
    """Shared skeleton layers in occlusion order. detail: 1,2 (3 reuses 2 + strokes)."""
    s = [f'<rect width="{W}" height="{H}" fill="url(#bgG)"/>']
    s.append(f'<path d="{KNOT}" fill="url(#yelG)"/>')
    s.append(f'<path d="{NECK}" fill="{C["skin_mid"]}"/>')
    s.append(f'<path d="{DRESS}" fill="url(#dressG)"/>')
    s.append(f'<path d="{BACK}" fill="{C["back"]}" opacity="0.92"/>')
    s.append(f'<path d="{COLLAR}" fill="{C["collar"]}"/>')
    s.append(f'<path d="{TAIL_BLUE}" fill="url(#tailBlueG)"/>')
    s.append(f'<path d="{TAIL_YEL}" fill="url(#yelG)"/>')
    s.append(f'<path d="{FACE}" fill="url(#faceG)"/>')
    s.append(face_shadows())
    s.append(f'<path d="{SCARF_BLUE}" fill="url(#blueG)"/>')
    # dark blue patch on scarf (measured, centre-right)
    s.append(f'<g clip-path="url(#scarfClip)" filter="url(#soft4)">'
             f'<path d="M176 138 C196 126 222 130 236 148 C228 168 206 178 188 170 '
             f'C172 162 166 148 176 138 Z" fill="{C["blue_patch"]}" opacity="0.75"/>'
             f'<ellipse cx="152" cy="106" rx="34" ry="16" fill="{C["blue_hi"]}" opacity="0.55"/></g>')
    s.append(f'<path d="{EAR}" fill="{C["skin_shad"]}"/>')
    s.append(f'<ellipse cx="237" cy="212" rx="5" ry="8" fill="{C["skin_deep"]}" '
             f'opacity="0.5" filter="url(#soft2)"/>')
    # pale-blue band at yellow tail hem (measured)
    s.append(f'<g clip-path="url(#tailYClip)"><path d="M268 330 C286 336 306 336 322 330 '
             f'L322 364 L268 364 Z" fill="{C["tail_blue"]}" opacity="0.9"/></g>')
    if detail >= 2:
        s.append(detail_layers())
    s.append(features())
    s.append(pearl())
    return "".join(s)


def detail_layers():
    """Tier-2 texture: soft folds and shading (deterministic, hand-placed rules)."""
    s = []
    # scarf folds: soft curved strokes following wrap direction
    folds = []
    for i in range(9):
        x = 140 + i * 13
        folds.append(f'M{x} {96+i*3} C{x+16} {116+i*4} {x+24} {140+i*5} {x+34} {168+i*4}')
    s.append(f'<g clip-path="url(#scarfClip)" fill="none" stroke="{C["blue_dark"]}" '
             f'stroke-width="5" stroke-linecap="round" opacity="0.16" filter="url(#soft4)">'
             + "".join(f'<path d="{d}"/>' for d in folds) + "</g>")
    folds2 = [f'M{146+i*13} {92+i*3} C{160+i*13} {110+i*4} {168+i*13} {132+i*5} {178+i*13} {158+i*4}'
              for i in range(8)]
    s.append(f'<g clip-path="url(#scarfClip)" fill="none" stroke="{C["blue_hi"]}" '
             f'stroke-width="4" stroke-linecap="round" opacity="0.2" filter="url(#soft4)">'
             + "".join(f'<path d="{d}"/>' for d in folds2) + "</g>")
    # knot folds
    kf = [f'M{196+i*12} {66+i*2} C{216+i*11} {76+i*3} {236+i*10} {94+i*4} {248+i*9} {120+i*4}'
          for i in range(6)]
    s.append(f'<g clip-path="url(#knotClip)" fill="none" stroke="{C["yel_shad"]}" '
             f'stroke-width="3" stroke-linecap="round" opacity="0.45" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in kf) + "</g>")
    # tail cloth: irregular vertical folds, uneven spacing/lengths (not ruled lines)
    tf, tf_hi = [], []
    xs = [281, 287, 294, 299, 305, 310]
    for i, x in enumerate(xs):
        top = 140 + (i * 37) % 60
        bot = 330 + (i * 23) % 24
        wob = 3 + (i * 7) % 5
        tf.append(f'M{x} {top} C{x-wob} {top+70} {x+wob} {bot-70} {x-2} {bot}')
        tf_hi.append(f'M{x+3} {top+18} C{x+3-wob} {top+80} {x+3+wob} {bot-60} {x+1} {bot-8}')
    s.append(f'<g clip-path="url(#tailYClip)" fill="none" stroke="{C["yel_shad"]}" '
             f'stroke-width="3.4" stroke-linecap="round" opacity="0.5" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in tf) + "</g>")
    s.append(f'<g clip-path="url(#tailYClip)" fill="none" stroke="{C["yel_hi"]}" '
             f'stroke-width="2.6" stroke-linecap="round" opacity="0.55" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in tf_hi) + "</g>")
    bf = [f'M{312+i*8} {170+i*22} C{316+i*8} {230+i*16} {320+i*7} {290+i*10} {322+i*7} {332}'
          for i in range(4)]
    s.append(f'<g clip-path="url(#tailBClip)" fill="none" stroke="{C["tail_blue_dark"]}" '
             f'stroke-width="3" stroke-linecap="round" opacity="0.45" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in bf) + "</g>")
    # dress folds + sleeve light, back shading
    df = []
    for i in range(10):
        x = 150 + i * 15
        df.append(f'M{x} {330+(i*13)%40} C{x-6} {380} {x-10} {420} {x-12} {448}')
    s.append(f'<g clip-path="url(#dressClip)" fill="none" stroke="{C["dress_shad"]}" '
             f'stroke-width="4" stroke-linecap="round" opacity="0.35" filter="url(#soft4)">'
             + "".join(f'<path d="{d}"/>' for d in df) + "</g>")
    s.append(f'<g clip-path="url(#dressClip)" filter="url(#soft8)">'
             f'<ellipse cx="188" cy="352" rx="42" ry="66" fill="{C["dress_hi"]}" opacity="0.5"/>'
             f'<ellipse cx="292" cy="330" rx="44" ry="80" fill="{C["back_hi"]}" opacity="0.45"/>'
             f'<path d="M214 282 C240 330 254 392 262 450 L230 450 C224 390 218 330 214 282 Z" '
             f'fill="{C["dress_shad"]}" opacity="0.4"/></g>')
    # collar shading + neck shadow under jaw
    s.append(f'<path d="M184 317 C207 295 245 277 286 268 L285 274 C247 284 214 301 192 322 Z" '
             f'fill="{C["collar_shad"]}" opacity="0.65" filter="url(#soft2)"/>')
    s.append(f'<ellipse cx="202" cy="262" rx="26" ry="10" fill="{C["skin_deep"]}" '
             f'opacity="0.45" filter="url(#soft4)"/>')
    # background vignette warmth right side
    s.append(f'<ellipse cx="368" cy="330" rx="30" ry="150" fill="#3a2a16" opacity="0.5" '
             f'filter="url(#soft8)"/>')
    return "".join(s)


# ---------------- tier 3: rule-generated strokes ----------------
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

def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            if x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
    return inside

class Strokes:
    """Collect strokes merged by (colour, width, opacity) into multi-M paths."""
    def __init__(self):
        self.groups = {}
        self.count = 0
    def add(self, pts, colour, width, opacity):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        self.groups.setdefault((colour, round(width, 1), opacity), []).append(d)
        self.count += 1
    def svg(self, clip=None):
        parts = []
        for (colour, width, opacity), ds in sorted(self.groups.items()):
            parts.append(f'<path d="{" ".join(ds)}" fill="none" stroke="{colour}" '
                         f'stroke-width="{width}" stroke-linecap="round" opacity="{opacity}"/>')
        inner = "".join(parts)
        return f'<g clip-path="url(#{clip})">{inner}</g>' if clip else f"<g>{inner}</g>"

def stroke_pts(x, y, ang, length, curve=0.12):
    pts, a = [(x, y)], ang
    steps = 3
    for _ in range(steps):
        a += (rnd() - 0.5) * curve
        x += math.cos(a) * length / steps
        y += math.sin(a) * length / steps
        pts.append((x, y))
    return pts

def tier3_strokes():
    out = []
    # background: low-contrast near-horizontal paper strokes
    st = Strokes()
    for _ in range(650):
        x, y = rnd() * W, rnd() * H
        st.add(stroke_pts(x, y, (rnd() - 0.5) * 0.35, 9 + rnd() * 10),
               mix(C["bg"], C["bg2"], rnd()), 2.2, 0.5)
    out.append(st.svg())
    # face: ellipse-tangent strokes, compressed colour mixing (hi -> mid only)
    st = Strokes()
    cx, cy, rx, ry = 174, 198, 60, 72
    placed = 0
    while placed < 950:
        a = rnd() * 2 * math.pi
        d = math.sqrt(rnd()) * 1.02
        x = cx + rx * d * math.cos(a); y = cy + ry * d * math.sin(a)
        if not in_poly(x, y, FACE_POLY):
            continue
        t = 0.12 + 0.62 * ((x - 118) / 118) + (rnd() - 0.5) * 0.16  # compressed
        col = mix(C["skin_hi"], C["skin_mid"], t)
        if x > 205:
            col = mix(col, C["skin_shad"], (x - 205) / 60)
        st.add(stroke_pts(x, y, a + math.pi / 2 + (rnd()-0.5)*0.5, 6 + rnd() * 6, 0.45), col, 1.3, 0.34)
        placed += 1
    out.append(st.svg("faceClip"))
    # blue scarf: tangent strokes, colour by x (light left -> dark right)
    st = Strokes(); placed = 0
    while placed < 750:
        x = 118 + rnd() * 148; y = 74 + rnd() * 146
        if not in_poly(x, y, SCARF_POLY):
            continue
        ang = math.atan2(y - 150, x - 190) + math.pi / 2
        t = (x - 118) / 148 + (rnd() - 0.5) * 0.25
        col = mix(C["blue_hi"], C["blue_dark"], t)
        if 170 < x < 240 and 125 < y < 180 and rnd() < 0.55:
            col = mix(col, C["blue_patch"], 0.6)
        st.add(stroke_pts(x, y, ang, 8 + rnd() * 8, 0.25), col, 1.9, 0.6)
        placed += 1
    out.append(st.svg("scarfClip"))
    # knot + yellow tail: wavy vertical / wrap strokes
    st = Strokes(); placed = 0
    while placed < 420:
        x = 168 + rnd() * 128; y = 46 + rnd() * 108
        if not in_poly(x, y, KNOT_POLY):
            continue
        ang = math.atan2(y - 105, x - 235) + math.pi / 2
        col = mix(C["yel_hi"], C["yel_shad"], rnd() * 0.8)
        st.add(stroke_pts(x, y, ang, 8 + rnd() * 8, 0.3), col, 2.0, 0.6)
        placed += 1
    out.append(st.svg("knotClip"))
    st = Strokes(); placed = 0
    while placed < 520:
        x = 268 + rnd() * 52; y = 112 + rnd() * 250
        if not in_poly(x, y, TAILY_POLY):
            continue
        fold = 0.5 + 0.5 * math.sin((x - 272) * 0.55 + math.sin(y * 0.02) * 1.6)
        col = mix(C["yel_hi"], C["yel_shad"], fold * 1.0 + (rnd() - 0.5) * 0.25)
        st.add(stroke_pts(x, y, math.pi / 2 + (rnd() - 0.5) * 0.22, 11 + rnd() * 10, 0.18),
               col, 2.0, 0.6)
        placed += 1
    tail_y = st.svg("tailYClip")
    # blue tail
    st = Strokes(); placed = 0
    while placed < 300:
        x = 296 + rnd() * 56; y = 124 + rnd() * 220
        if not in_poly(x, y, TAILB_POLY):
            continue
        t = (y - 124) / 220
        col = mix(C["tail_blue_dark"], C["tail_blue_hi"], t + (rnd() - 0.5) * 0.3)
        st.add(stroke_pts(x, y, math.pi / 2 + (rnd() - 0.5) * 0.25, 10 + rnd() * 9, 0.2),
               col, 2.0, 0.6)
        placed += 1
    tail_b = st.svg("tailBClip")
    # dress: strokes along shoulder fall; gold front-left, dark olive back-right
    st = Strokes(); placed = 0
    while placed < 950:
        x = 112 + rnd() * 222; y = 250 + rnd() * 202
        if not in_poly(x, y, DRESS_POLY):
            continue
        if x > 228 + (y - 300) * 0.12:
            col = mix(C["back_hi"], C["back"], rnd())
        else:
            t = (x - 120) / 170 + (rnd() - 0.5) * 0.3
            col = mix(C["dress_hi"], C["dress_shad"], t)
        ang = math.pi / 2 + 0.35 + (rnd() - 0.5) * 0.3
        st.add(stroke_pts(x, y, ang, 10 + rnd() * 10, 0.22), col, 2.3, 0.6)
        placed += 1
    out.append(st.svg("dressClip"))
    out.append(tail_b); out.append(tail_y)
    return out


def doc(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">{defs()}{body}</svg>\n')


def main():
    t1 = doc(base(1))
    t2 = doc(base(2))
    # tier3: base(2) skeleton, strokes inserted before fixed features/pearl.
    # Rebuild order: everything in base(2) minus trailing features+pearl.
    full = base(2)
    tail = features() + pearl()
    assert full.endswith(tail)
    strokes = tier3_strokes()
    # bg strokes should sit right after bg rect: split at first path
    head, rest = full[:-len(tail)].split("/>", 1)
    collar_fix = (f'<path d="{COLLAR}" fill="{C["collar"]}"/>'
                  f'<path d="M184 317 C207 295 245 277 286 268 L285 274 C247 284 214 301 192 322 Z" '
                  f'fill="{C["collar_shad"]}" opacity="0.6" filter="url(#soft2)"/>')
    body3 = head + "/>" + strokes[0] + rest + "".join(strokes[1:]) + collar_fix + tail
    t3 = doc(body3)
    for name, svg in [("tier1.svg", t1), ("tier2.svg", t2), ("tier3.svg", t3)]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        sub = svg.count("M")  # rough; precise count printed by checker
        print(name, len(svg), "bytes")

if __name__ == "__main__":
    main()
