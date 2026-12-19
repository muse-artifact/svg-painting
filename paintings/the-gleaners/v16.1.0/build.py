#!/usr/bin/env python3
"""The Gleaners (Millet, 1857) redrawn as static SVG, tiers 1-3.
Canvas 380x284. No gradient/opacity/text/script: soft edges and continuous
tone are carried by many thin solid bands plus low-contrast stroke fields
whose colour stays close to the local tone (invisible granularity).
Fixed seed -> byte-identical output.
"""
import math, os, random

W, H = 380, 284
OUT = os.path.dirname(os.path.abspath(__file__))

def hx(c): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mix(a, b, t): return hx(tuple(x + (y - x) * t for x, y in zip(rgb(a), rgb(b))))
def shade(h, f):  # f>0 lighten toward warm white, f<0 darken toward warm black
    tgt = (238, 228, 208) if f > 0 else (26, 20, 14)
    return hx(tuple(x + (y - x) * abs(f) for x, y in zip(rgb(h), tgt)))
def ramp(stops, t):
    # stops: [(pos, hex), ...]
    if t <= stops[0][0]: return stops[0][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1: return mix(c0, c1, (t - p0) / (p1 - p0))
    return stops[-1][1]

SKY = [(0, '#a79b94'), (0.45, '#b7a79c'), (0.8, '#c9b6a2'), (1, '#d6c2a4')]
FIELD = [(0, '#a3986e'), (0.18, '#8f7f57'), (0.42, '#756343'),
         (0.68, '#5a4a30'), (0.88, '#46351f'), (1, '#332716')]
def sky_c(y): return ramp(SKY, y / 88)
def field_c(y): return ramp(FIELD, max(0, (y - 86) / (H - 86)))

# ---------- shape helpers ----------
def rpoly(pts, fill, r=2.0):
    """Polygon with small rounded corners (cloth, not eggs)."""
    n = len(pts); d = []
    for i in range(n):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        v1 = (x1 - x0, y1 - y0); v2 = (x2 - x1, y2 - y1)
        l1 = math.hypot(*v1) or 1; l2 = math.hypot(*v2) or 1
        rr = min(r, l1 / 2, l2 / 2)
        a = (x1 - v1[0] / l1 * rr, y1 - v1[1] / l1 * rr)
        b = (x1 + v2[0] / l2 * rr, y1 + v2[1] / l2 * rr)
        d.append(('M' if i == 0 else 'L') + f'{a[0]:.1f} {a[1]:.1f}')
        d.append(f'Q{x1:.1f} {y1:.1f} {b[0]:.1f} {b[1]:.1f}')
    return f'<path d="{" ".join(d)} Z" fill="{fill}"/>'

def path(d, fill): return f'<path d="{d}" fill="{fill}"/>'
def line(pts, col, w, cap='round'):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round"/>')
def curve(p0, p1, p2, col, w):
    return (f'<path d="M{p0[0]:.1f} {p0[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} '
            f'{p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round"/>')
def ell(cx, cy, rx, ry, fill, rot=0):
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ''
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{t}/>'
def circ(cx, cy, r, fill): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'

def in_poly(x, y, pts):
    inside = False; n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside

# ---------- stroke fields (tier 3; sparse subset tier 2) ----------
class Strokes:
    def __init__(self): self.by = {}
    def add(self, pts, col, w):
        key = (col, round(w, 2))
        seg = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        self.by.setdefault(key, []).append(seg)
    def render(self):
        out = []
        for (col, w), segs in sorted(self.by.items()):
            out.append(f'<path d="{" ".join(segs)}" fill="none" stroke="{col}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>')
        return out

def field_strokes(rng, n, y0, y1, color_fn, len_rng, ang_fn, w=1.05, dlt=0.035):
    st = Strokes()
    for _ in range(n):
        # bias toward lower part for field, uniform handled by caller ranges
        x = rng.uniform(-6, W + 6); y = rng.uniform(y0, y1)
        ang = ang_fn(x, y); ln = rng.uniform(*len_rng)
        mx = x + math.cos(ang) * ln / 2; my = y + math.sin(ang) * ln / 2 + rng.uniform(-0.7, 0.7)
        ex = x + math.cos(ang) * ln; ey = y + math.sin(ang) * ln
        col = shade(color_fn(y), rng.uniform(-dlt, dlt))
        # quantise colour so strokes merge into few paths
        col = shade(color_fn(round(y / 4) * 4), round(rng.uniform(-dlt, dlt) / 0.0175) * 0.0175)
        st.add([(x, y), (mx, my), (ex, ey)], col, w)
    return st.render()

def cloth_strokes(rng, pts, base, n, ang0, spread=0.30, dlt=0.012, len_rng=(8, 14)):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    st = Strokes(); placed = 0; tries = 0
    cx = sum(xs) / len(xs)
    while placed < n and tries < n * 30:
        tries += 1
        x = rng.uniform(min(xs), max(xs)); y = rng.uniform(min(ys), max(ys))
        if not in_poly(x, y, pts): continue
        # fold direction fans slightly from the waist centre; broken, varied
        ang = ang0 + (x - cx) * 0.006 + rng.uniform(-spread, spread)
        ln = rng.uniform(*len_rng)
        ex = x + math.cos(ang) * ln; ey = y + math.sin(ang) * ln
        if not in_poly(ex, ey, pts): continue
        col = shade(base, round(rng.uniform(-dlt, dlt) / 0.01) * 0.01)
        st.add([(x, y), ((x + ex) / 2 + rng.uniform(-0.5, 0.5), (y + ey) / 2), (ex, ey)], col, 1.5)
        placed += 1
    return st.render()

def wheat(rng, grip, direction, len_rng, n, grains=True, cols=('#8f7a4e', '#7d653f', '#9c8558', '#6e5836')):
    """Sheaf of roughly parallel drooping stems: starts spread across the
    bundle at the grip, lengths/angles/bends varied, grain heads offset
    along stems -- deliberately not a uniform fan/broom."""
    out = []; gx, gy = grip
    dx, dy = direction; dl = math.hypot(dx, dy); dx, dy = dx / dl, dy / dl
    px, py = -dy, dx  # perpendicular: bundle width direction
    for i in range(n):
        off = rng.uniform(-3.2, 3.2)
        sx, sy = gx + px * off, gy + py * off
        ln = rng.uniform(*len_rng) * rng.choice([0.42, 0.6, 0.78, 0.92, 1.0, 1.12])
        a = rng.uniform(-0.22, 0.22)
        ca, sa = math.cos(a), math.sin(a)
        vx, vy = dx * ca - dy * sa, dx * sa + dy * ca
        ex, ey = sx + vx * ln, sy + vy * ln + ln * 0.14  # droop
        mx = sx + vx * ln * 0.5 + px * rng.uniform(-2.5, 2.5)
        my = sy + vy * ln * 0.5 + py * rng.uniform(-2.5, 2.5)
        col = rng.choice(cols)
        out.append(curve((sx, sy), (mx, my), (ex, ey), col, rng.choice([0.9, 1.0, 1.1])))
        if grains and rng.random() < 0.6:
            for j in range(rng.randint(2, 4)):
                t = rng.uniform(0.5, 0.95)
                hx_ = sx + (ex - sx) * t + rng.uniform(-1.8, 1.8)
                hy_ = sy + (ey - sy) * t + rng.uniform(-1.8, 1.8)
                aa = math.atan2(ey - sy, ex - sx) + rng.uniform(-0.55, 0.55)
                out.append(line([(hx_, hy_), (hx_ + math.cos(aa) * 3.4, hy_ + math.sin(aa) * 3.4)],
                                rng.choice(cols), 1.35))
    return out

def hand(cx, cy, ang, skin, dark, scale=1.0, curl=0.5, simple=False):
    """Palm + attached tapered fingers; caller overlaps palm onto the wrist."""
    out = []
    # palm: elongated rounded polygon along ang
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(u, v): return (cx + (u * ca - v * sa) * scale, cy + (u * sa + v * ca) * scale)
    out.append(rpoly([pt(-4, -3.2), pt(2.5, -3.6), pt(5, -1), pt(5, 2.2),
                      pt(1, 3.8), pt(-4, 3.0)], skin, 1.6))
    # four fingers from the far edge, varied length, curling sideways/down
    fingers = [(-1.8, 7.0), (0.6, 7.4), (2.6, 5.4)] if simple else \
        [(-2.6, 6.5), (-0.9, 7.5), (0.9, 7.0), (2.6, 5.2)]
    for i, (v, ln) in enumerate(fingers):
        bx, by = pt(4.2, v)
        mx, my = pt(4.2 + ln * 0.55, v + curl * 1.6)
        ex, ey = pt(4.2 + ln, v + curl * 3.4)
        out.append(curve((bx, by), (mx, my), (ex, ey), skin if i % 2 else dark, 2.0 * scale))
    # thumb
    bx, by = pt(0.5, 3.4); ex, ey = pt(5.5, 5.6)
    out.append(curve((bx, by), pt(3.5, 5.2), (ex, ey), dark, 1.9 * scale))
    return out

# ---------- figure part polygons (shared by fill + cloth strokes) ----------
L_SKIRT = [(132, 112), (158, 116), (168, 140), (166, 178), (158, 202),
           (128, 205), (114, 196), (112, 162), (118, 130)]
L_TORSO = [(104, 132), (128, 114), (146, 112), (152, 128), (138, 152),
           (116, 160), (102, 150)]
M_SKIRT = [(178, 126), (214, 130), (232, 156), (236, 196), (224, 214),
           (176, 216), (160, 204), (158, 164), (164, 140)]
M_APRON = [(168, 158), (204, 152), (220, 166), (218, 188), (196, 196),
           (172, 190), (164, 174)]
M_BLOUSE = [(158, 146), (176, 124), (202, 118), (216, 130), (210, 152),
            (186, 162), (164, 160)]
R_SKIRT = [(288, 138), (318, 142), (330, 176), (328, 226), (318, 248),
           (276, 248), (268, 220), (270, 172), (276, 148)]
R_APRON = [(284, 127), (311, 129), (322, 148), (317, 176), (294, 183),
           (273, 172), (275, 144)]
R_BLOUSE = [(256, 104), (284, 98), (308, 112), (318, 132), (300, 146),
            (272, 142), (258, 124)]

def shadow_patch(cx, cy, rx, ry, base_y, rng, strength=1.0):
    """Grounded cast shadow: 3 stepped irregular layers blending to field."""
    out = []
    for i, (k, d) in enumerate([(1.0, 0.08), (0.78, 0.18), (0.55, 0.34)]):
        pts = []
        for j in range(14):
            a = j / 14 * 2 * math.pi
            rr = 1 + 0.22 * math.sin(a * 3 + cx) + 0.10 * math.sin(a * 7 + cy) + rng.uniform(-0.06, 0.06)
            pts.append((cx + math.cos(a) * rx * k * rr,
                        cy + math.sin(a) * ry * k * rr + (1 - k) * 2))
        out.append(rpoly(pts, shade(field_c(base_y), -d * strength), 3))
    return out

def distant(rng, tier):
    o = []
    # left haystacks: tall tapered haycocks, atmospheric muted olive
    for (x0, x1, top, base, col) in [(46, 98, 56, 97, '#968a64'),
                                     (82, 134, 62, 97, '#8d7f5c')]:
        cx = (x0 + x1) / 2
        o.append(path(f'M{x0} {base} C{x0+2} {top+26} {x0+10} {top+8} {cx-6} {top+2} '
                      f'C{cx+2} {top-2} {cx+12} {top+3} {x1-12} {top+12} '
                      f'C{x1-4} {top+20} {x1-1} {top+28} {x1} {base} Z', col))
        if tier >= 2:
            for i in range(9):
                x = x0 + 7 + i * (x1 - x0 - 14) / 8
                o.append(curve((x, top + 10 + abs(i - 4) * 2.6), (x + 2, (top + base) / 2),
                               (x + rng.uniform(-2, 3), base - 2),
                               shade(col, rng.uniform(-0.09, 0.07)), 1.0))
    o.append(rpoly([(42, 95), (138, 95), (144, 101), (38, 101)], shade(field_c(98), -0.14), 2))
    if tier >= 2:  # small figure by stacks
        o.append(rpoly([(92, 88), (95, 88), (96, 98), (91, 98)], '#bfb294', 1))
        o.append(circ(93.5, 86.5, 1.8, '#7d5f47'))
    # --- hay cart: boxy hay load, bed, two spoked wheels, shafts, horses ---
    o.append(path('M112 90 L114 76 C122 70 142 69 151 74 L154 90 Z', '#93835c'))
    if tier >= 2:
        o.append(path('M118 78 C128 72 144 72 150 77 L120 82 Z', shade('#93835c', 0.07)))
        for i in range(6):
            x = 118 + i * 6
            o.append(curve((x, 76), (x + 2, 83), (x + 1, 89), shade('#93835c', rng.uniform(-0.1, 0.06)), 1.0))
    o.append(rpoly([(111, 89), (156, 89), (152, 96), (115, 96)], '#66502f', 1))
    for (wx, wy, wr) in [(122, 101, 8.5), (146, 100, 7.5)]:
        o.append(f'<circle cx="{wx}" cy="{wy}" r="{wr}" fill="none" stroke="#5c4630" stroke-width="1.5"/>')
        o.append(circ(wx, wy, 1.7, '#4c3a26'))
        for a in ((0.3, 1.85, 3.4, 4.95) if tier > 1 else (0.8, 3.9)):
            o.append(line([(wx, wy), (wx + math.cos(a) * wr, wy + math.sin(a) * wr)], '#54402a', 1.0))
    o.append(line([(122, 101), (146, 100)], '#4c3a26', 1.4))
    o.append(line([(154, 92), (167, 94)], '#5c4630', 1.3))
    # two horses, larger readable silhouettes
    for (hx0, hy0, col) in [(157, 82, '#5a4632'), (166, 83, '#463626')]:
        o.append(rpoly([(hx0, hy0 + 5), (hx0 + 10, hy0 + 4), (hx0 + 14, hy0 - 2),
                        (hx0 + 17.5, hy0 - 1), (hx0 + 14.5, hy0 + 4), (hx0 + 12, hy0 + 10),
                        (hx0 + 2, hy0 + 11), (hx0 - 1, hy0 + 8)], col, 1.2))
        for lx in ((hx0 + 1.5, hx0 + 4.5, hx0 + 9.5, hx0 + 12) if tier > 1 else (hx0 + 2.5, hx0 + 11)):
            o.append(line([(lx, hy0 + 10), (lx + rng.uniform(-1, 1), hy0 + 18)], col, 1.7))
        o.append(curve((hx0, hy0 + 5), (hx0 - 3.5, hy0 + 11), (hx0 - 2.5, hy0 + 17), col, 1.5))
    if tier >= 2:
        for (px, col) in [(149, '#c9bb9c'), (154.5, '#77644a')]:
            o.append(rpoly([(px, 90), (px + 3.2, 90), (px + 3.8, 101), (px - 0.6, 101)], col, 1))
            o.append(circ(px + 1.6, 88.4, 1.6, '#7d5f47'))
    # centre haystack + sheaf pile
    o.append(path('M201 100 C203 87 211 78 219 77 C227 77 233 87 234 100 Z', '#96865e'))
    if tier >= 2:
        for i in range(5):
            x = 207 + i * 5
            o.append(curve((x, 84 + abs(i - 2) * 2), (x + 1, 92), (x, 99),
                           shade('#96865e', rng.uniform(-0.09, 0.06)), 1.0))
    o.append(path('M194 109 C200 99 213 97 221 103 C227 107 224 111 216 112 L198 112 Z', '#8f7c54'))
    # crowd: clustered tiny workers, muted sunlit shirts, gaps between groups
    if tier == 1:
        crowd = [(188, '#b8a888'), (197, '#77644a'), (242, '#b8a888'), (254, '#66543c'),
                 (266, '#ab9c7c'), (280, '#77644a'), (292, '#b8a888')]
    else:
        crowd = []; x = 184
        while x < 300:
            if rng.random() < 0.15: x += rng.uniform(5, 10); continue
            crowd.append((x, rng.choice(['#b8a888', '#ab9c7c', '#77644a', '#66543c', '#a08e6a'])))
            x += rng.uniform(2.4, 4.0)
    for (px, col) in crowd:
        bend = rng.random() < 0.3
        top = 92 + rng.uniform(-1.2, 1.2)
        if bend:
            o.append(rpoly([(px, top + 2.2), (px + 3.8, top + 0.7), (px + 4.5, top + 3),
                            (px + 2.2, top + 8.2), (px, top + 8.2)], col, 0.8))
            if tier > 1: o.append(circ(px + 4.9, top + 2, 1.25, '#7d5f47'))
        else:
            o.append(rpoly([(px, top), (px + 2.4, top), (px + 2.9, top + 8.2),
                            (px - 0.5, top + 8.2)], col, 0.8))
            if tier > 1: o.append(circ(px + 1.2, top - 1.3, 1.3, '#7d5f47'))
    # village: low tree mounds + houses
    for (tx, tw) in [(298, 30), (324, 24), (350, 28)]:
        o.append(path(f'M{tx} 95 C{tx+3} 87 {tx+tw*0.35} 84 {tx+tw/2} 84 '
                      f'C{tx+tw-4} 84 {tx+tw} 88 {tx+tw} 95 Z', '#6a6c52'))
    for (hx0, hw) in [(305, 17), (326, 14)]:
        o.append(rpoly([(hx0, 90), (hx0 + hw, 90), (hx0 + hw, 97), (hx0, 97)], '#b3a284', 0.8))
        o.append(rpoly([(hx0 - 2, 90), (hx0 + hw / 2, 84.5), (hx0 + hw + 2, 90)], '#6e5c42', 0.8))
    # rider on horseback (overseer)
    rx, ry = 340, 89
    o.append(rpoly([(rx, ry + 3.5), (rx + 11, ry + 2.5), (rx + 15, ry - 2), (rx + 18, ry - 1),
                    (rx + 15, ry + 3.5), (rx + 13, ry + 8), (rx + 2, ry + 9), (rx - 1, ry + 6.5)],
                   '#55432e', 1.2))
    for lx, dx in ([(rx + 2, -1), (rx + 5, 1), (rx + 11, -1), (rx + 13.5, 1.5)] if tier > 1 else [(rx + 3, -1), (rx + 12, 1)]):
        o.append(line([(lx, ry + 8), (lx + dx, ry + 14)], '#55432e', 1.6))
    o.append(curve((rx, ry + 3.5), (rx - 3.5, ry + 8), (rx - 3, ry + 13), '#55432e', 1.4))
    o.append(rpoly([(rx + 5.5, ry + 2.5), (rx + 6.5, ry - 5.5), (rx + 9.5, ry - 5.5), (rx + 10, ry + 2.5)], '#454033', 1))
    o.append(circ(rx + 8, ry - 7.2, 2.0, '#6e4e38'))
    if tier > 1:
        o.append(line([(rx + 8.5, ry - 3), (rx + 14, ry + 0.5)], '#454033', 1.4))
    return o

def figures(rng, tier):
    o = []
    detail = tier >= 2
    def cloth(pts, base, n, ang):
        if tier < 2: return []
        k = 1.0 if tier == 3 else 0.08
        return cloth_strokes(rng, pts, base, int(n * k), ang,
                             dlt=0.012 if tier == 3 else 0.010)
    # ================= LEFT WOMAN =================
    # far arm behind back holding wheat (drawn first, torso overlaps shoulder)
    o += wheat(rng, (128, 108), (1, 0.28), (34, 58), 16 if tier > 1 else 6, grains=tier > 1)
    o.append(rpoly([(128, 118), (140, 108), (148, 112), (138, 126), (128, 126)], '#5d4c36', 2))
    # skirt (earthy dark olive) + tonal fold patches
    o.append(rpoly(L_SKIRT, '#373524', 3))
    o.append(rpoly([(132, 116), (150, 118), (156, 150), (148, 196), (134, 200),
                    (126, 160), (126, 130)], shade('#373524', 0.06), 3))
    o.append(rpoly([(150, 122), (164, 142), (163, 190), (154, 202), (148, 160)],
                   shade('#373524', -0.16), 3))
    if detail:
        for fx in (124, 136, 148, 158):
            o.append(curve((fx, 128), (fx - 3, 164), (fx - 5, 198), shade('#373524', -0.20), 1.6))
            o.append(curve((fx + 4, 130), (fx + 1, 164), (fx - 1, 196), shade('#373524', 0.13), 1.3))
    o += cloth(L_SKIRT, '#373524', 420, 1.45)
    # torso / back arch
    o.append(rpoly(L_TORSO, '#5d4c36', 3))
    o.append(path('M108 134 C120 120 136 112 148 114 C140 124 126 134 114 142 Z',
                  shade('#5d4c36', 0.09)))  # lit back ridge
    o.append(rpoly([(116, 146), (138, 140), (146, 152), (128, 162), (112, 156)],
                   shade('#5d4c36', -0.14), 3))
    o += cloth(L_TORSO, '#5d4c36', 180, 0.7)
    # reaching arm: sleeve continuous shoulder->elbow->wrist, then hand on wrist
    o.append(rpoly([(108, 140), (96, 146), (86, 168), (80, 188), (72, 190),
                    (76, 170), (84, 148), (96, 136)], '#57462f', 2.5))
    o.append(rpoly([(82, 172), (76, 190), (70, 192), (74, 174)], '#57462f', 2))  # cuff/forearm shade
    o.append(rpoly([(76, 186), (70, 196), (64, 194), (68, 184)], '#7a4e36', 1.8))  # wrist skin bridge
    o += hand(66, 196, 2.25, '#7f543a', '#68422c', 0.95, curl=0.35, simple=tier == 1)
    # neck + face in shadow (bowed: face wedge points down-left under cap)
    o.append(rpoly([(100, 142), (114, 136), (118, 148), (106, 156), (98, 152)], '#6e4630', 2))
    o.append(path('M92 140 L108 138 L114 148 L106 160 L94 162 L86 154 L84 148 Z', '#65402c'))
    o.append(path('M86 148 L92 156 L88 160 L82 154 Z', '#68402a'))      # nose/brow shadow point
    o.append(path('M96 146 L108 144 L110 152 L100 158 L94 154 Z', shade('#65402c', 0.10)))  # cheek plane
    # blue bonnet: flattened crown, hanging brim flap, back knot -- not a ball
    o.append(path('M76 146 C72 134 80 125 92 124 C102 123 108 129 109 137 '
                  'L104 146 C96 141 86 141 80 148 C77 151 74 150 76 146 Z', '#40606f'))
    o.append(path('M76 144 C73 152 74 160 79 163 C83 158 84 150 82 144 Z', '#3c5768'))  # brim flap
    o.append(path('M82 128 C90 125 100 127 105 133 C97 131 88 131 82 134 Z', shade('#40606f', 0.18)))
    o.append(rpoly([(106, 132), (114, 130), (116, 138), (108, 142)], '#3c5768', 1.5))  # knot
    o.append(path('M112 140 L118 148 L112 150 L108 143 Z', '#3c5464'))  # tie tail
    if detail:
        o.append(curve((80, 140), (90, 134), (103, 136), shade('#40606f', -0.22), 1.2))
        o.append(curve((84, 130), (92, 127), (101, 130), shade('#40606f', 0.22), 1.1))
    # grip hand over wheat behind back
    o += hand(127, 109, 0.5, '#7f543a', '#68422c', 0.8, curl=0.8, simple=tier == 1)
    # shoe
    o.append(rpoly([(104, 200), (122, 198), (126, 205), (106, 207)], '#4a3826', 2))

    # ================= MIDDLE WOMAN =================
    # skirt + apron pouch
    o.append(rpoly(M_SKIRT, '#302818', 3))
    o.append(rpoly([(196, 134), (222, 146), (232, 186), (222, 212), (204, 210),
                    (198, 168)], shade('#302818', -0.18), 3))
    if detail:
        for fx in (172, 186, 200, 214, 226):
            o.append(curve((fx, 150), (fx - 2, 180), (fx - 4, 208), shade('#302818', -0.22), 1.6))
    o += cloth(M_SKIRT, '#302818', 460, 1.5)
    o.append(rpoly(M_APRON, '#56543e', 3))
    o.append(rpoly([(176, 160), (202, 156), (212, 168), (204, 188), (182, 188),
                    (172, 176)], shade('#56543e', 0.06), 3))
    if detail:
        o.append(curve((176, 186), (194, 194), (214, 186), shade('#56543e', -0.20), 1.5))
    o += cloth(M_APRON, '#56543e', 200, 1.35)
    # blouse: pale hunched back
    o.append(rpoly(M_BLOUSE, '#97876c', 3))
    o.append(path('M164 144 C176 128 194 120 208 124 C196 134 180 144 168 150 Z',
                  shade('#97876c', 0.08)))
    o.append(rpoly([(182, 146), (204, 140), (210, 152), (192, 162), (178, 156)],
                   shade('#97876c', -0.16), 3))
    o += cloth(M_BLOUSE, '#97876c', 200, 0.6)
    # bent far arm (pink sleeve) in front of back, holding wheat
    o += wheat(rng, (211, 161), (1, 0.38), (20, 38), 16 if tier > 1 else 6, grains=tier > 1)
    o.append(rpoly([(196, 128), (210, 126), (216, 146), (212, 164), (202, 162),
                    (196, 146)], '#8f6a58', 2.5))
    o.append(rpoly([(204, 150), (213, 152), (212, 164), (203, 163)], '#8a6052', 2))
    # straight-down arm: pale upper sleeve -> pink forearm -> wrist -> hand
    o.append(rpoly([(156, 150), (168, 152), (166, 176), (154, 178), (150, 162)], '#a99a80', 2.5))
    o.append(rpoly([(152, 174), (164, 174), (162, 206), (150, 208), (148, 188)], '#96755f', 2.5))
    o.append(rpoly([(158, 178), (164, 180), (162, 204), (156, 205)], shade('#96755f', -0.15), 2))
    o.append(rpoly([(150, 202), (160, 202), (158, 214), (148, 214)], '#7a4e36', 1.8))  # wrist bridge
    o += hand(150, 216, 1.75, '#7f543a', '#68422c', 0.95, curl=0.7, simple=tier == 1)
    # face shadow wedge under cap, pointing down
    o.append(rpoly([(152, 152), (166, 148), (170, 158), (160, 166), (150, 162)], '#6e4630', 2))
    o.append(path('M142 154 L160 152 L164 162 L154 172 L144 168 L139 160 Z', '#65402c'))
    o.append(path('M140 160 L147 168 L143 172 L137 165 Z', '#68402a'))  # nose shadow
    o.append(path('M148 156 L160 155 L161 163 L151 167 L146 162 Z', shade('#65402c', 0.10)))
    # rust cap: flattened dome, straight slanted lower edge, front flap, seam
    o.append(path('M138 150 C136 138 144 130 154 130 C163 130 168 137 167 146 '
                  'L164 156 C156 151 146 151 141 156 C138 158 137 155 138 150 Z', '#8c5138'))
    o.append(path('M139 148 C137 156 139 162 144 164 C147 158 147 152 145 147 Z', '#7a4430'))
    o.append(path('M144 134 C152 131 161 133 165 139 C157 136 149 136 144 139 Z', shade('#8c5138', 0.16)))
    o.append(rpoly([(164, 140), (171, 142), (169, 149), (163, 148)], '#7a4430', 1.5))
    if detail:
        o.append(curve((142, 146), (151, 141), (162, 143), shade('#8c5138', -0.22), 1.2))
        o.append(curve((147, 133), (154, 131), (161, 135), shade('#8c5138', 0.20), 1.1))
    # grip hand over wheat stems
    o += hand(210, 161, 0.9, '#7f543a', '#68422c', 0.82, curl=0.9, simple=tier == 1)
    o.append(rpoly([(158, 210), (176, 208), (180, 216), (160, 218)], '#453322', 2))  # shoe

    # ================= RIGHT WOMAN =================
    # wheat sheaf hanging from grip (stems first, hands over grip)
    o += wheat(rng, (261, 173), (-0.38, 1), (42, 72), 19 if tier > 1 else 7, grains=tier > 1)
    # skirt (desaturated blue-grey, converged to earth palette)
    o.append(rpoly(R_SKIRT, '#3f4a44', 3))
    o.append(rpoly([(292, 146), (316, 152), (326, 196), (318, 244), (300, 246),
                    (296, 190)], shade('#3f4a44', -0.17), 3))
    o.append(rpoly([(276, 160), (290, 156), (292, 210), (284, 244), (274, 240),
                    (272, 190)], shade('#3f4a44', 0.05), 3))
    if detail:
        for fx in (282, 294, 306, 318):
            o.append(curve((fx, 168), (fx - 2, 204), (fx - 3, 240), shade('#3f4a44', -0.20), 1.6))
            o.append(curve((fx + 4, 170), (fx + 2, 206), (fx + 1, 238), shade('#3f4a44', 0.11), 1.2))
    o += cloth(R_SKIRT, '#3f4a44', 520, 1.52)
    # blouse back + long sleeve down to cuff
    o.append(rpoly(R_BLOUSE, '#5f7168', 3))
    o.append(path('M262 108 C278 100 298 104 310 116 C294 112 276 112 264 118 Z',
                  shade('#5f7168', 0.08)))
    o += cloth(R_BLOUSE, '#5f7168', 200, 0.5)
    o.append(rpoly([(256, 108), (272, 106), (278, 140), (274, 170), (262, 172),
                    (254, 142), (252, 120)], '#687a70', 2.5))
    o.append(rpoly([(266, 112), (276, 130), (274, 168), (266, 169), (264, 136)],
                   shade('#687a70', -0.15), 2))
    if detail:
        o.append(curve((260, 116), (264, 140), (263, 164), shade('#687a70', -0.18), 1.3))
    # apron: diagonal cream-olive panel + waist knot with tails at back
    o.append(rpoly(R_APRON, '#877d5e', 3))
    o.append(rpoly([(286, 136), (308, 138), (316, 158), (306, 176), (288, 174),
                    (280, 154)], shade('#877d5e', 0.05), 3))
    o.append(rpoly([(300, 150), (318, 154), (316, 178), (300, 180)], shade('#877d5e', -0.14), 3))
    if detail:
        o.append(curve((284, 146), (296, 160), (296, 178), shade('#877d5e', -0.18), 1.4))
        o.append(curve((306, 140), (312, 158), (310, 176), shade('#877d5e', -0.16), 1.4))
    o += cloth(R_APRON, '#877d5e', 220, 1.25)
    o.append(rpoly([(316, 126), (326, 124), (328, 133), (318, 136)], '#978b6c', 1.5))  # knot
    o.append(path('M324 132 L332 144 L325 146 L320 136 Z', '#8a7e60'))   # tail
    o.append(path('M320 134 L324 148 L317 147 L316 137 Z', '#978b6c'))
    # cuff -> wrist -> two hands gripping stems (continuous, overlapping)
    o.append(rpoly([(260, 164), (274, 164), (273, 176), (260, 176)], '#7e8d86', 2))
    o.append(rpoly([(258, 172), (270, 172), (268, 182), (257, 181)], '#7a4e36', 1.8))
    o.append(rpoly([(270, 148), (279, 155), (265, 172), (252, 163)], '#6e7d75', 2))
    o += hand(256, 166, 2.6, '#75502f', '#5f3f26', 0.85, curl=0.8, simple=tier == 1)   # far hand, higher
    o += hand(263, 175, 1.9, '#7f543a', '#68422c', 0.9, curl=0.9, simple=tier == 1)    # near hand on grip
    # neck + face profile in shadow, nose/chin pointing down-left
    o.append(rpoly([(250, 104), (264, 102), (268, 114), (256, 122), (248, 116)], '#6e4630', 2))
    o.append(path('M244 100 L258 100 L262 110 L254 122 L245 121 L238 113 L240 105 Z', '#65402c'))
    o.append(path('M240 108 L238 114 L243 116 L245 110 Z', '#68402a'))  # nose shadow
    o.append(path('M248 104 L258 104 L259 112 L250 118 L246 112 Z', shade('#65402c', 0.10)))
    # olive headscarf: elongated wrap, hanging front flap, back fold -- not a ball
    o.append(path('M238 104 C234 90 242 80 254 79 C264 78 270 86 269 96 '
                  'L264 106 C256 100 246 99 241 106 C238 109 237 108 238 104 Z', '#7d6f42'))
    o.append(path('M239 102 C235 110 235 118 240 122 C244 115 244 107 242 101 Z', '#6b5e38'))
    o.append(path('M244 84 C252 81 262 83 266 90 C258 86 250 86 244 89 Z', shade('#7d6f42', 0.17)))
    o.append(rpoly([(264, 92), (272, 94), (270, 102), (263, 101)], '#6b5e38', 1.5))
    if detail:
        o.append(curve((242, 98), (250, 92), (262, 94), shade('#7d6f42', -0.22), 1.2))
        o.append(curve((247, 84), (255, 82), (263, 87), shade('#7d6f42', 0.20), 1.1))
    # shoe
    o.append(rpoly([(256, 244), (278, 242), (284, 250), (258, 252)], '#4a3826', 2))
    return o

def build(tier):
    rng = random.Random(20261220 + tier)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'width="{W}" height="{H}">']
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{sky_c(0)}"/>')
    # sky: many thin solid bands (continuous tone, no gradient element)
    nb = {1: 14, 2: 24, 3: 34}[tier]
    for i in range(nb):
        y0 = 88 * i / nb; y1 = 88 * (i + 1) / nb + 0.6
        o.append(f'<rect x="0" y="{y0:.1f}" width="{W}" height="{y1-y0:.1f}" '
                 f'fill="{sky_c((y0+y1)/2)}"/>')
    if tier >= 2:  # soft cloud patches, stepped tones close to sky
        for _ in range(10 if tier == 2 else 26):
            cx = rng.uniform(0, W); cy = rng.uniform(4, 80)
            rx = rng.uniform(28, 70); ry = rng.uniform(2.5, 5.5)
            o.append(ell(round(cx, 1), round(cy, 1), round(rx, 1), round(ry, 1),
                         shade(sky_c(cy), rng.uniform(-0.04, 0.045))))
    if tier == 3:
        o += field_strokes(rng, 1400, 0, 88, sky_c, (14, 30),
                           lambda x, y: rng.uniform(-0.025, 0.025), w=1.1, dlt=0.018)
    # field bands
    nb = {1: 16, 2: 30, 3: 46}[tier]
    for i in range(nb):
        y0 = 86 + (H - 86) * i / nb; y1 = 86 + (H - 86) * (i + 1) / nb + 0.6
        o.append(f'<rect x="0" y="{y0:.1f}" width="{W}" height="{y1-y0:.1f}" '
                 f'fill="{field_c((y0+y1)/2)}"/>')
    # broad light/dark field patches (mid-ground tonal variation)
    if tier >= 2:
        for _ in range(16 if tier == 2 else 34):
            cx = rng.uniform(0, W); cy = rng.uniform(96, 215)
            rx = rng.uniform(24, 66); ry = rng.uniform(3, 8)
            o.append(ell(round(cx, 1), round(cy, 1), round(rx, 1), round(ry, 1),
                         shade(field_c(cy), rng.uniform(-0.09, 0.10))))
    # field stroke field: horizontal far -> short diagonal near, low contrast
    if tier == 3:
        def ang(x, y):
            k = max(0, (y - 150) / 134)
            return rng.uniform(-0.06, 0.06) + k * rng.uniform(-0.55, 0.55)
        o += field_strokes(rng, 3600, 88, H, field_c, (9, 18), ang, w=1.15, dlt=0.032)
    elif tier == 2:
        o += field_strokes(rng, 140, 92, H, field_c, (9, 16),
                           lambda x, y: rng.uniform(-0.25, 0.25), w=1.0, dlt=0.035)
    if tier >= 2:  # scattered sheaf piles in mid-field
        for (px, py, pw) in [(28, 112, 26), (66, 124, 20), (188, 118, 24),
                             (300, 116, 28), (340, 130, 22), (96, 142, 18),
                             (238, 140, 20), (18, 150, 24)]:
            o.append(path(f'M{px} {py} C{px+4} {py-4} {px+pw*0.35} {py-5.5} {px+pw/2} {py-5} '
                          f'C{px+pw-5} {py-5} {px+pw-2} {py-2.5} {px+pw} {py} Z',
                          shade(field_c(py), 0.07)))
    o += distant(rng, tier)
    if tier == 3:
        haze_c = mix(sky_c(82), field_c(96), 0.45)
        o += field_strokes(rng, 70, 72, 102, lambda y: haze_c, (14, 28),
                           lambda x, y: rng.uniform(-0.03, 0.03), w=1.0, dlt=0.015)
    # right foreground hay pile
    o.append(path('M326 192 C330 176 340 164 354 161 C366 159 376 166 380 176 L380 192 Z', '#7d6742'))
    o.append(path('M356 164 C368 162 378 170 380 192 L360 192 C358 180 356 172 356 164 Z',
                  shade('#7d6742', -0.16)))
    if tier >= 2:
        for i in range(12):
            x = 334 + i * 3.8
            o.append(curve((x, 178 - (i % 4) * 3), (x + 4, 184), (x + rng.uniform(2, 8), 191),
                           shade('#7d6742', rng.uniform(-0.14, 0.12)), 1.1))
    # grounded cast shadows (before figures; contact layer added after)
    o += shadow_patch(126, 206, 48, 8, 206, rng)
    o += shadow_patch(200, 218, 50, 9, 218, rng)
    o += shadow_patch(318, 254, 66, 13, 254, rng, strength=1.15)
    o += shadow_patch(72, 202, 20, 5, 202, rng, strength=0.8)
    # figures
    o += figures(rng, tier)
    # contact shadow at hems/feet (over figure bottoms, thin)
    for (cx, cy, rx) in [(128, 206, 34), (196, 217, 40), (300, 250, 36)]:
        o.append(ell(cx, cy, rx, 3.6, shade(field_c(cy), -0.42)))
    # foreground stubble: clustered tufts, irregular -- not a regular pattern
    n_tuft = {1: 0, 2: 24, 3: 115}[tier]
    st = Strokes()
    for _ in range(n_tuft):
        # cluster centres biased to foreground
        cx = rng.uniform(0, W); cy = 196 + (rng.random() ** 0.7) * 86
        base = field_c(cy)
        for _ in range(rng.randint(2, 6)):
            x = cx + rng.gauss(0, 4.5); y = cy + rng.gauss(0, 2.2)
            if y > H - 1: continue
            if any(in_poly(x, y, p) for p in (L_SKIRT, M_SKIRT, R_SKIRT, M_APRON, R_APRON)): continue
            ln = rng.uniform(1.6, 3.8) * (0.7 + (y - 196) / 140)
            a = rng.choice([-math.pi/2 + rng.uniform(-0.9, 0.9), rng.uniform(-0.35, 0.35)])
            col = shade(base, rng.choice([-0.12, -0.06, 0.02, 0.06, 0.10]))
            st.add([(x, y), (x + math.cos(a) * ln * 0.6, y + math.sin(a) * ln * 0.6),
                    (x + math.cos(a) * ln, y + math.sin(a) * ln)], col, 0.95)
    o += st.render()
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    for tier in (1, 2, 3):
        svg = build(tier)
        with open(os.path.join(OUT, f'tier{tier}.svg'), 'w') as f:
            f.write(svg)
        print(f'tier{tier}: {len(svg)} bytes, subpaths={svg.count("M")}')
