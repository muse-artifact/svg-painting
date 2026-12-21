#!/usr/bin/env python3
"""Millet, The Gleaners - redrawn per guide 18.0.0. Deterministic."""
import math, os
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 380, 284

_s = 20261222
def rnd():
    global _s
    _s = (_s * 16807) % 2147483647
    return (_s - 1) / 2147483646

def smooth(pts, close=True):
    """Catmull-Rom through pts -> path d."""
    p = pts
    if close:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    d = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    rng = range(len(p)) if close else range(len(p) - 1)
    for i in rng:
        p0, p1, p2, p3 = ext[i], ext[i+1], ext[i+2], ext[i+3]
        c1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
        c2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + (" Z" if close else "")

def shape(pts, fill, op=1.0, extra=""):
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<path d="{smooth(pts)}" fill="{fill}"{o}{extra}/>'

def raw(d, fill, op=1.0):
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<path d="{d}" fill="{fill}"{o}/>'

def line(pts, color, w, op=1.0, dash=""):
    o = f' opacity="{op}"' if op < 1 else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{smooth(pts, close=False)}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round"{o}{da}/>')

def ell(cx, cy, rx, ry, fill, op=1.0, rot=0):
    o = f' opacity="{op}"' if op < 1 else ""
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{o}{t}/>'

# ---------- measured shapes (canvas 380x284) ----------
SKY = [(0,0),(380,0),(380,96),(0,96)]
FIELD_FAR = [(0,92),(380,90),(380,150),(0,158)]
FIELD_MID = [(0,150),(380,142),(380,222),(0,228)]
FIELD_FG = [(0,218),(380,210),(380,284),(0,284)]
HAY1 = [(52,104),(54,78),(66,64),(82,62),(90,76),(88,104)]
HAY2 = [(84,104),(88,80),(100,68),(116,70),(122,84),(118,104)]
CART = [(114,104),(116,84),(132,78),(152,80),(154,96),(148,104)]
# Woman 1 (left, blue cap, deep bend, arm reaching down-left)
W1_SKIRT = [(118,126),(140,116),(152,128),(154,158),(152,196),(150,208),(112,208),(108,196),(110,158)]
W1_SKIRT_D = "M124 124 C135 116 146 119 150 131 C155 143 149 156 153 174 C154 190 152 200 154 207 L146 205 L138 209 L128 206 L118 209 L110 206 L106 208 C107 192 106 176 109 160 C113 143 116 132 124 124 Z"
W1_TORSO = [(88,132),(104,118),(128,110),(146,114),(142,128),(118,138),(96,142)]
W1_ARM = [(96,136),(86,158),(76,184),(68,196),(76,200),(88,178),(100,152),(104,140)]
W1_CAP = [(70,132),(78,122),(92,122),(98,134),(90,148),(76,148)]
# Woman 2 (center, rust cap, deepest bend, pink sleeve down)
W2_SKIRT = [(176,138),(202,126),(220,136),(226,166),(224,206),(222,232),(166,232),(162,206),(164,168)]
W2_SKIRT_D = "M182 136 C197 127 212 129 218 140 C225 153 219 169 224 188 C226 206 224 220 227 231 L216 229 L204 233 L192 230 L180 233 L170 230 L161 232 C162 214 160 196 164 178 C169 159 172 144 182 136 Z"
W2_TORSO = [(152,142),(168,126),(192,118),(212,122),(206,138),(182,148),(160,152)]
W2_ARM = [(160,150),(152,176),(146,206),(140,224),(150,228),(158,204),(164,172),(168,152)]
W2_CAP = [(134,142),(144,132),(158,136),(160,152),(150,164),(138,158)]
# Woman 3 (right, standing bend, pale blue, apron, sheaf in hand)
W3_SKIRT = [(276,158),(304,156),(314,176),(316,216),(314,258),(268,258),(266,216),(268,180)]
W3_SKIRT_D = "M282 156 C294 152 304 155 309 167 C314 181 309 197 314 216 C315 234 314 246 316 257 L305 255 L294 259 L283 256 L273 259 L265 257 C266 238 264 218 267 198 C271 179 273 165 282 156 Z"
W3_TORSO = [(248,104),(268,94),(296,98),(310,114),(302,132),(276,130),(256,120)]
W3_SLEEVE = [(258,112),(252,138),(254,162),(262,174),(272,168),(270,140),(270,116)]
W3_APRON = [(272,124),(304,120),(312,134),(306,168),(292,196),(276,190),(268,152)]
W3_APRON_D = "M272 124 L304 120 C310 132 309 150 302 166 L290 186 L276 180 C269 160 268 140 272 124 Z"
W3_CAP = [(232,96),(240,84),(256,86),(260,100),(250,112),(236,108)]

def base(tier):
    e = []
    e.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#cfbeb0"/>')
    e.append(shape(SKY, "#d3c2b2"))
    e.append(shape(FIELD_FAR, "#a99a76"))
    e.append(shape(FIELD_MID, "#9c8f68"))
    e.append(shape(FIELD_FG, "#554a38"))
    # distant masses
    e.append(shape(HAY1, "#9c8a62")); e.append(shape(HAY2, "#8f7d58"))
    e.append(shape(CART, "#7d704e"))
    e.append(ell(160, 94, 7, 12, "#5d5138"))            # horse mass
    e.append(shape([(292,96),(306,86),(322,88),(330,96)], "#b3a07e"))  # village roofs
    e.append(shape([(322,96),(338,86),(356,88),(364,96)], "#a89472"))
    e.append(shape([(296,92),(302,84),(314,82),(326,86),(328,92),(312,94)], "#8b8a6e", op=0.55))
    e.append(shape([(338,92),(346,85),(358,84),(366,89),(364,93),(350,94)], "#8b8a6e", op=0.5))
    if tier >= 2:
        # harvest crowd: low-contrast merged mass, no individual marks
        e.append(shape([(166,106),(176,96),(196,93),(218,94),(236,98),(242,106)], "#ab9c76", op=0.55))
        e.append(shape([(182,104),(194,97),(212,97),(224,104)], "#b7a67f", op=0.45))
        for i in range(14):
            x = 172 + rnd()*62; y = 97 + rnd()*6
            c = ["#a08c66", "#c9ba96", "#8f7d5c"][i % 3]
            e.append(shape([(x-3,y+3),(x-1,y-3-rnd()*2),(x+2,y-2),(x+3,y+3)], c, op=0.3))
        e.append(shape([(192,108),(196,99),(206,96),(215,101),(214,108)], "#b39c6c", op=0.8))
        e.append(shape([(178,115),(184,108),(194,107),(199,113),(192,116)], "#a8905f", op=0.75))
        e.append(shape([(26,111),(34,104),(48,103),(55,109),(46,112)], "#b3a075", op=0.8))
        # rider far right
        e.append(shape([(336,96),(340,90),(348,90),(350,96)], "#7a6c54", op=0.65))
    # --- woman 1 ---
    e.append(raw(W1_SKIRT_D, "#33302a"))
    e.append(raw("M98 211 L118 206 L142 208 L160 205 L170 211 L152 214 L128 213 L108 215 Z", "#3a3326", op=0.45))
    e.append(shape(W1_TORSO, "#5a4c38"))
    e.append(shape(W1_ARM, "#65543e"))
    e.append(ell(68, 199, 7, 4, "#a87f63", rot=-30))   # hand
    e.append(shape(W1_CAP, "#55707e"))
    e.append(ell(94, 140, 7, 9, "#9c7358", rot=20))    # bowed face in shadow
    # --- woman 2 ---
    e.append(raw(W2_SKIRT_D, "#262019"))
    e.append(raw("M152 235 L182 230 L210 232 L232 230 L242 236 L218 239 L188 238 L164 240 Z", "#332b20", op=0.5))
    e.append(shape(W2_TORSO, "#cdbb9c"))
    e.append(shape([(176,124),(196,118),(210,126),(200,140),(180,140)], "#b7a37f"))
    e.append(shape(W2_ARM, "#b98a7a"))
    e.append(ell(143, 229, 7, 5, "#8a5f4c", rot=15))
    e.append(shape(W2_CAP, "#8f5f4e"))
    e.append(ell(156, 152, 6, 8, "#8a6248", rot=25))
    # --- woman 3 ---
    e.append(raw(W3_SKIRT_D, "#585f58"))
    e.append(raw("M256 261 L286 256 L312 258 L330 257 L338 263 L314 266 L286 265 L266 267 Z", "#2e2820", op=0.55))
    e.append(shape(W3_TORSO, "#8f968e"))
    e.append(shape(W3_SLEEVE, "#a2a89e"))
    e.append(raw(W3_APRON_D, "#b3a482"))
    e.append(shape([(282,128),(292,126),(294,152),(288,178),(282,160)], "#c2b28e", op=0.55))
    e.append(shape([(296,126),(304,130),(302,154),(294,176),(292,150)], "#9c8a66", op=0.5))
    e.append(line([(272,126),(304,122)], "#8f7f5e", 3.2, op=0.9))  # apron waist tie
    e.append(ell(264, 176, 6, 5, "#8a6248"))
    e.append(shape(W3_CAP, "#7d6c3e"))
    e.append(ell(248, 106, 6, 8, "#966e52", rot=15))
    e.append(ell(272, 260, 10, 4, "#4a3a2c"))           # shoe
    if tier >= 2:
        e += details()
    return e

def sheaf(cx, cy, dx, dy, n=9, spread=14, color="#c8ab6d"):
    out = []
    for i in range(n):
        t = (i/(n-1) - 0.34) * spread
        out.append(line([(cx, cy), (cx+dx*0.6+t*0.4, cy+dy*0.6), (cx+dx+t, cy+dy)],
                        color, 1.1, op=0.9))
    return out

def details():
    e = []
    # sheaves
    e += sheaf(128, 110, 26, 8)          # w1 sheaf on back
    e += sheaf(214, 158, 24, 10)         # w2 sheaf at side
    e += sheaf(262, 178, -16, 52, n=11, spread=18)  # w3 sheaf hanging
    e += sheaf(352, 196, 24, 12)         # sheaf pile right
    # drapery folds
    for pts, c in [([(120,140),(116,175),(118,200)], "#1f1d18"),
                   ([(140,135),(142,170),(138,198)], "#454138"),
                   ([(185,150),(182,190),(186,224)], "#14100c"),
                   ([(208,145),(212,185),(208,220)], "#3a3126"),
                   ([(284,185),(282,220),(284,250)], "#2c4244"),
                   ([(302,180),(304,215),(300,248)], "#55706e"),
                   ([(286,135),(292,155),(290,174)], "#a8926c")]:
        e.append(line(pts, c, 1.6, op=0.7))
    # back highlight arcs (light from upper left)
    e.append(line([(96,128),(120,114),(144,114)], "#8a7554", 2.4, op=0.8))
    e.append(line([(160,136),(188,122),(210,124)], "#e8dcc0", 2.6, op=0.85))
    e.append(line([(256,102),(282,96),(304,106)], "#ccd2c6", 2.6, op=0.85))
    # stubble strokes foreground
    for i in range(70):
        x = rnd()*W; y = 205 + rnd()*72; l = 3 + rnd()*6
        c = ["#c8ab6d", "#8a7a52", "#5d5138"][i % 3]
        e.append(line([(x, y), (x+l*0.7, y-l*0.28)], c, 0.9, op=0.75))
    # field texture bands
    for i in range(36):
        x = rnd()*W; y = 118 + rnd()*80; l = 8 + rnd()*18
        e.append(line([(x, y), (x+l, y+rnd()*2-1)], "#7d7050", 1.0, op=0.32))
    return e

# ---------- tier 3 strokes ----------
def strokes_in(pts, n, colors, wdt, ang_fn, length=(5, 11), op=0.18, exclude=()):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    # point-in-polygon
    def inside_poly(poly, x, y):
        c = False; j = len(poly)-1
        for i in range(len(poly)):
            xi, yi = poly[i]; xj, yj = poly[j]
            if ((yi > y) != (yj > y)) and (x < (xj-xi)*(y-yi)/(yj-yi)+xi):
                c = not c
            j = i
        return c
    def inside(x, y):
        return inside_poly(pts, x, y) and not any(inside_poly(q, x, y) for q in exclude)
    out, tries = [], 0
    while len(out) < n and tries < n*30:
        tries += 1
        x = x0 + rnd()*(x1-x0); y = y0 + rnd()*(y1-y0)
        if not inside(x, y):
            continue
        a = ang_fn(x, y); l = length[0] + rnd()*(length[1]-length[0])
        c = colors[int(rnd()*len(colors)) % len(colors)]
        out.append(f'M{x:.1f} {y:.1f} L{x+math.cos(a)*l:.1f} {y+math.sin(a)*l:.1f}')
    # merge by color
    return out

def stroke_group(pts, n, colors, wdt, ang_fn, length=(5, 11), op=0.18, exclude=()):
    segs = strokes_in(pts, n, colors, wdt, ang_fn, length, op, exclude)
    per = {}
    # regenerate color assignment deterministically by index
    for i, s in enumerate(segs):
        per.setdefault(colors[i % len(colors)], []).append(s)
    return [f'<path d="{" ".join(v)}" fill="none" stroke="{c}" stroke-width="{wdt}" '
            f'stroke-linecap="round" opacity="{op}"/>' for c, v in per.items()]

def tier3_strokes():
    e = []
    horiz = lambda x, y: (rnd()-0.34)*0.12
    FIG = [W1_SKIRT, W1_TORSO, W2_SKIRT, W2_TORSO, W3_SKIRT, W3_TORSO, W3_APRON]
    e += stroke_group(SKY, 650, ["#d8c6b4", "#cdb9a8", "#dfd0be"], 0.7, horiz, (10, 22), 0.10, exclude=FIG)
    e += stroke_group(FIELD_FAR, 450, ["#ac9c74", "#a08e68", "#b6a67e"], 0.7, horiz, (8, 16), 0.11, exclude=FIG)
    e += stroke_group(FIELD_MID, 750, ["#a39066", "#94855e", "#ac9c70"], 0.7, horiz, (7, 14), 0.11, exclude=FIG)
    stub = lambda x, y: -0.5 + (rnd()-0.34)*0.7
    e += stroke_group(FIELD_FG, 950, ["#5f5138", "#4c4130", "#6d5f42"], 0.7, stub, (4, 8), 0.13, exclude=FIG)
    diag = lambda x, y: 0.55 + (rnd()-0.34)*0.25   # along bent backs
    drape = lambda x, y: 1.5 + (rnd()-0.34)*0.22   # vertical skirt drape
    e += stroke_group(W1_SKIRT, 300, ["#3d3a32", "#2b2924", "#48443a"], 0.7, drape, (5, 10), 0.08)
    e += stroke_group(W1_TORSO, 180, ["#66563f", "#50432f"], 0.7, diag, (4, 8), 0.09)
    e += stroke_group(W2_SKIRT, 360, ["#332b21", "#201a14", "#40362a"], 0.7, drape, (5, 10), 0.08)
    e += stroke_group(W2_TORSO, 200, ["#d8c8a6", "#c0ab84"], 0.7, diag, (4, 8), 0.09)
    e += stroke_group(W3_SKIRT, 380, ["#5f6a61", "#4c554e", "#6b756a"], 0.7, drape, (5, 10), 0.08)
    e += stroke_group(W3_TORSO, 200, ["#a3aca2", "#8f968e"], 0.7, diag, (4, 8), 0.09)
    e += stroke_group(W3_APRON, 220, ["#c4b28e", "#a8946f"], 0.7, drape, (5, 9), 0.08)
    e += stroke_group(HAY1+HAY2, 150, ["#a8946c", "#877452"], 0.7, stub, (4, 8), 0.11)
    return e

def svg(elems):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">\n' + "\n".join(elems) + "\n</svg>\n")

def skeleton():
    lines = [
        ("horizon", [(0,94),(140,92),(280,91),(380,90)]),
        ("haystack-cart-mass", [(52,104),(56,74),(78,62),(104,66),(122,78),(152,80),(156,104)]),
        ("crowd-village-band", [(166,104),(190,92),(230,92),(292,94),(330,86),(366,94)]),
        ("w1-envelope", [(68,198),(78,150),(84,126),(112,112),(148,114),(156,150),(150,204),(112,206),(104,170)]),
        ("w1-back-arm", [(146,114),(116,120),(92,140),(76,176),(68,198)]),
        ("w2-envelope", [(140,228),(150,170),(148,140),(180,122),(216,128),(228,160),(220,230),(176,232),(158,190)]),
        ("w2-back-arm", [(214,128),(184,128),(160,146),(150,190),(143,228)]),
        ("w3-envelope", [(236,100),(258,90),(300,98),(316,130),(318,200),(308,258),(274,258),(262,190),(252,130)]),
        ("w3-back-sleeve", [(306,108),(272,100),(254,118),(256,152),(264,176)]),
        ("foreground-dark-band", [(0,224),(120,216),(260,214),(380,218)]),
    ]
    e = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f4efe6"/>']
    for name, pts in lines:
        e.append(f'<path id="{name}" d="{smooth(pts, close=False)}" fill="none" '
                 f'stroke="#333" stroke-width="1.6" stroke-linecap="round"/>')
    return svg(e), lines

def construction():
    """Body construction overlay data, recorded in features.md; drawn into skeleton check only via notes."""
    return {
        "w1": ["dynamic line hip(146,118)->head(88,136)", "head cap(84,136) bowed down-left",
               "torso block bent ~70deg", "shoulder(102,130) elbow(86,162) wrist(70,194)",
               "far arm raised to sheaf(128,110)", "skirt volume to hem y206", "feet hidden by skirt"],
        "w2": ["dynamic line hip(212,126)->head(150,148)", "head cap(148,148) bowed down",
               "torso near-horizontal", "shoulder(164,146) elbow(154,188) wrist(144,224) pink sleeve",
               "far arm to sheaf(214,158)", "skirt volume hem y232"],
        "w3": ["dynamic line hip(300,128)->head(246,100)", "head cap(246,98) bowed",
               "torso leaning bend", "shoulder(262,112) elbow(256,146) wrist(264,174) holding sheaf",
               "apron block", "skirt column hem y258", "shoe(272,260)"],
    }

def count_subpaths(s):
    import re
    n = 0
    for d in re.findall(r'\bd="([^"]+)"', s):
        n += len(re.findall(r'[ML]', d)) if ' L' in d and 'C' not in d else 1
        if 'C' in d:
            n += 0  # one subpath
    n += len(re.findall(r'<(rect|ellipse|circle)\b', s))
    return n

def main():
    sk, lines = skeleton()
    open(os.path.join(OUT, "skeleton.svg"), "w").write(sk)
    t1 = svg(base(1)); open(os.path.join(OUT, "tier1.svg"), "w").write(t1)
    t2 = svg(base(2)); open(os.path.join(OUT, "tier2.svg"), "w").write(t2)
    t3 = svg(base(2) + tier3_strokes())
    open(os.path.join(OUT, "tier3.svg"), "w").write(t3)
    for name, s in [("skeleton", sk), ("tier1", t1), ("tier2", t2), ("tier3", t3)]:
        print(name, "subpaths~", count_subpaths(s), "bytes", len(s))
    print(construction())

if __name__ == "__main__":
    main()
