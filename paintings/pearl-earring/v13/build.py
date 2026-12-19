#!/usr/bin/env python3
"""Girl with a Pearl Earring (Vermeer), tiers 1-3, guide v13. Canvas 380x450.

Technique plan from the 1.4 feature table (see features.md):
single subject, shallow depth, gradient colour fields, strokes follow form,
invisible brush grain, soft edges, blue/yellow complementary palette,
single light source from front-left, no text.
=> occlusion layering; soft edges via gradients + blurred translucent shadow
layers; single light via position mixing (compressed on the face); tier 3 is
texture only (fine, low-opacity strokes close to the local base colour):
ellipse-tangent strokes on face/scarf/knot, fall-direction band strokes on
tails/dress, low-contrast flat field on the background.
Composition anchors and colours: measured/sampled on original.jpg
(1100x1303); skeleton coordinates carried over from the previous version
and reshaped where the check loop showed square jaw / bulbous knot /
triangular shoulder.
"""
import math, os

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

# ---- outline shapes (shared skeleton, all tiers) ----
# Face: narrow jaw sweeping up to the ear, small rounded chin (look-back turn).
FACE = ("M126 140 C142 128 167 125 189 134 C212 144 227 165 233 191 "
        "C236 209 231 225 219 236 C201 250 177 259 159 261 "
        "C147 261 137 253 130 240 C122 223 118 201 119 178 "
        "C120 162 122 149 126 140 Z")
SCARF_BLUE = ("M121 133 C126 108 147 89 176 81 C206 73 234 84 248 106 "
              "C260 125 262 152 256 179 C253 195 248 207 241 212 "
              "C228 190 207 169 185 155 C162 141 139 132 121 133 Z")
# Knot: elongated wrap leaning right, flattened top (not a round bun).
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
# Dress: convex shoulder/arm silhouette, no straight triangular edge.
DRESS = ("M174 305 C160 322 148 350 141 383 C134 410 126 432 118 450 "
         "L328 450 C330 402 326 348 312 306 C304 282 294 264 282 254 "
         "C248 262 206 280 176 306 Z")
BACK = ("M216 278 C246 262 270 254 282 254 C296 263 306 282 312 306 "
        "C326 348 330 402 328 450 L266 450 C258 390 244 328 218 280 Z")
# Collar: thin band, pointed tip at left.
COLLAR = ("M167 313 C196 289 238 268 282 256 C286 259 287 263 285 267 "
          "C246 276 210 294 186 315 C179 316 170 315 167 313 Z")
EAR = ("M227 197 C237 193 245 199 245 209 C245 219 238 227 230 226 "
       "C225 217 224 205 227 197 Z")

FACE_POLY = [(124,140),(184,138),(224,170),(232,200),(216,240),(158,264),
             (130,244),(120,206),(120,182)]
SCARF_POLY = [(121,129),(176,80),(234,84),(258,148),(256,182),(242,214),
              (186,150),(140,128)]
KNOT_POLY = [(170,91),(214,52),(266,52),(290,92),(289,148),(261,138),(206,87)]
TAILY_POLY = [(273,116),(306,129),(315,328),(311,357),(281,355),(272,150)]
TAILB_POLY = [(301,127),(332,208),(345,331),(319,337),(304,152)]
DRESS_POLY = [(176,306),(148,372),(128,432),(118,450),(328,450),(312,306),
              (282,254),(206,280)]


def defs():
    return f"""<defs>
<radialGradient id="bgG" cx="0.4" cy="0.36" r="0.95">
 <stop offset="0" stop-color="{C['bg2']}"/><stop offset="1" stop-color="{C['bg']}"/>
</radialGradient>
<linearGradient id="faceG" x1="0" y1="0" x2="1" y2="0.3">
 <stop offset="0" stop-color="{C['skin_hi']}"/>
 <stop offset="0.45" stop-color="{C['skin']}"/>
 <stop offset="0.8" stop-color="{C['skin_mid']}"/>
 <stop offset="1" stop-color="{C['skin_shad']}"/>
</linearGradient>
<linearGradient id="blueG" x1="0" y1="0" x2="1" y2="0.75">
 <stop offset="0" stop-color="{C['blue_hi']}"/>
 <stop offset="0.38" stop-color="{C['blue']}"/>
 <stop offset="0.72" stop-color="{C['blue_mid']}"/>
 <stop offset="1" stop-color="{C['blue_dark']}"/>
</linearGradient>
<linearGradient id="yelG" x1="0" y1="0" x2="1" y2="0.25">
 <stop offset="0" stop-color="{C['yel_shad']}"/>
 <stop offset="0.3" stop-color="{C['yel']}"/>
 <stop offset="0.62" stop-color="{C['yel_hi']}"/>
 <stop offset="1" stop-color="{C['yel_mid']}"/>
</linearGradient>
<linearGradient id="tailBlueG" x1="0" y1="0" x2="0.35" y2="1">
 <stop offset="0" stop-color="{C['tail_blue_dark']}"/>
 <stop offset="0.7" stop-color="{C['tail_blue']}"/>
 <stop offset="1" stop-color="{C['tail_blue_hi']}"/>
</linearGradient>
<linearGradient id="dressG" x1="0" y1="0" x2="1" y2="0.45">
 <stop offset="0" stop-color="{C['dress_hi']}"/>
 <stop offset="0.5" stop-color="{C['dress']}"/>
 <stop offset="1" stop-color="{C['dress_shad']}"/>
</linearGradient>
<radialGradient id="pearlG" cx="0.36" cy="0.32" r="0.9">
 <stop offset="0" stop-color="#e9e2d2"/>
 <stop offset="0.4" stop-color="{C['pearl']}"/>
 <stop offset="1" stop-color="{C['pearl_dark']}"/>
</radialGradient>
<filter id="soft1" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="1.1"/></filter>
<filter id="soft2" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="2"/></filter>
<filter id="soft4" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="4"/></filter>
<filter id="soft8" x="-60%" y="-60%" width="220%" height="220%">
 <feGaussianBlur stdDeviation="8"/></filter>
<clipPath id="faceClip"><path d="{FACE}"/></clipPath>
<clipPath id="scarfClip"><path d="{SCARF_BLUE}"/></clipPath>
<clipPath id="dressClip"><path d="{DRESS}"/></clipPath>
<clipPath id="tailYClip"><path d="{TAIL_YEL}"/></clipPath>
<clipPath id="tailBClip"><path d="{TAIL_BLUE}"/></clipPath>
<clipPath id="knotClip"><path d="{KNOT}"/></clipPath>
</defs>"""


def features():
    """Fixed shapes: soft blurred modelling, no line work. Gaze to viewer-left;
    far (left) eye narrower; iris small, white showing on the gaze side."""
    s = []
    # blush + forehead light
    s.append(f'<g clip-path="url(#faceClip)" filter="url(#soft8)">'
             f'<ellipse cx="137" cy="204" rx="15" ry="22" fill="{C["blush"]}" opacity="0.38"/>'
             f'<ellipse cx="170" cy="210" rx="18" ry="24" fill="{C["blush"]}" opacity="0.26"/>'
             f'<ellipse cx="148" cy="151" rx="29" ry="16" fill="#f9e6d2" opacity="0.55"/></g>')
    # nose: highlight ridge on lit side, soft shadow wedge, tip/nostril shadow
    s.append(f'<g filter="url(#soft2)">'
             f'<path d="M150 186 C148 197 145 206 141 213 C147 218 155 218 160 214 '
             f'C156 204 154 195 154 186 Z" fill="{C["skin_shad"]}" opacity="0.38"/>'
             f'<ellipse cx="143" cy="216" rx="10" ry="5" fill="{C["skin_deep"]}" opacity="0.62"/>'
             f'<path d="M142 188 C140 198 137 206 135 211" fill="none" stroke="{C["skin_hi"]}" '
             f'stroke-width="3.4" stroke-linecap="round" opacity="0.5"/></g>')
    # eyes: (cx, cy, width, iris offset toward gaze)
    for cx, cy, w, iris_dx in [(134, 170, 23, -3), (176, 177, 30, -4)]:
        s.append(f'<g filter="url(#soft1)">'
                 f'<ellipse cx="{cx}" cy="{cy-w*0.34:.0f}" rx="{w*0.54:.0f}" ry="4.2" '
                 f'fill="{C["skin_shad"]}" opacity="0.38"/>'
                 f'<path d="M{cx-w/2:.0f} {cy} Q{cx} {cy-w*0.32:.0f} {cx+w/2:.0f} {cy-1} '
                 f'Q{cx} {cy+w*0.27:.0f} {cx-w/2:.0f} {cy} Z" fill="#e7dac6"/>'
                 f'<ellipse cx="{cx+iris_dx}" cy="{cy-0.5}" rx="{w*0.19:.1f}" ry="{w*0.22:.1f}" fill="#4b3826"/>'
                 f'<ellipse cx="{cx+iris_dx}" cy="{cy-0.5}" rx="{w*0.08:.1f}" ry="{w*0.11:.1f}" fill="#150e07"/>'
                 f'<path d="M{cx-w/2:.0f} {cy-1} Q{cx} {cy-w*0.38:.0f} {cx+w/2:.0f} {cy-2}" fill="none" '
                 f'stroke="{C["skin_deep"]}" stroke-width="2" stroke-linecap="round" opacity="0.6"/>'
                 f'<path d="M{cx-w*0.34:.0f} {cy+w*0.3:.0f} Q{cx} {cy+w*0.42:.0f} {cx+w*0.36:.0f} {cy+w*0.24:.0f}" '
                 f'fill="none" stroke="{C["skin_shad"]}" stroke-width="1.4" stroke-linecap="round" opacity="0.45"/></g>')
        s.append(f'<circle cx="{cx+iris_dx-1.6}" cy="{cy-2.2}" r="1.4" fill="#ffffff" opacity="0.95"/>')
        # brow: barely visible smudge
        s.append(f'<ellipse cx="{cx}" cy="{cy-11}" rx="{w*0.5:.0f}" ry="2.8" '
                 f'fill="{C["skin_deep"]}" opacity="0.14" filter="url(#soft2)"/>')
    # mouth: parted lips, smaller than previous version, glossy lower lip
    s.append(f'<g filter="url(#soft1)">'
             f'<path d="M128 231 C137 226 150 226 159 230 C151 235 139 236 132 235 Z" '
             f'fill="{C["lips_dark"]}" opacity="0.85"/>'
             f'<path d="M132 235 C141 236.5 151 236.5 157 233.5 C152 237.5 144 238.5 138 237.8 '
             f'C134.5 237.4 132.4 236.4 132 235 Z" fill="#4a2a22"/>'
             f'<path d="M133 239 C141 237 152 238 158 236 C157 246 149 252 141 251 '
             f'C137 249 133 245 134 240 Z" fill="{C["lips"]}"/>'
             f'<ellipse cx="144" cy="245" rx="6" ry="2.3" fill="{C["lips_hi"]}" opacity="0.9"/>'
             f'<ellipse cx="145" cy="256" rx="9" ry="3.4" fill="{C["skin_shad"]}" opacity="0.3"/></g>')
    return "".join(s)


def face_shadows():
    """Soft-edge shadow side: blurred translucent layers over the gradient.
    Right cheek reaches the sampled shadow value; jaw/neck junction soft."""
    return (f'<g clip-path="url(#faceClip)" filter="url(#soft8)">'
            f'<ellipse cx="226" cy="202" rx="28" ry="57" fill="{C["skin_deep"]}" opacity="0.7"/>'
            f'<ellipse cx="212" cy="226" rx="24" ry="34" fill="{C["skin_shad"]}" opacity="0.42"/>'
            f'<path d="M148 268 C184 264 212 252 230 230 L236 274 L148 278 Z" '
            f'fill="{C["skin_shad"]}" opacity="0.38"/>'
            f'<ellipse cx="127" cy="196" rx="9" ry="40" fill="{C["skin_shad"]}" opacity="0.26"/>'
            f'<ellipse cx="176" cy="138" rx="52" ry="12" fill="{C["skin_shad"]}" opacity="0.34"/>'
            f'<path d="M162 196 C182 208 200 226 210 246 L196 258 C182 238 170 216 162 196 Z" '
            f'fill="{C["skin_shad"]}" opacity="0.3"/>'
            f'<ellipse cx="204" cy="168" rx="20" ry="26" fill="{C["skin_shad"]}" opacity="0.3"/>'
            f'</g>')


def pearl():
    """Fixed shape under the ear: dark grey body, small bright highlight,
    lower rim reflection; mostly in shadow."""
    return (f'<ellipse cx="237" cy="228" rx="4" ry="6" fill="{C["dark"]}" opacity="0.55" '
            f'filter="url(#soft2)"/>'
            f'<ellipse cx="237" cy="241" rx="7.8" ry="9.8" fill="url(#pearlG)"/>'
            f'<ellipse cx="233.8" cy="236.8" rx="2.2" ry="3" fill="#ffffff" opacity="0.95" '
            f'filter="url(#soft1)"/>'
            f'<ellipse cx="237" cy="247" rx="7.4" ry="5.4" fill="{C["pearl_dark"]}" opacity="0.45" '
            f'filter="url(#soft2)"/>'
            f'<path d="M231.5 249 Q237 254 243.5 249" fill="none" stroke="#ddd4c2" '
            f'stroke-width="1.6" stroke-linecap="round" opacity="0.6" filter="url(#soft1)"/>')


def base(detail=1):
    """Skeleton in occlusion order. detail 1 = tier1, 2 = tier2 (tier3 adds strokes)."""
    s = [f'<rect width="{W}" height="{H}" fill="url(#bgG)"/>']
    s.append(f'<path d="{KNOT}" fill="url(#yelG)"/>')
    s.append(f'<g clip-path="url(#knotClip)" fill="none" stroke-linecap="round" filter="url(#soft2)">'
             f'<path d="M186 84 C214 66 248 62 276 78" stroke="{C["yel_shad"]}" stroke-width="5" opacity="0.5"/>'
             f'<path d="M196 94 C224 78 254 76 282 94" stroke="{C["yel_hi"]}" stroke-width="5" opacity="0.55"/>'
             f'<path d="M214 100 C240 88 264 90 286 108" stroke="{C["yel_shad"]}" stroke-width="4.4" opacity="0.45"/>'
             f'</g>')
    s.append(f'<path d="{NECK}" fill="{C["skin_shad"]}"/>')
    s.append(f'<path d="{DRESS}" fill="url(#dressG)"/>')
    s.append(f'<path d="{BACK}" fill="{C["back"]}" opacity="0.94"/>')
    s.append(f'<path d="M208 240 C232 232 260 240 282 254 L286 268 C258 262 228 254 208 240 Z" '
             f'fill="#2e2416" opacity="0.9" filter="url(#soft4)"/>')
    s.append(f'<path d="{COLLAR}" fill="{C["collar"]}"/>')
    s.append(f'<g clip-path="url(#dressClip)" filter="url(#soft4)">'
             f'<path d="M180 318 C214 296 252 280 288 270 L290 284 C254 294 220 310 192 330 Z" '
             f'fill="{C["dress_shad"]}" opacity="0.45"/></g>')
    s.append(f'<path d="{TAIL_BLUE}" fill="url(#tailBlueG)"/>')
    s.append(f'<path d="{TAIL_YEL}" fill="url(#yelG)"/>')
    s.append(f'<path d="M268 122 C282 108 302 108 312 124 C314 138 312 150 306 156 '
             f'C294 148 280 146 270 150 C266 140 266 130 268 122 Z" fill="url(#yelG)"/>')
    s.append(f'<path d="M270 148 C282 142 296 144 306 154" fill="none" stroke="{C["yel_shad"]}" '
             f'stroke-width="4" stroke-linecap="round" opacity="0.55" filter="url(#soft2)"/>')
    s.append(f'<path d="{FACE}" fill="url(#faceG)"/>')
    s.append(face_shadows())
    s.append(f'<path d="{SCARF_BLUE}" fill="url(#blueG)"/>')
    # irregular dark-blue patch centre-right + pale light top-left (sampled)
    s.append(f'<g clip-path="url(#scarfClip)" filter="url(#soft4)">'
             f'<path d="M174 140 C188 128 204 132 210 142 C218 134 232 140 237 152 '
             f'C230 170 208 180 190 172 C174 164 165 150 174 140 Z" '
             f'fill="{C["blue_patch"]}" opacity="0.72"/>'
             f'<ellipse cx="150" cy="103" rx="34" ry="16" fill="{C["blue_hi"]}" opacity="0.68"/>'
             f'<ellipse cx="250" cy="186" rx="17" ry="34" fill="{C["blue_dark"]}" opacity="0.55"/></g>')
    s.append(f'<path d="M214 232 C228 224 244 226 252 238 L254 268 C240 262 224 250 214 232 Z" '
             f'fill="#3a2c1c" opacity="0.85" filter="url(#soft4)"/>')
    s.append(f'<g clip-path="url(#tailYClip)" filter="url(#soft4)">'
             f'<ellipse cx="294" cy="132" rx="22" ry="16" fill="{C["yel_shad"]}" opacity="0.55"/></g>')
    s.append(f'<path d="{EAR}" fill="{C["skin_shad"]}"/>')
    s.append(f'<ellipse cx="236" cy="211" rx="4.6" ry="7.4" fill="{C["skin_deep"]}" '
             f'opacity="0.5" filter="url(#soft2)"/>')
    # pale-blue band at yellow tail hem
    s.append(f'<g clip-path="url(#tailYClip)"><path d="M268 332 C285 337 304 337 320 332 '
             f'L320 364 L268 364 Z" fill="{C["tail_blue"]}" opacity="0.88"/></g>')
    if detail >= 2:
        s.append(detail_layers())
    s.append(features())
    s.append(pearl())
    return "".join(s)


def detail_layers():
    """Tier-2 texture: soft fold bands following each form (順形體)."""
    s = []
    # tail: wide soft fold bands (dark/light) so the cloth reads as folds, not a slab
    s.append(f'<g clip-path="url(#tailYClip)" filter="url(#soft4)">'
             f'<path d="M283 140 C280 220 281 300 284 356 L294 356 C291 290 290 210 293 140 Z" fill="{C["yel_shad"]}" opacity="0.5"/>'
             f'<path d="M296 140 C294 220 295 300 298 356 L307 356 C304 290 303 210 306 140 Z" fill="{C["yel_hi"]}" opacity="0.55"/>'
             f'<path d="M309 150 C308 230 309 300 311 354 L318 352 C316 290 315 220 315 150 Z" fill="{C["yel_shad"]}" opacity="0.42"/></g>')
    s.append(f'<g clip-path="url(#tailBClip)" filter="url(#soft4)">'
             f'<path d="M318 180 C322 240 326 300 328 336 L337 334 C334 280 330 225 326 180 Z" fill="{C["tail_blue_hi"]}" opacity="0.5"/></g>')
    # dress: gathered folds near back boundary + lower shadow
    s.append(f'<g clip-path="url(#dressClip)" fill="none" stroke="{C["dress_shad"]}" '
             f'stroke-width="3.6" stroke-linecap="round" opacity="0.4" filter="url(#soft2)">'
             + "".join(f'<path d="M{238+i*9} {330+i*4} C{244+i*9} {348+i*4} {248+i*9} {366+i*4} {250+i*9} {384+i*4}"/>'
                       for i in range(6)) + "</g>")
    s.append(f'<g clip-path="url(#dressClip)" filter="url(#soft8)">'
             f'<ellipse cx="200" cy="448" rx="90" ry="42" fill="{C["dress_shad"]}" opacity="0.42"/></g>')
    # scarf wrap folds
    folds = [f'M{140+i*13} {96+i*3} C{156+i*13} {116+i*4} {164+i*13} {140+i*5} {174+i*13} {168+i*4}'
             for i in range(9)]
    s.append(f'<g clip-path="url(#scarfClip)" fill="none" stroke="{C["blue_dark"]}" '
             f'stroke-width="5" stroke-linecap="round" opacity="0.15" filter="url(#soft4)">'
             + "".join(f'<path d="{d}"/>' for d in folds) + "</g>")
    folds2 = [f'M{146+i*13} {92+i*3} C{160+i*13} {110+i*4} {168+i*13} {132+i*5} {178+i*13} {158+i*4}'
              for i in range(8)]
    s.append(f'<g clip-path="url(#scarfClip)" fill="none" stroke="{C["blue_hi"]}" '
             f'stroke-width="4" stroke-linecap="round" opacity="0.18" filter="url(#soft4)">'
             + "".join(f'<path d="{d}"/>' for d in folds2) + "</g>")
    # knot wrap folds (diagonal)
    kf = [f'M{196+i*12} {64+i*2} C{216+i*11} {74+i*3} {236+i*10} {92+i*4} {248+i*9} {118+i*4}'
          for i in range(6)]
    s.append(f'<g clip-path="url(#knotClip)" fill="none" stroke="{C["yel_shad"]}" '
             f'stroke-width="3" stroke-linecap="round" opacity="0.42" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in kf) + "</g>")
    kf2 = [f'M{202+i*12} {60+i*2} C{222+i*11} {70+i*3} {240+i*10} {88+i*4} {252+i*9} {112+i*4}'
           for i in range(5)]
    s.append(f'<g clip-path="url(#knotClip)" fill="none" stroke="{C["yel_hi"]}" '
             f'stroke-width="2.6" stroke-linecap="round" opacity="0.5" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in kf2) + "</g>")
    # tail cloth: irregular vertical fold bands, uneven spacing/lengths
    tf, tf_hi = [], []
    for i, x in enumerate([281, 287, 294, 299, 305, 310]):
        top = 140 + (i * 37) % 60
        bot = 328 + (i * 23) % 24
        wob = 3 + (i * 7) % 5
        tf.append(f'M{x} {top} C{x-wob} {top+70} {x+wob} {bot-70} {x-2} {bot}')
        tf_hi.append(f'M{x+3} {top+18} C{x+3-wob} {top+80} {x+3+wob} {bot-60} {x+1} {bot-8}')
    s.append(f'<g clip-path="url(#tailYClip)" fill="none" stroke="{C["yel_shad"]}" '
             f'stroke-width="3.4" stroke-linecap="round" opacity="0.48" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in tf) + "</g>")
    s.append(f'<g clip-path="url(#tailYClip)" fill="none" stroke="{C["yel_hi"]}" '
             f'stroke-width="2.6" stroke-linecap="round" opacity="0.52" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in tf_hi) + "</g>")
    bf = [f'M{312+i*8} {170+i*22} C{316+i*8} {230+i*16} {320+i*7} {290+i*10} {322+i*7} {330}'
          for i in range(4)]
    s.append(f'<g clip-path="url(#tailBClip)" fill="none" stroke="{C["tail_blue_dark"]}" '
             f'stroke-width="3" stroke-linecap="round" opacity="0.42" filter="url(#soft2)">'
             + "".join(f'<path d="{d}"/>' for d in bf) + "</g>")
    # dress: sleeve light, vertical fold shadows, back shading, soft right edge
    df = [f'M{152+i*14} {332+(i*13)%38} C{146+i*14} {382} {142+i*14} {420} {140+i*14} {448}'
          for i in range(7)]
    s.append(f'<g clip-path="url(#dressClip)" fill="none" stroke="{C["dress_shad"]}" '
             f'stroke-width="4.4" stroke-linecap="round" opacity="0.34" filter="url(#soft4)">'
             + "".join(f'<path d="{d}"/>' for d in df) + "</g>")
    s.append(f'<g clip-path="url(#dressClip)" filter="url(#soft8)">'
             f'<ellipse cx="186" cy="350" rx="40" ry="64" fill="{C["dress_hi"]}" opacity="0.48"/>'
             f'<ellipse cx="294" cy="328" rx="42" ry="78" fill="{C["back_hi"]}" opacity="0.4"/>'
             f'<ellipse cx="326" cy="380" rx="20" ry="90" fill="{C["bg"]}" opacity="0.55"/>'
             f'<path d="M218 280 C244 328 258 390 266 450 L234 450 C228 388 222 328 218 280 Z" '
             f'fill="{C["dress_shad"]}" opacity="0.38"/></g>')
    # collar shading (grey toward right) + neck shadow under jaw
    s.append(f'<path d="M185 315 C209 293 246 275 286 266 L285 271 C248 281 216 298 193 319 Z" '
             f'fill="{C["collar_shad"]}" opacity="0.6" filter="url(#soft2)"/>')
    s.append(f'<ellipse cx="200" cy="263" rx="25" ry="9.5" fill="{C["skin_deep"]}" '
             f'opacity="0.42" filter="url(#soft4)"/>')
    # faint warm glow in background right of the tails
    s.append(f'<ellipse cx="368" cy="330" rx="28" ry="145" fill="#382a15" opacity="0.45" '
             f'filter="url(#soft8)"/>')
    return "".join(s)


# ---------------- tier 3: texture-only strokes (invisible grain) ----------------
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
    """Strokes merged by (colour, width, opacity) into multi-M paths."""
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
    for _ in range(3):
        a += (rnd() - 0.5) * curve
        x += math.cos(a) * length / 3
        y += math.sin(a) * length / 3
        pts.append((x, y))
    return pts

# fixed-feature exclusion zones on the face (eyes, nose tip, mouth)
EXCL = [(118, 152, 152, 186), (158, 158, 198, 194), (126, 200, 162, 224),
        (122, 222, 166, 258)]

def tier3_strokes():
    out = []
    # background: low-contrast flat field (平塗), near-horizontal, +-3% lightness
    st = Strokes()
    for _ in range(750):
        x, y = rnd() * W, rnd() * H
        st.add(stroke_pts(x, y, (rnd() - 0.5) * 0.3, 10 + rnd() * 10),
               mix(C["bg"], C["bg2"], 0.25 + rnd() * 0.5), 2.4, 0.28)
    out.append(st.svg())
    # face: ellipse-tangent, position mixing compressed, texture only
    st = Strokes(); placed = 0
    cx, cy, rx, ry = 174, 198, 60, 72
    while placed < 1000:
        a = rnd() * 2 * math.pi
        d = math.sqrt(rnd()) * 1.02
        x = cx + rx * d * math.cos(a); y = cy + ry * d * math.sin(a)
        if not in_poly(x, y, FACE_POLY):
            continue
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in EXCL):
            continue
        t = 0.1 + 0.68 * ((x - 118) / 118) + (rnd() - 0.5) * 0.12
        col = mix(C["skin_hi"], C["skin_deep"], t * 0.92)
        st.add(stroke_pts(x, y, a + math.pi / 2 + (rnd() - 0.5) * 0.45,
                          5 + rnd() * 5, 0.4), col, 1.1, 0.12)
        placed += 1
    out.append(st.svg("faceClip"))
    # blue scarf: tangent to wrap, colour by position (light left -> dark right)
    st = Strokes(); placed = 0
    while placed < 700:
        x = 118 + rnd() * 148; y = 72 + rnd() * 148
        if not in_poly(x, y, SCARF_POLY):
            continue
        ang = math.atan2(y - 152, x - 192) + math.pi / 2
        t = (x - 118) / 148 * 0.92 + (y - 72) / 148 * 0.18 + (rnd() - 0.5) * 0.16
        col = mix(C["blue_hi"], C["blue_dark"], t)
        if 168 < x < 240 and 124 < y < 180 and rnd() < 0.5:
            col = mix(col, C["blue_patch"], 0.55)
        st.add(stroke_pts(x, y, ang, 7 + rnd() * 7, 0.22), col, 1.4, 0.24)
        placed += 1
    out.append(st.svg("scarfClip"))
    # knot: wrap-tangent
    st = Strokes(); placed = 0
    while placed < 380:
        x = 166 + rnd() * 128; y = 46 + rnd() * 108
        if not in_poly(x, y, KNOT_POLY):
            continue
        ang = math.atan2(y - 108, x - 238) + math.pi / 2
        col = mix(C["yel_hi"], C["yel_shad"], 0.15 + rnd() * 0.65)
        st.add(stroke_pts(x, y, ang, 7 + rnd() * 7, 0.26), col, 1.4, 0.26)
        placed += 1
    out.append(st.svg("knotClip"))
    # yellow tail: vertical fall bands (fold phase)
    st = Strokes(); placed = 0
    while placed < 520:
        x = 268 + rnd() * 52; y = 110 + rnd() * 252
        if not in_poly(x, y, TAILY_POLY):
            continue
        if y > 330:  # pale-blue hem band
            col = mix(C["tail_blue"], C["tail_blue_hi"], rnd() * 0.7)
        else:
            fold = 0.5 + 0.5 * math.sin((x - 272) * 0.55 + math.sin(y * 0.02) * 1.6)
            col = mix(C["yel_hi"], C["yel_shad"], 0.12 + fold * 0.72 + (rnd() - 0.5) * 0.16)
        st.add(stroke_pts(x, y, math.pi / 2 + (rnd() - 0.5) * 0.18, 10 + rnd() * 9, 0.15),
               col, 1.5, 0.2)
        placed += 1
    tail_y = st.svg("tailYClip")
    # blue tail: vertical fall, dark top -> pale hem
    st = Strokes(); placed = 0
    while placed < 300:
        x = 296 + rnd() * 56; y = 122 + rnd() * 222
        if not in_poly(x, y, TAILB_POLY):
            continue
        t = (y - 122) / 222
        col = mix(C["tail_blue_dark"], C["tail_blue_hi"], t * 0.9 + (rnd() - 0.5) * 0.2)
        st.add(stroke_pts(x, y, math.pi / 2 + (rnd() - 0.5) * 0.2, 9 + rnd() * 8, 0.17),
               col, 1.5, 0.2)
        placed += 1
    tail_b = st.svg("tailBClip")
    # dress: fall-direction bands; gold front-left, dark olive back-right
    st = Strokes(); placed = 0
    while placed < 900:
        x = 110 + rnd() * 224; y = 248 + rnd() * 204
        if not in_poly(x, y, DRESS_POLY):
            continue
        if x > 230 + (y - 300) * 0.12:
            col = mix(C["back_hi"], C["back"], 0.2 + rnd() * 0.7)
        else:
            fold = 0.5 + 0.5 * math.sin(x * 0.16 + math.sin(y * 0.015) * 2.0)
            t = (x - 118) / 180 * 0.55 + fold * 0.35 + (rnd() - 0.5) * 0.16
            col = mix(C["dress_hi"], C["dress_shad"], t)
        ang = math.pi / 2 + 0.3 + (rnd() - 0.5) * 0.26
        st.add(stroke_pts(x, y, ang, 9 + rnd() * 9, 0.19), col, 1.6, 0.22)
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
    full = base(2)
    tail = features() + pearl()
    assert full.endswith(tail)
    strokes = tier3_strokes()
    head, rest = full[:-len(tail)].split("/>", 1)
    collar_fix = (f'<path d="{COLLAR}" fill="{C["collar"]}"/>'
                  f'<path d="M185 315 C209 293 246 275 286 266 L285 271 C248 281 216 298 193 319 Z" '
                  f'fill="{C["collar_shad"]}" opacity="0.55" filter="url(#soft2)"/>')
    body3 = head + "/>" + strokes[0] + rest + "".join(strokes[1:]) + collar_fix + tail
    t3 = doc(body3)
    for name, svg in [("tier1.svg", t1), ("tier2.svg", t2), ("tier3.svg", t3)]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        print(name, len(svg), "bytes")

if __name__ == "__main__":
    main()
