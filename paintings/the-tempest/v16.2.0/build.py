#!/usr/bin/env python3
"""Giorgione, The Tempest -- redrawn to guide v16.2.0.

Canvas 380x425 (H = round(380*2089/1869)).  Source photo:
gallery-split/multifile/assets/the-tempest/original.jpg (1869x2089).

Feature plan (1.4): multiple subjects / perspective depth / gradient colour
fields (sky, flesh, cloth) with near-flat walls / stroke direction follows
form, foliage is clustered dabs, sky near-horizontal / fine-to-invisible
grain / soft edges except architecture (clipped sharp) / full colour with a
teal-green dominant / single diffuse light from front-left, lightning is an
event not the key light / no text.
Techniques: layer split by occlusion; single-layer gradient bases carry the
continuous modelling (5.1 form shaping) and strokes only add texture;
foliage by pattern fill (leaf-cluster units); walls by low-contrast flat
field; lightning glow and soft edges by stroke density.

Transparency judgement (5.1): NO transparent material is claimed.  The
woman's white shawl and the soldier's shirt are opaque cloth -- no body
form shows through them, so the test (name the occluded form visible
through the material) fails.  Lightning glow, atmosphere, river reflection
and shadow are on the guide's explicit non-transparent list.  Therefore
the whole file uses zero opacity and zero blur; modelling is single-layer
gradients plus opaque strokes.
"""
import math
import os

W, H = 380, 425
SEED = 15080101


class RNG:
    def __init__(self, seed):
        self.s = seed % 2147483647 or 1

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

    def between(self, a, b):
        return a + (b - a) * self()

    def pick(self, seq):
        return seq[min(len(seq) - 1, int(self() * len(seq)))]


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return "#%02x%02x%02x" % tuple(
        round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def smooth(pts, closed=True):
    """Catmull-Rom through pts -> cubic path."""
    if len(pts) < 3:
        return "M" + " L".join("%.1f %.1f" % p for p in pts) + (" Z" if closed else "")
    ext = ([pts[-1]] + list(pts) + [pts[0], pts[1]]) if closed else \
        ([pts[0]] + list(pts) + [pts[-1]])
    d = ["M%.1f %.1f" % pts[0]]
    rng = range(len(pts)) if closed else range(len(pts) - 1)
    for i in rng:
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append("C%.1f %.1f %.1f %.1f %.1f %.1f" % (c1 + c2 + p2))
    return " ".join(d) + (" Z" if closed else "")


def shape(pts, fill, closed=True):
    return '<path d="%s" fill="%s"/>' % (smooth(pts, closed), fill)


def poly(pts, fill):
    return '<path d="M%s Z" fill="%s"/>' % (
        " L".join("%.1f %.1f" % p for p in pts), fill)


def ellipse(cx, cy, rx, ry, fill, rot=0):
    t = ' transform="rotate(%.0f %.1f %.1f)"' % (rot, cx, cy) if rot else ""
    return ('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"%s/>'
            % (cx, cy, rx, ry, fill, t))


class Strokes:
    """Merged opaque strokes bucketed by (colour, width)."""
    def __init__(self):
        self.buckets = {}
        self.dabs = []

    def dab(self, x, y, rx, ry, col, rot):
        self.dabs.append((x, y, rx, ry, col, rot))

    def add(self, pts, col, width):
        d = "M" + " L".join("%.1f %.1f" % p for p in pts)
        self.buckets.setdefault((col, round(width, 2)), []).append(d)

    def seg(self, x, y, ang, ln, col, width):
        dx, dy = math.cos(ang) * ln / 2, math.sin(ang) * ln / 2
        self.add([(x - dx, y - dy), (x + dx, y + dy)], col, width)

    def flush(self):
        out = self.render()
        self.buckets = {}
        self.dabs = []
        return out

    def render(self):
        dabs = "".join(
            '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" '
            'transform="rotate(%.0f %.1f %.1f)"/>' % (x, y, rx, ry, c, r, x, y)
            for x, y, rx, ry, c, r in self.dabs)
        return dabs + "".join(
            '<path d="%s" stroke="%s" stroke-width="%.2f" fill="none" '
            'stroke-linecap="round"/>' % (" ".join(v), k[0], k[1])
            for k, v in sorted(self.buckets.items()))


def inside(pt, pts):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _mean(palette):
    n = len(palette)
    return "#%02x%02x%02x" % tuple(
        round(sum(int(c[i:i + 2], 16) for c in palette) / n) for i in (1, 3, 5))


def _mix(a, b, t):
    return "#%02x%02x%02x" % tuple(
        round(x + (y - x) * t) for x, y in
        zip((int(a[i:i + 2], 16) for i in (1, 3, 5)),
            (int(b[i:i + 2], 16) for i in (1, 3, 5))))


def texture(st, rng, region, count, palette, ln=(4, 9), ang=0.0, spread=0.5,
            width=(1.0, 1.8), top_light=None):
    """Opaque short strokes inside a polygon; colour near local tone.
    top_light: palette index bias toward the top of the region."""
    xs = [p[0] for p in region]
    ys = [p[1] for p in region]
    placed = tries = 0
    while placed < count and tries < count * 30:
        tries += 1
        x = rng.between(min(xs), max(xs))
        y = rng.between(min(ys), max(ys))
        if not inside((x, y), region):
            continue
        if top_light is not None:
            t = (y - min(ys)) / max(1.0, max(ys) - min(ys))
            idx = int((t * 0.75 + rng() * 0.45) * len(palette))
            col = palette[max(0, min(len(palette) - 1, idx))]
        else:
            col = rng.pick(palette)
        col = _mix(col, _mean(palette), 0.92)
        st.seg(x, y, ang + rng.between(-spread, spread),
               rng.between(*ln) * 0.5, col, rng.between(*width) * 0.9)
        placed += 1


GRADIENTS = {
    # id: (x1,y1,x2,y2, [(offset, colour), ...]) userSpaceOnUse
    "sky": (0, 0, 120, 200, [(0, "#7d9a8a"), (0.45, "#4a7263"), (1, "#688a76")]),
    "cloud": (150, 30, 280, 150, [(0, "#84a08e"), (0.55, "#527a68"), (1, "#42685a")]),
    "river": (130, 188, 150, 245, [(0, "#3d5c5c"), (0.4, "#213e46"), (1, "#16282f")]),
    "grass": (0, 235, 60, 425, [(0, "#72804a"), (0.45, "#525f34"), (1, "#384626")]),
    "bank": (90, 178, 90, 215, [(0, "#97854f"), (1, "#66663a")]),
    "rock": (110, 320, 300, 410, [(0, "#8a6b48"), (0.5, "#5f4630"), (1, "#33261a")]),
    "dirt": (230, 385, 380, 425, [(0, "#c49a68"), (1, "#9a744c")]),
    "skin": (265, 240, 335, 340, [(0, "#eec9a2"), (0.6, "#dfb28a"), (1, "#c08f66")]),
    "skin-s": (5, 240, 60, 400, [(0, "#c9a075"), (1, "#96684a")]),
    "cloth": (288, 238, 335, 300, [(0, "#f4ecdc"), (0.65, "#ddd0ba"), (1, "#b3a58e")]),
    "shirt": (15, 258, 48, 305, [(0, "#ece2cf"), (1, "#c9bba2")]),
    "jacket": (0, 255, 62, 310, [(0, "#a04a55"), (1, "#6d2e39")]),
    "ruin": (0, 118, 62, 220, [(0, "#c8b294"), (1, "#9a8264")]),
    "tower": (240, 112, 288, 208, [(0, "#d3b48f"), (1, "#a1805e")]),
    "pedestal": (70, 250, 158, 308, [(0, "#b49a7c"), (1, "#84694e")]),
    "column": (98, 202, 122, 252, [(0, "#e8e2d4"), (0.55, "#b8b0a0"), (1, "#7e7668")]),
    "leaf": (0, 0, 0, 200, [(0, "#5c6838"), (1, "#333d22")]),
}

LEAF = ["#66743e", "#4f5e30", "#3d4c26", "#2f3d1e", "#24301a"]
LEAF_LIT = ["#8f9258", "#757f45", "#5a6836", "#42502a", "#2f3d20"]
BUSH = ["#5a6836", "#45552c", "#354622", "#28361c", "#1e2a16"]


def defs():
    out = []
    for gid, (x1, y1, x2, y2, stops) in GRADIENTS.items():
        s = "".join('<stop offset="%.2f" stop-color="%s"/>' % st for st in stops)
        out.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" '
                   'x1="%d" y1="%d" x2="%d" y2="%d">%s</linearGradient>'
                   % (gid, x1, y1, x2, y2, s))
    return "<defs>%s</defs>" % "".join(out)


def foliage(st, rng, region, base, count, palette=LEAF, lit=True):
    """Pattern fill: leaf-cluster dabs over a dark base mass; the rim is
    broken by dabs placed on the boundary (soft/broken edge by density)."""
    out = [shape(region, base)]
    if count:
        xs = [q[0] for q in region]; ys = [q[1] for q in region]
        placed = tries = 0
        while placed < count and tries < count * 30:
            tries += 1
            x = rng.between(min(xs), max(xs)); y = rng.between(min(ys), max(ys))
            if not inside((x, y), region):
                continue
            t = (y - min(ys)) / max(1.0, max(ys) - min(ys))
            idx = int((t * 0.72 + rng() * 0.5) * len(palette))
            col = palette[max(0, min(len(palette) - 1, idx))]
            st.dab(x, y, rng.between(2.2, 4.6), rng.between(1.5, 3.0),
                   col, rng.between(0, 180))
            placed += 1
        # rim dabs: walk the boundary, jitter outward/inward
        rim = max(12, count // 7)
        for _ in range(rim):
            i = int(rng() * len(region))
            a, b = region[i], region[(i + 1) % len(region)]
            t = rng()
            x = a[0] + (b[0] - a[0]) * t + rng.between(-3, 3)
            y = a[1] + (b[1] - a[1]) * t + rng.between(-3, 3)
            st.dab(x, y, rng.between(2.0, 4.0), rng.between(1.4, 2.6),
                   rng.pick(palette), rng.between(0, 180))
    return "".join(out)


def build(detail):
    rng = RNG(SEED + detail)
    # texture scale: tier1 none, tier2 sparse, tier3 dense
    k = {1: 0.0, 2: 0.045, 3: 0.42}[detail]
    st = Strokes()
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
         'width="%d" height="%d">' % (W, H, W, H), defs()]
    o.append('<rect x="0" y="0" width="%d" height="%d" fill="url(#sky)"/>' % (W, H))

    # ---- sky: cloud masses, glow by stroke density, lightning
    cloud = [(148, 82), (172, 58), (204, 46), (238, 50), (264, 70),
             (270, 94), (248, 118), (214, 128), (184, 120), (160, 104),
             (146, 96)]
    o.append(shape(cloud, "url(#cloud)"))
    o.append(shape([(140, 110), (175, 96), (205, 108), (195, 132),
                    (158, 134), (138, 124)], "#4a7263"))
    if detail >= 2:
        texture(st, rng, [(0, 0), (380, 0), (380, 185), (0, 185)],
                int(1500 * k), ["#6d9180", "#5d8471", "#527a68", "#75957f"],
                ln=(7, 15), spread=0.16, width=(1.0, 1.4))
    bolt = [(238, 82), (230, 96), (234, 98), (222, 116), (216, 128)]
    st.add(bolt, "#f5ecd2", 2.0 if detail > 1 else 2.4)
    if detail >= 2:
        st.add(bolt, "#fffaf0", 0.9)
    o.append(st.flush())

    # ---- far city, pale in haze (haze is not a transparent material:
    #      rendered as pale opaque shapes, no opacity)
    city = [(102, 168), (108, 156), (118, 150), (128, 156), (130, 168),
             (140, 168), (142, 152), (150, 152), (152, 170), (164, 166),
             (164, 146), (182, 146), (184, 170), (190, 170), (190, 140),
             (212, 140), (214, 168), (228, 164), (230, 176), (100, 176)]
    o.append(poly(city, "#9c8c74"))
    o.append(ellipse(116, 152, 9, 8, "#bcb096"))      # dome
    if detail >= 2:
        for x, y in [(170, 156), (198, 152), (120, 162), (206, 162)]:
            st.add([(x, y), (x, y + 6)], "#8a7a62", 1.6)
    # pale tree left of city
    o.append(foliage(st, rng, [(118, 128), (132, 108), (148, 112), (150, 136),
                               (138, 152), (122, 148)], "#7d8a58",
                     int(260 * k), LEAF_LIT))

    # ---- tower house right of bridge
    o.append(poly([(244, 130), (284, 130), (284, 206), (246, 206)], "url(#tower)"))
    o.append(poly([(240, 132), (258, 114), (280, 116), (288, 132)], "#6d5138"))
    o.append(poly([(272, 140), (286, 140), (286, 204), (274, 204)], "#e0cdb0"))
    if detail >= 2:
        for x, y, w2, h2 in [(252, 146, 7, 10), (262, 152, 5, 7),
                             (258, 178, 8, 12), (277, 168, 5, 14)]:
            o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#4a3a2c"/>'
                     % (x, y, w2, h2))
        texture(st, rng, [(244, 130), (284, 130), (284, 206), (246, 206)],
                int(320 * k), ["#c8ab84", "#b3946e", "#dcc09c"],
                ln=(5, 10), spread=0.25, width=(1.0, 1.5))
    # far-right building sliver behind tree
    o.append(poly([(356, 72), (380, 68), (380, 150), (360, 146)], "#c4a67e"))

    o.append(st.flush())
    # ---- far bank, river, bridge
    o.append(poly([(66, 186), (150, 178), (286, 182), (292, 198),
                   (240, 204), (118, 202), (70, 198)], "url(#bank)"))
    river = [(126, 196), (190, 192), (254, 196), (256, 216), (236, 236),
             (176, 240), (140, 230), (126, 214)]
    o.append(poly(river, "url(#river)"))
    if detail >= 2:
        texture(st, rng, river, int(700 * k),
                ["#2c4a50", "#1d343c", "#3d5c58", "#57705e"],
                ln=(6, 13), spread=0.14, width=(1.0, 1.7))
    o.append(poly([(122, 185), (284, 183), (284, 190), (122, 192)], "#7d6444"))
    for x in (138, 164, 206, 232):
        o.append(poly([(x, 190), (x + 10, 190), (x + 9, 216), (x + 1, 216)],
                      "#362a1e"))

    o.append(st.flush())
    # ---- left ruin with blind arches
    ruin = [(0, 122), (58, 120), (62, 150), (60, 216), (0, 220)]
    o.append(poly(ruin, "url(#ruin)"))
    o.append(poly([(0, 120), (62, 118), (62, 128), (0, 130)], "#d8c4a4"))
    for cx in (16, 44):
        arch = [(cx - 12, 206), (cx - 12, 158), (cx - 7, 144), (cx, 140),
                (cx + 7, 144), (cx + 12, 158), (cx + 12, 206)]
        o.append(shape(arch, "#ac9070"))
        o.append(ellipse(cx, 156, 6, 7, "#cdb694"))
        if detail >= 2:
            st.add([(cx - 12, 206), (cx - 12, 158), (cx - 6, 144),
                    (cx + 6, 144), (cx + 12, 158), (cx + 12, 206)],
                   "#c9b294", 1.3)
    if detail >= 2:
        texture(st, rng, ruin, int(420 * k),
                ["#bfa582", "#a98c66", "#d2ba96"], ln=(5, 10),
                spread=0.3, width=(1.0, 1.5))

    o.append(st.flush())
    # ---- trees: trunks then canopies (pattern-fill foliage)
    for x, y0, y1, w2 in [(80, 96, 232, 5), (88, 110, 224, 3.5),
                          (38, 84, 150, 4), (312, 66, 212, 11)]:
        o.append(poly([(x - w2 / 2, y1), (x - w2 / 3, y0), (x + w2 / 3, y0),
                       (x + w2 / 2, y1)], "#4a3b2a"))
    st.add([(312, 120), (296, 84), (282, 62)], "#4a3b2a", 4)
    st.add([(314, 110), (334, 78), (350, 58)], "#4a3b2a", 4)
    o.append(foliage(st, rng, [(58, 26), (74, 6), (96, 14), (118, 8),
                               (140, 30), (132, 52), (144, 74), (122, 92),
                               (128, 112), (102, 104), (88, 120), (70, 100),
                               (52, 108), (56, 78), (44, 58), (56, 44)],
                     "url(#leaf)", int(1500 * k), LEAF_LIT))
    o.append(foliage(st, rng, [(8, 52), (30, 34), (52, 44), (56, 82),
                               (40, 112), (14, 106), (2, 80)], "#46522e",
                     int(700 * k), LEAF))
    o.append(foliage(st, rng, [(248, 34), (276, 8), (312, 0), (352, 4),
                               (380, 20), (378, 58), (360, 84), (366, 112),
                               (338, 104), (330, 132), (310, 108), (292, 122),
                               (282, 92), (258, 84), (266, 58), (246, 52)],
                     "url(#leaf)", int(1900 * k), LEAF_LIT))
    # bushes right and left-mid
    o.append(foliage(st, rng, [(296, 204), (322, 178), (352, 184), (374, 204),
                               (380, 238), (372, 286), (344, 308), (316, 292),
                               (300, 262), (288, 232)],
                     "#39481f", int(1700 * k), BUSH))
    o.append(foliage(st, rng, [(0, 186), (34, 172), (62, 192), (66, 244),
                               (40, 272), (0, 268)], "#3d4c24",
                     int(900 * k), BUSH))
    o.append(foliage(st, rng, [(200, 160), (226, 148), (248, 158), (250, 178),
                               (226, 184), (202, 178)], "#4f5e30",
                     int(600 * k), LEAF))

    o.append(st.flush())
    # ---- middle / foreground grass
    grass = [(56, 226), (140, 242), (250, 242), (320, 268), (380, 300),
             (380, 425), (0, 425), (0, 306), (26, 258)]
    o.append(shape(grass, "url(#grass)"))
    if detail >= 2:
        texture(st, rng, grass, int(3200 * k),
                ["#707c44", "#5f6d38", "#4f5e30", "#7d8a4c", "#42502a"],
                ln=(3.5, 7), spread=0.65, width=(1.0, 1.5), top_light=True)

    o.append(st.flush())
    # ---- pedestal with broken columns
    o.append(poly([(72, 258), (156, 256), (156, 308), (74, 310)],
                  "url(#pedestal)"))
    o.append(poly([(68, 250), (160, 248), (162, 258), (70, 260)], "#ddd2bc"))
    o.append(poly([(100, 252), (100, 206), (104, 202), (112, 202),
                   (114, 252)], "url(#column)"))
    o.append(poly([(115, 252), (116, 212), (120, 210), (123, 252)],
                  "url(#column)"))
    o.append(ellipse(107, 203, 7, 3, "#efe8da"))
    if detail >= 2:
        for y in (272, 286, 298):
            st.add([(76, y), (152, y - 1)], "#7d6448", 1.1)
        texture(st, rng, [(72, 258), (156, 256), (156, 308), (74, 310)],
                int(420 * k), ["#a98c66", "#967a56", "#bfa27c"],
                ln=(5, 10), spread=0.3, width=(1.0, 1.5))
        o.append(poly([(148, 306), (172, 304), (174, 316), (150, 318)],
                      "#9a7c5a"))                    # fallen block

    o.append(st.flush())
    # ---- foreground rock, dirt, dark pool
    rock = [(102, 356), (118, 332), (152, 318), (204, 314), (252, 326),
            (300, 348), (328, 374), (318, 402), (258, 412), (172, 410),
            (118, 396), (100, 376)]
    o.append(shape(rock, "url(#rock)"))
    o.append(poly([(126, 332), (176, 318), (226, 326), (208, 346),
                   (148, 350), (124, 342)], "#8f6f48"))   # lit top
    o.append(poly([(104, 356), (142, 344), (170, 360), (158, 392),
                   (122, 396), (104, 376)], "#3a2a1e"))   # shadow face
    if detail >= 2:
        texture(st, rng, rock, int(650 * k),
                ["#7d5f3e", "#5f4630", "#8f6f48", "#463322"],
                ln=(5, 11), spread=0.55, width=(1.1, 1.9))
    dirt = [(238, 425), (286, 398), (344, 386), (380, 384), (380, 425)]
    o.append(shape(dirt, "url(#dirt)"))
    pool = [(66, 425), (78, 398), (140, 390), (214, 396), (238, 412),
            (226, 425)]
    o.append(poly(pool, "#1d2426"))
    if detail >= 2:
        texture(st, rng, dirt, int(500 * k),
                ["#b38a5c", "#c9a26e", "#9a744c"], ln=(4, 9), spread=0.4,
                width=(1.0, 1.6))
        texture(st, rng, pool, int(260 * k), ["#2c3436", "#232b2c"],
                ln=(6, 12), spread=0.2, width=(1.0, 1.6))

    o.append(st.flush())
    o.append(soldier(detail, rng, k, st))
    o.append(st.flush())
    o.append(woman(detail, rng, k, st))

    # foreground sprigs in front of the woman's legs
    if detail >= 2:
        for bx, by, tx, ty in [(286, 352, 272, 300), (306, 358, 318, 286),
                               (262, 348, 244, 312)]:
            st.add([(bx, by), ((bx + tx) / 2 + 3, (by + ty) / 2), (tx, ty)],
                   "#2c381e", 1.3)
            for i in range(int(26 * k) + 6):
                t = rng()
                x = bx + (tx - bx) * t + rng.between(-7, 7)
                y = by + (ty - by) * t + rng.between(-4, 4)
                st.seg(x, y, rng() * math.tau, rng.between(2.5, 5),
                       rng.pick(["#37451f", "#2c381e", "#49552c"]), 1.5)
    o.append(st.render())
    o.append("</svg>")
    svg = "".join(o)
    assert "opacity" not in svg and "<text" not in svg
    assert "<script" not in svg and "filter" not in svg
    return svg


def soldier(detail, rng, k, st):
    """Standing youth, near-profile facing picture-right (portrait table A).
    Fixed shapes (face) are drawn after texture, per 5.2 ordering."""
    o = []
    # legs and shoes
    o.append(shape([(22, 332), (34, 330), (34, 402), (28, 410), (20, 406),
                    (19, 360)], "url(#skin-s)"))
    o.append(shape([(38, 330), (52, 332), (52, 398), (46, 408), (38, 402),
                    (36, 356)], "url(#skin-s)"))
    o.append(ellipse(24, 412, 11, 5, "#2c2119"))
    o.append(ellipse(46, 410, 10, 5, "#2c2119"))
    # patterned breeches
    o.append(shape([(17, 300), (56, 298), (58, 338), (44, 346), (38, 326),
                    (32, 346), (18, 340)], "#8f7254"))
    if detail >= 2:
        for x, y, c in [(26, 312, "#a98c66"), (44, 310, "#8a6f50"),
                        (30, 326, "#b0946c"), (48, 324, "#9a7c5c")]:
            o.append(ellipse(x, y, 5, 7, c, rot=18))
    # shirt (opaque) and red jacket open over it
    o.append(shape([(18, 258), (44, 256), (50, 302), (20, 304), (14, 282)],
                   "url(#shirt)"))
    o.append(shape([(16, 256), (26, 252), (24, 306), (8, 308), (2, 282),
                    (6, 262)], "url(#jacket)"))
    o.append(shape([(42, 254), (58, 262), (62, 292), (54, 310), (44, 304),
                    (42, 278)], "url(#jacket)"))
    if detail >= 2:
        texture(st, rng, [(2, 256), (26, 252), (24, 308), (4, 308)],
                int(300 * k), ["#8c3f4a", "#7d3542", "#9c4c56"],
                ln=(4, 8), spread=0.8, width=(1.0, 1.5))
        texture(st, rng, [(42, 254), (60, 262), (62, 300), (44, 308)],
                int(300 * k), ["#8c3f4a", "#7d3542", "#9c4c56"],
                ln=(4, 8), spread=0.8, width=(1.0, 1.5))
        st.add([(30, 262), (28, 300)], "#b8a888", 1.2)
        st.add([(38, 262), (40, 298)], "#c4b498", 1.2)
    o.append(st.flush())
    # arm down to staff, hand
    o.append(shape([(8, 282), (16, 284), (14, 316), (6, 322), (3, 306)],
                   "url(#shirt)"))
    o.append(ellipse(9, 324, 5, 8, "#c99a72"))
    st.add([(16, 206), (10, 320), (6, 418)], "#a97e50", 2.2)   # staff
    # head: hair mass, profile face looking picture-right
    o.append(shape([(16, 232), (24, 222), (38, 224), (44, 238), (40, 256),
                    (26, 262), (15, 252)], "#33241a"))
    face = [(30, 230), (40, 232), (43, 240), (47, 246), (43, 249),
            (44, 254), (39, 260), (31, 258), (28, 244)]
    o.append(shape(face, "url(#skin-s)"))
    o.append(shape([(28, 228), (38, 226), (40, 236), (32, 240), (27, 236)],
                   "#3d2b1e"))                        # hair over brow
    if detail >= 2:
        # deep eye socket: short dark strokes, no invented iris (table A)
        st.add([(36, 240), (41, 241)], "#4a3423", 1.7)
        st.add([(37, 243), (41, 243)], "#6d4c33", 1.2)
        st.add([(40, 254), (44, 254)], "#8a5c40", 1.2)   # closed mouth
        st.add([(32, 258), (32, 266)], "#b98a64", 3.0)   # neck shadow
    return "".join(o)


def woman(detail, rng, k, st):
    """Seated nursing woman (portrait table B) and infant (table C).
    White shawl is opaque cloth: no form shows through it (5.1 test)."""
    o = []
    # white cloth pile on the ground to her left (picture-right)
    o.append(shape([(320, 302), (346, 294), (366, 306), (360, 330),
                    (336, 334), (322, 322)], "url(#cloth)"))
    if detail >= 2:
        for pts in [[(330, 302), (338, 320), (334, 334)],
                    [(350, 300), (352, 318), (358, 330)],
                    [(324, 314), (342, 312)]]:
            st.add(pts, "#a99a82", 1.3)
    # extended leg to picture-left foot, bent leg down to foot
    o.append(shape([(318, 282), (288, 278), (268, 288), (252, 306),
                    (238, 320), (232, 328), (244, 330), (262, 316),
                    (282, 304), (312, 302)], "url(#skin)"))
    o.append(ellipse(238, 326, 13, 5, "#e3b98f", rot=-8))     # foot
    o.append(shape([(322, 300), (300, 312), (288, 326), (300, 340),
                    (314, 352), (322, 346), (314, 330), (328, 316)],
                   "url(#skin)"))
    o.append(ellipse(318, 352, 6, 10, "#e3b98f", rot=14))     # foot
    # hip / torso mass
    o.append(shape([(296, 252), (322, 262), (334, 292), (326, 318),
                    (298, 320), (282, 300), (284, 272)], "url(#skin)"))
    o.append(shape([(306, 286), (328, 292), (330, 312), (312, 320),
                    (300, 306)], "#d9ab80"))                  # hip shading
    # shawl over shoulder (opaque), grey shadow side
    o.append(shape([(300, 240), (322, 244), (334, 268), (330, 292),
                    (306, 290), (292, 272), (292, 252)], "url(#cloth)"))
    o.append(shape([(320, 246), (334, 268), (330, 292), (318, 288),
                    (316, 264)], "#9c9182"))
    if detail >= 2:
        texture(st, rng, [(296, 242), (316, 246), (318, 288), (300, 290),
                          (292, 264)],
                int(180 * k), ["#e8dfcc", "#ddd0ba", "#efe6d4"],
                ln=(4, 8), spread=0.7, width=(1.0, 1.4))
        st.add([(306, 250), (302, 282)], "#b3a58e", 1.3)
        st.add([(316, 252), (314, 284)], "#c2b49a", 1.3)
        o.append(st.flush())
    # breast and infant at it
    o.append(ellipse(296, 272, 10, 11, "#e8bf97"))
    o.append(shape([(268, 282), (286, 274), (298, 282), (294, 296),
                    (276, 298), (266, 292)], "#eec9a2"))      # infant body
    o.append(ellipse(281, 269, 14, 13, "#b98a64"))            # head shadow rim
    o.append(ellipse(284, 270, 13, 12, "#f0cda6"))            # infant head
    o.append(shape([(274, 263), (284, 259), (293, 263), (288, 267),
                    (279, 268)], "#b98f5e"))                  # infant hair
    if detail >= 2:
        o.append(ellipse(278, 272, 3, 4, "#e3b98f"))         # ear
        st.add([(274, 262), (271, 272), (276, 282)], "#a97a54", 1.4)  # head rim
        st.add([(288, 270), (292, 271)], "#8a5c40", 1.1)    # closed eye
        st.add([(294, 276), (296, 278)], "#a97a54", 1.0)
    # arm across knees, hand on knee
    o.append(shape([(318, 272), (322, 284), (296, 294), (272, 292),
                    (264, 284), (276, 278), (300, 276)], "url(#skin)"))
    o.append(ellipse(270, 287, 9, 5, "#eec9a2", rot=-14))
    if detail >= 2:
        for i in range(3):
            st.add([(265 + i * 4, 285), (264 + i * 4, 289)], "#c99a72", 0.8)
        texture(st, rng, [(286, 280), (330, 288), (326, 318), (292, 318),
                          (282, 298)],
                int(300 * k), ["#e2b78e", "#d9ab80", "#eac39c", "#c99a72"],
                ln=(4, 8), spread=0.8, width=(1.0, 1.4))
    o.append(st.flush())
    # head: hair, face three-quarter turned picture-left, slight tilt.
    # Left eye (her right) lower than right eye; irises offset to
    # picture-left/down (viewer ~8-9 o'clock, her own right-down).
    o.append(shape([(278, 234), (288, 221), (302, 224), (308, 240),
                    (304, 258), (292, 264), (280, 254)], "#6d4c33"))
    face = [(281, 231), (295, 229), (302, 240), (299, 255), (289, 261),
            (280, 252), (278, 240)]
    o.append(shape(face, "url(#skin)"))
    o.append(shape([(280, 234), (290, 224), (302, 228), (304, 238),
                    (296, 232), (286, 232), (281, 240)], "#7d5a3e"))
    o.append(shape([(300, 232), (305, 238), (303, 252), (299, 244)],
                   "#7d5a3e"))                                # veil edge
    if detail >= 2:
        for cx, cy in [(286, 242), (297, 239.5)]:             # eye whites
            o.append(ellipse(cx, cy, 1.9, 1.15, "#e2d4be"))
        for cx, cy in [(285.1, 242.5), (296.1, 240)]:         # irises -0.9,+0.5
            o.append(ellipse(cx, cy, 0.95, 1.15, "#3a2a1e"))
        st.add([(283, 237.5), (288.5, 237)], "#8a6a50", 0.9)  # brows
        st.add([(294.5, 235), (299.5, 234.8)], "#8a6a50", 0.9)
        st.add([(290, 244), (288.5, 250), (291, 251)], "#c99a72", 1.0)  # nose
        st.add([(286.5, 255.5), (290.5, 255.8)], "#9c6650", 1.1)  # mouth
    return "".join(o)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for tier in (1, 2, 3):
        svg = build(tier)
        with open(os.path.join(here, "tier%d.svg" % tier), "w") as f:
            f.write(svg)
        print("tier%d subpaths=%d bytes=%d" % (tier, svg.count("M"), len(svg)))
