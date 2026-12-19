#!/usr/bin/env python3
"""Millet, The Gleaners (1857) -- redrawn to guide v16.2.0.

Canvas 380x284 (H = round(380*958/1280)), horizon y~86.
Source: gallery-split/multifile/assets/the-gleaners/original.jpg.

Feature plan (1.4): multiple subjects (three women) / perspective depth /
gradient colour fields (sky, field, cloth modelling) / horizontal bands in
sky and field turning to short upright stubble strokes in the foreground,
cloth strokes follow folds / invisible grain (stubble is picture content,
not brush grain) / soft edges / limited earth palette with blue, red and
blue-grey accents / single low side-back light, foreground dark, distance
hazy / no text.
Techniques: occlusion layering; single-layer gradient bases carry sky,
field and garment modelling (5.1 form shaping), opaque low-contrast
strokes add texture only; distant haze is pale opaque shapes.

Transparency judgement (5.1): NO transparent material is claimed.  Aprons
and headscarves are opaque -- no body form shows through them, so the
occluded-form test fails.  Atmospheric haze is on the guide's explicit
non-transparent list.  Zero opacity, zero blur in the whole file.

Portrait table (1.5): all three faces are narrower than a tenth of the
canvas width and features are not measurable in the crop, so none enters
the table; heads are headscarf masses with a shadowed face wedge showing
the downward direction, no symbol faces.  Body dynamics and joint points
are recorded in features.md.
"""
import math
import os

W, H = 380, 284
SEED = 18570101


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


def smooth(pts, closed=True):
    if len(pts) < 3:
        return "M" + " L".join("%.1f %.1f" % p for p in pts) + (" Z" if closed else "")
    ext = ([pts[-1]] + list(pts) + [pts[0], pts[1]]) if closed else \
        ([pts[0]] + list(pts) + [pts[-1]])
    d = ["M%.1f %.1f" % pts[0]]
    for i in (range(len(pts)) if closed else range(len(pts) - 1)):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append("C%.1f %.1f %.1f %.1f %.1f %.1f" % (c1 + c2 + p2))
    return " ".join(d) + (" Z" if closed else "")


def shape(pts, fill):
    return '<path d="%s" fill="%s"/>' % (smooth(pts), fill)


def poly(pts, fill):
    return '<path d="M%s Z" fill="%s"/>' % (
        " L".join("%.1f %.1f" % p for p in pts), fill)


def ellipse(cx, cy, rx, ry, fill, rot=0):
    t = ' transform="rotate(%.0f %.1f %.1f)"' % (rot, cx, cy) if rot else ""
    return ('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"%s/>'
            % (cx, cy, rx, ry, fill, t))


class Strokes:
    def __init__(self):
        self.buckets = {}

    def add(self, pts, col, width):
        self.buckets.setdefault((col, round(width, 2)), []).append(
            "M" + " L".join("%.1f %.1f" % p for p in pts))

    def seg(self, x, y, ang, ln, col, width):
        dx, dy = math.cos(ang) * ln / 2, math.sin(ang) * ln / 2
        self.add([(x - dx, y - dy), (x + dx, y + dy)], col, width)

    def flush(self):
        out = self.render()
        self.buckets = {}
        return out

    def render(self):
        return "".join(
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


def texture(st, rng, region, count, palette, ln=(6, 13), ang=0.0, spread=0.3,
            width=(1.0, 1.5), y_bias=False):
    xs = [p[0] for p in region]
    ys = [p[1] for p in region]
    placed = tries = 0
    while placed < count and tries < count * 30:
        tries += 1
        x = rng.between(min(xs), max(xs))
        y = rng.between(min(ys), max(ys))
        if not inside((x, y), region):
            continue
        if y_bias:
            t = (y - min(ys)) / max(1.0, max(ys) - min(ys))
            idx = int((t * 0.8 + rng() * 0.35) * len(palette))
            col = palette[max(0, min(len(palette) - 1, idx))]
        else:
            col = rng.pick(palette)
        col = _mix(col, _mean(palette), 0.92)
        st.seg(x, y, ang + rng.between(-spread, spread),
               rng.between(*ln) * 0.5, col, rng.between(*width) * 0.9)
        placed += 1


GRADIENTS = {
    "sky": (0, 0, 0, 88, [(0, "#d8c8b8"), (0.6, "#c9bba9"), (1, "#b3a48f")]),
    "field": (0, 84, 0, 284, [(0, "#a3906c"), (0.35, "#8a7a58"),
                               (0.7, "#63543c"), (1, "#3e3023")]),
    "stack": (50, 52, 130, 96, [(0, "#b3a075"), (1, "#7d6c4c")]),
    "skirt-l": (108, 112, 164, 204, [(0, "#4c4c42"), (1, "#26261f")]),
    "skirt-m": (154, 118, 236, 214, [(0, "#55504a"), (1, "#29241f")]),
    "skirt-r": (266, 140, 330, 248, [(0, "#55645f"), (1, "#2f3a3a")]),
    "top-l": (82, 112, 150, 160, [(0, "#8a7a5c"), (1, "#5c4f3a")]),
    "top-m": (150, 118, 214, 170, [(0, "#d2c6b4"), (1, "#9a8c76")]),
    "top-r": (246, 88, 316, 150, [(0, "#93a49c"), (0.6, "#72847c"),
                                  (1, "#5d6d68")]),
    "apron": (272, 120, 324, 182, [(0, "#c2b696"), (1, "#8f8464")]),
    "apron-m": (166, 150, 222, 196, [(0, "#7d7c66"), (1, "#4c4a3c")]),
}
HORIZON = 86


def defs():
    out = []
    for gid, (x1, y1, x2, y2, stops) in GRADIENTS.items():
        s = "".join('<stop offset="%.2f" stop-color="%s"/>' % st for st in stops)
        out.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" '
                   'x1="%d" y1="%d" x2="%d" y2="%d">%s</linearGradient>'
                   % (gid, x1, y1, x2, y2, s))
    return "<defs>%s</defs>" % "".join(out)


def wheat(st, rng, x, y, n, ln, spread_x=7, col="#b39a5e"):
    """Held sheaf: stems converge at the grip (x,y), ears fan below."""
    for _ in range(n):
        gx = x + rng.between(-2.5, 2.5)
        ex = x + rng.between(-spread_x, spread_x)
        ey = y + ln * rng.between(0.6, 1.15)
        mx = gx + (ex - gx) * 0.4 + rng.between(-3, 3)
        st.add([(gx, y + rng.between(-2, 2)), (mx, y + ln * 0.45), (ex, ey)],
               rng.pick([col, "#a8905c", "#bfa87a", "#8a744c"]),
               rng.between(0.7, 1.1))


def build(detail):
    rng = RNG(SEED + detail)
    k = {1: 0.0, 2: 0.07, 3: 0.62}[detail]
    st = Strokes()
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
         'width="%d" height="%d">' % (W, H, W, H), defs()]
    o.append('<rect x="0" y="0" width="%d" height="%d" fill="url(#sky)"/>'
             % (W, HORIZON + 2))
    if detail >= 2:
        texture(st, rng, [(0, 0), (380, 0), (380, 86), (0, 86)],
                int(1100 * k), ["#cfc0ae", "#c4b4a0", "#d8c8b6", "#baa996"],
                ln=(12, 24), spread=0.06, width=(1.0, 1.4), y_bias=True)
        o.append(st.flush())
    # distant tree line and village, right
    o.append(shape([(282, 84), (306, 76), (332, 76), (356, 80), (380, 82),
                    (380, 88), (282, 88)], "#7d7c62"))
    for x, y, w2, h2 in [(308, 82, 16, 7), (330, 80, 14, 8), (352, 82, 15, 6)]:
        o.append(poly([(x, y + h2), (x, y), (x + w2 / 2, y - 4),
                       (x + w2, y), (x + w2, y + h2)], "#9a8c74"))
    # haystacks left, smaller stacks centre
    for pts in [[(52, 94), (56, 66), (70, 52), (86, 56), (94, 76), (92, 94)],
                [(84, 94), (90, 68), (106, 58), (122, 66), (128, 94)],
                ]:
        o.append(shape(pts, "url(#stack)"))
    for pts in [[(196, 92), (202, 78), (214, 74), (224, 82), (226, 92)],
                [(150, 92), (156, 80), (168, 78), (176, 92)]]:
        o.append(shape(pts, "#a3906c"))
    if detail >= 2:
        for pts in [[(52, 94), (56, 66), (70, 52), (86, 56), (94, 76), (92, 94)],
                    [(84, 94), (90, 68), (106, 58), (122, 66), (128, 94)]]:
            texture(st, rng, pts, int(260 * k),
                    ["#a89268", "#97835c", "#b3a075"],
                    ln=(4, 8), ang=1.25, spread=0.4, width=(1.0, 1.3))
    o.append(st.flush())
    # field
    field = [(0, HORIZON), (380, HORIZON), (380, H), (0, H)]
    o.append('<rect x="0" y="%d" width="%d" height="%d" fill="url(#field)"/>'
             % (HORIZON, W, H - HORIZON))
    if detail >= 2:
        texture(st, rng, field, int(2400 * k),
                ["#94835e", "#847454", "#706248", "#5a4c38", "#463828"],
                ln=(7, 14), spread=0.18, width=(1.0, 1.4), y_bias=True)
        o.append(st.flush())
    # pale patches / sheaves lying in mid-field
    for cx, cy, rx in [(44, 104, 16), (96, 108, 13), (196, 112, 15)]:
        o.append(ellipse(cx, cy, rx, rx * 0.3, "#9a8a64"))
    o.append(poly([(332, 190), (342, 168), (358, 160), (374, 166),
                   (380, 178), (378, 196), (348, 198)], "#7d6844"))
    # cart with load and horses, harvest crowd band
    o.append(poly([(120, 94), (121, 80), (132, 74), (148, 74), (158, 82),
                   (156, 94)], "#97835c"))
    for cx in (130, 150):
        o.append(ellipse(cx, 95, 6, 6, "#6d5a40"))
        o.append(ellipse(cx, 95, 4.8, 4.8, "#9a8a64"))
        o.append(ellipse(cx, 95, 1.2, 1.2, "#5c4c36"))
    o.append(shape([(162, 96), (165, 82), (174, 80), (178, 96)], "#6d5a44"))
    o.append(shape([(176, 96), (179, 84), (188, 84), (190, 96)], "#7d684c"))
    if detail >= 2:
        for i in range(int(90 * k) + 14):       # crowd: pale clustered specks
            x = rng.between(184, 306)
            y = rng.between(88, 100) + (x - 184) * 0.012
            st.seg(x, y, 1.5, rng.between(2.5, 4.5),
                   rng.pick(["#c9bda6", "#b3a48c", "#d2c6b0", "#9a8a6e"]), 1.3)
        # overseer on horseback, far right
        o.append(ellipse(340, 93, 6.5, 3.2, "#4c3a2a"))
        st.add([(334, 94), (332, 100)], "#4c3a2a", 1.6)
        st.add([(346, 94), (348, 100)], "#4c3a2a", 1.6)
        o.append(ellipse(341, 87, 1.8, 3.0, "#8a7a64"))
    # ground shadows (opaque dark shapes, softened by broken rim strokes)
    for pts in [[(70, 202), (150, 196), (190, 204), (150, 212), (84, 210)],
                [(140, 212), (220, 206), (246, 214), (200, 220), (152, 218)],
                [(252, 246), (326, 240), (356, 248), (330, 256), (268, 254)]]:
        o.append(shape(pts, "#50402e"))
    o.append(st.flush())
    o.append(left_woman(detail, rng, k, st))
    o.append(st.flush())
    o.append(mid_woman(detail, rng, k, st))
    o.append(st.flush())
    o.append(right_woman(detail, rng, k, st))
    o.append(st.flush())
    # foreground stubble: picture content, clustered, upright short strokes
    if detail >= 2:
        for _ in range(int(950 * k)):
            x = rng() * W
            y = HORIZON + 60 + (rng() ** 0.6) * (H - HORIZON - 62)
            if 60 < x < 340 and 150 < y < 252 and rng() < 0.55:
                continue                      # keep figures readable
            ln = 2.5 + (y - 146) / 138 * 5
            st.seg(x, y, -1.35 + rng.between(-0.45, 0.45), ln,
                   rng.pick(["#b39a5e", "#9a814e", "#7d6844", "#c2a86e"]),
                   rng.between(0.7, 1.1))
    o.append(st.render())
    o.append("</svg>")
    svg = "".join(o)
    assert "opacity" not in svg and "<text" not in svg
    assert "<script" not in svg and "filter" not in svg
    return svg


def headscarf(o, st, detail, cap_pts, cap_col, face_pts, knot):
    """Scarf mass + shadowed face wedge (below 1.5 threshold: no features)."""
    o.append(shape(face_pts, "#7d5540"))
    o.append(shape(cap_pts, cap_col))
    o.append(ellipse(knot[0], knot[1], 6, 5, cap_col, rot=24))


def cloth_texture(o, st, rng, region, count, palette, ang):
    if count:
        texture(st, rng, region, count, palette, ln=(7, 14), ang=ang,
                spread=0.35, width=(1.0, 1.5))
        o.append(st.flush())


def left_woman(detail, rng, k, st):
    o = []
    skirt = [(118, 116), (150, 112), (162, 138), (164, 178), (160, 200),
             (136, 204), (116, 200), (110, 164), (110, 134)]
    o.append(shape(skirt, "url(#skirt-l)"))
    o.append(shape([(132, 120), (146, 118), (150, 200), (136, 202)], "#3a3a34"))
    cloth_texture(o, st, rng, skirt, int(650 * k),
                  ["#44443c", "#35352e", "#55554a"], 1.35)
    # back and reaching arm (brown top), shoulder (104,140) wrist (73,192)
    o.append(shape([(92, 128), (122, 110), (146, 112), (150, 132),
                    (126, 150), (100, 148), (88, 140)], "url(#top-l)"))
    o.append(shape([(100, 136), (112, 142), (94, 176), (82, 192),
                    (74, 186), (86, 160)], "#6d5c42"))
    o.append(ellipse(72, 194, 8, 5, "#9c6e50", rot=32))      # hand
    if detail >= 2:
        for i in range(3):
            st.add([(66 + i * 4, 196), (63 + i * 4, 201)], "#8a5c40", 1.1)
        cloth_texture(o, st, rng, [(92, 128), (122, 110), (148, 114), (148, 140),
                                (110, 150), (90, 142)],
                      int(420 * k), ["#7d6c50", "#6d5c42", "#8a7958"], 0.5)
    # arm bent behind back holding sheaf at (128,106)
    o.append(shape([(122, 118), (136, 104), (146, 108), (134, 126)],
                   "#7d6c50"))
    o.append(ellipse(140, 106, 7, 5, "#9c6e50", rot=-20))
    if detail >= 2:
        wheat(st, rng, 142, 108, int(36 * k) + 8, 34, spread_x=16)
    o.append(st.flush())
    # blue headscarf, face in shadow pointing down-left
    headscarf(o, st, detail,
              [(76, 128), (84, 116), (100, 114), (108, 126), (102, 142),
               (86, 146), (76, 140)], "#4f7699",
              [(88, 132), (102, 130), (106, 144), (96, 154), (86, 146)],
              (106, 124))
    if detail >= 2:
        cloth_texture(o, st, rng, [(76, 128), (84, 116), (100, 114), (108, 126),
                                (102, 142), (86, 146), (76, 140)],
                      int(90 * k), ["#4f7699", "#476e90", "#557a99"], 0.7)
        st.add([(84, 146), (92, 152)], "#5c3d2c", 1.4)       # jaw shadow
    o.append(ellipse(112, 202, 12, 5, "#4c3a2a"))             # shoe
    return "".join(o)


def mid_woman(detail, rng, k, st):
    o = []
    skirt = [(168, 124), (208, 118), (230, 146), (234, 184), (230, 208),
             (200, 214), (168, 210), (158, 170), (160, 140)]
    o.append(shape(skirt, "url(#skirt-m)"))
    o.append(shape([(196, 124), (214, 130), (218, 210), (200, 212)], "#3d3833"))
    cloth_texture(o, st, rng, skirt, int(700 * k),
                  ["#4a443e", "#38322c", "#5a544c"], 1.35)
    apron = [(176, 150), (214, 148), (222, 182), (200, 196), (178, 186)]
    o.append(shape(apron, "url(#apron-m)"))
    # bent back, pale top; shoulder (168,138)
    o.append(shape([(152, 132), (182, 116), (210, 122), (216, 144),
                    (192, 160), (162, 154), (150, 144)], "url(#top-m)"))
    if detail >= 2:
        cloth_texture(o, st, rng, [(152, 132), (184, 116), (212, 124), (214, 148),
                                (180, 160), (154, 148)],
                      int(500 * k), ["#d2c6b2", "#bfb098", "#ded2be"], 0.45)
        cloth_texture(o, st, rng, apron, int(260 * k),
                      ["#6d6c58", "#5c5a4a", "#7d7c66"], 1.2)
    # straight arm down: pale upper sleeve, pink forearm, hand at (147,212)
    o.append(shape([(158, 140), (172, 144), (168, 172), (154, 174),
                    (150, 156)], "#ddd2c2"))
    o.append(shape([(154, 170), (168, 172), (164, 204), (150, 206),
                    (148, 186)], "#c49a8a"))
    o.append(ellipse(148, 211, 7, 6, "#9c6e50", rot=18))
    if detail >= 2:
        for i in range(3):
            st.add([(143 + i * 4, 214), (141 + i * 4, 219)], "#8a5c40", 1.1)
    # bent arm behind back holding sheaf (212,160)
    o.append(shape([(198, 130), (212, 128), (218, 154), (206, 164),
                    (196, 148)], "#b08a7a"))
    o.append(ellipse(210, 162, 7, 6, "#9c6e50"))
    if detail >= 2:
        wheat(st, rng, 214, 164, int(40 * k) + 9, 40, spread_x=13)
    o.append(st.flush())
    # red headscarf, face down in shadow
    headscarf(o, st, detail,
              [(136, 140), (142, 128), (158, 126), (166, 138), (160, 156),
               (144, 158), (136, 150)], "#9c584a",
              [(146, 142), (160, 140), (164, 154), (154, 164), (144, 156)],
              (164, 134))
    if detail >= 2:
        cloth_texture(o, st, rng, [(136, 140), (142, 128), (158, 126), (166, 138),
                                (160, 156), (144, 158), (136, 150)],
                      int(90 * k), ["#9c584a", "#8f5042", "#a26052"], 0.7)
    o.append(ellipse(172, 210, 11, 5, "#4c3a2a"))
    return "".join(o)


def right_woman(detail, rng, k, st):
    o = []
    skirt = [(282, 138), (314, 140), (326, 178), (328, 220), (324, 244),
             (296, 248), (272, 244), (267, 196), (270, 158)]
    o.append(shape(skirt, "url(#skirt-r)"))
    o.append(shape([(300, 146), (316, 150), (320, 244), (304, 246)], "#3d4a4a"))
    o.append(shape([(274, 160), (284, 158), (284, 242), (274, 240)], "#5d6d68"))
    cloth_texture(o, st, rng, skirt, int(800 * k),
                  ["#4c5a58", "#3d4a4a", "#64726e"], 1.4)
    # back / top, shoulder (262,104), hip (306,128)
    o.append(shape([(250, 102), (282, 88), (308, 98), (318, 126),
                    (296, 142), (264, 136), (250, 120)], "url(#top-r)"))
    # long sleeve arm down to hands at (256,170)
    o.append(shape([(256, 104), (272, 108), (268, 152), (258, 172),
                    (248, 166), (248, 128)], "#93a49c"))
    o.append(ellipse(254, 172, 7, 8, "#8a5c40", rot=16))
    o.append(ellipse(264, 168, 6, 7, "#9c6e50", rot=-12))
    if detail >= 2:
        cloth_texture(o, st, rng, [(250, 102), (284, 88), (310, 100), (316, 128),
                                (286, 142), (256, 128)],
                      int(420 * k), ["#93a49c", "#7d8d86", "#9cabA2".lower()], 0.9)
        wheat(st, rng, 258, 176, int(64 * k) + 10, 52, spread_x=8)
    # cream apron tied at back, knot at (318,128)
    apron = [(282, 122), (310, 124), (318, 142), (314, 168), (302, 180),
             (282, 178), (274, 156), (274, 136)]
    o.append(shape(apron, "url(#apron)"))
    o.append(ellipse(320, 128, 7, 6, "#b3a582", rot=30))
    if detail >= 2:
        cloth_texture(o, st, rng, apron, int(200 * k),
                      ["#b3a582", "#a39672", "#bcae8e"], 1.15)
        st.add([(286, 130), (282, 172)], "#8f8464", 1.3)
        st.add([(304, 130), (302, 174)], "#9a8e6c", 1.3)
    o.append(st.flush())
    # olive headscarf, small shadowed profile facing down-left
    headscarf(o, st, detail,
              [(234, 96), (242, 80), (260, 78), (268, 92), (262, 110),
               (246, 114), (236, 106)], "#8a7c4e",
              [(240, 98), (254, 96), (258, 110), (248, 120), (239, 110)],
              (266, 90))
    if detail >= 2:
        cloth_texture(o, st, rng, [(234, 96), (242, 80), (260, 78), (268, 92),
                                (262, 110), (246, 114), (236, 106)],
                      int(130 * k), ["#8a7c4e", "#7d6e44", "#94865a"], 0.8)
        st.add([(242, 112), (238, 118)], "#5c3d2c", 1.5)     # nose/jaw shadow
    o.append(ellipse(272, 248, 12, 5, "#5c4632"))             # shoe
    return "".join(o)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for tier in (1, 2, 3):
        svg = build(tier)
        with open(os.path.join(here, "tier%d.svg" % tier), "w") as f:
            f.write(svg)
        print("tier%d subpaths=%d bytes=%d" % (tier, svg.count("M"), len(svg)))
