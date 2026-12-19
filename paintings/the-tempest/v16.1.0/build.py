#!/usr/bin/env python3
"""Giorgione, The Tempest -- redraw per painting-to-svg-method v16.1.0.
Canvas 380x427. No gradients, no opacity, no blur: soft edges / glow /
shadow by stroke density and direction only. Fine grain (guide 1.4):
stroke width 1.2-2.2, high coverage, colour close to local tone.
Deterministic seed; tiers 1/2/3 from same coordinates.
"""
import math, random, os

W, H = 380, 427
OUT = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(20261219)

# ---------- helpers ----------
def hx(c):
    return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def tohex(t):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in t)
def mix(a, b, t):
    A, B = hx(a), hx(b)
    return tohex(tuple(A[i] + (B[i]-A[i])*t for i in range(3)))
def jitter(c, amt):
    A = hx(c); d = rng.uniform(-amt, amt)
    return tohex(tuple(v + d*rng.uniform(0.6, 1.15) for v in A))

def smooth_closed(pts, tension=0.18):
    """Catmull-Rom closed polygon -> path d."""
    n = len(pts); d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} "
    for i in range(n):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1) % n], pts[(i+2) % n]
        c1 = (p1[0] + (p2[0]-p0[0])*tension/3, p1[1] + (p2[1]-p0[1])*tension/3)
        c2 = (p2[0] - (p3[0]-p1[0])*tension/3, p2[1] - (p3[1]-p1[1])*tension/3)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} "
    return d + "Z"

def poly_d(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"

def in_poly(x, y, pts):
    inside = False; n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
        if (y1 > y) != (y2 > y):
            if x < (x2-x1)*(y-y1)/(y2-y1) + x1:
                inside = not inside
    return inside

subpaths = 0
class Layer:
    """Collects strokes grouped by (colour,width) -> merged subpaths."""
    def __init__(self):
        self.groups = {}
    def stroke(self, pts, colour, width):
        global subpaths; subpaths += 1
        key = (colour, round(width, 1))
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        self.groups.setdefault(key, []).append(d)
    def render(self, clip=None):
        out = []
        for (colour, width), ds in self.groups.items():
            out.append(f'<path d="{" ".join(ds)}" fill="none" stroke="{colour}" '
                       f'stroke-width="{width}" stroke-linecap="round"/>')
        body = "".join(out)
        return f'<g clip-path="url(#{clip})">{body}</g>' if clip else body

clips = {}
def clip_id(name, pts, smooth=True):
    clips[name] = smooth_closed(pts) if smooth else poly_d(pts)
    return name

# ---------- region texture generators (guide 5.4 / 5.5) ----------
def texture(pts, count, palette, direction, length=(4, 9), width=(1.2, 2.0),
            colour_fn=None, smooth=True, name=None):
    """Sample points in region, short strokes. direction: fn(x,y)->angle rad
    or constant. palette: list dark->light, picked by colour_fn(x,y)->t in 0..1
    (default random weighted to middle). Returns svg group clipped to region."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lay = Layer(); placed = 0; tries = 0
    while placed < count and tries < count*30:
        tries += 1
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
        if not in_poly(x, y, pts):
            continue
        t = colour_fn(x, y) if colour_fn else min(1, max(0, rng.gauss(0.5, 0.28)))
        t = 0.5 + (t-0.5)*0.46  # fine grain: colour stays close to local tone
        # interpolate palette
        pos = t*(len(palette)-1); i = min(len(palette)-2, int(pos))
        col = jitter(mix(palette[i], palette[i+1], pos-i), 2.2)
        ang = direction(x, y) if callable(direction) else direction
        ang += rng.gauss(0, 0.09)
        L = rng.uniform(*length)*0.62
        mx, my = x + math.cos(ang)*L/2, y + math.sin(ang)*L/2
        # slight bow: 3-point stroke
        px, py = -math.sin(ang), math.cos(ang)
        bow = rng.uniform(-0.4, 0.4)
        lay.stroke([(x-math.cos(ang)*L/2, y-math.sin(ang)*L/2),
                    (x+px*bow, y+py*bow), (mx, my)], col, rng.uniform(*width)*0.82)
        placed += 1
    cid = clip_id(name or f"c{len(clips)}", pts, smooth)
    return lay.render(cid)

def base(pts, fill, smooth=True):
    d = smooth_closed(pts) if smooth else poly_d(pts)
    return f'<path d="{d}" fill="{fill}"/>'

def shape(pts, fill, density, palette, direction, tier, length=(4, 9),
          width=(1.2, 2.0), colour_fn=None, smooth=True, name=None):
    """Base flat shape + (tier>=2 sparse / tier3 full) texture."""
    out = [base(pts, fill, smooth)]
    if tier == 2:
        density = max(3, density//42)
    elif tier == 3:
        density = int(density*0.52)
    if tier >= 2 and density:
        out.append(texture(pts, density, palette, direction, length, width,
                           colour_fn, smooth, name))
    return "".join(out)

def line(pts, colour, width, dash=None):
    global subpaths; subpaths += 1
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}/>')

def ellipse(cx, cy, rx, ry, fill, rot=0):
    tr = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{tr}/>'

def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'

HORIZ = lambda x, y: rng.gauss(0, 0.05)
def slope(a):
    return lambda x, y: a + rng.gauss(0, 0.12)

# ---------- palettes (sampled, saturation raised for aged photo) ----------
SKY   = ['#33544e', '#476f63', '#5f8a7a', '#749c8a', '#8aa894']
CLOUD_D = ['#2c4a46', '#3d6058', '#527a6c', '#6d9484']
GLOW  = ['#749c8a', '#87ab97', '#9db8a6', '#b3c2a6']
LEAF_D = ['#1e2b1a', '#2a3a20', '#36492a', '#465c34', '#5f7442']
LEAF_L = ['#33452a', '#465c34', '#5f7442', '#75854e', '#8a945e']
GRASS = ['#3d4c2a', '#55663a', '#71804c', '#86935a', '#9aa468']
STONE = ['#8a7355', '#a98a68', '#c2a87f', '#d8c29c', '#e9dcbc']
STONE_D = ['#5f4c36', '#7d6448', '#9a7f5c', '#b89a72']
SKIN  = ['#b98a64', '#cfa078', '#e2b28a', '#eec49c', '#f4d4ac']
SKIN_SH = ['#7d563e', '#9a6c4e', '#b98a64', '#d3a67c']
CLOTH_W = ['#b8a98e', '#d3c6ab', '#ece2cc', '#f8f3e4']
RED   = ['#5e2430', '#7e2f3a', '#9e4048', '#bc5a58', '#d07a6c']
ROCK  = ['#33261e', '#4a382a', '#65503a', '#775c42', '#8f7350']
DIRT  = ['#8a623e', '#ab7c4e', '#c6925c', '#dda972', '#eec48e']
RIVER = ['#12242a', '#1d3438', '#2c4a4c', '#476a66', '#7d9a90']

# ---------- scene ----------
def build(tier):
    global subpaths, clips
    subpaths = 0; clips = {}
    rng.seed(20261219)
    S = []
    S.append(rect(0, 0, W, H, '#5f8a7a'))

    def fringe(pts, pal, count, spread=6):
        lay = Layer()
        for _ in range(count//2 if tier == 3 else count//10 if tier == 2 else 0):
            i = rng.randrange(len(pts)); x, y = pts[i]
            x += rng.gauss(0, spread); y += rng.gauss(0, spread)
            a = rng.uniform(0, math.pi); L = rng.uniform(1.8, 3.8)
            lay.stroke([(x, y), (x+math.cos(a)*L, y+math.sin(a)*L)],
                       jitter(rng.choice(pal), 3), rng.uniform(0.9, 1.4))
        return lay.render()
    # --- sky: horizontal band field, darker storm mass centre-top ---
    sky = [(0, 0), (380, 0), (380, 205), (300, 190), (200, 200), (90, 185), (0, 200)]
    S.append(shape(sky, '#628b7c', 3400, SKY, HORIZ, tier, (5, 9), (1.3, 2.0),
                   colour_fn=lambda x, y: min(1, max(0,
                       0.78 - y/230 - 0.35*math.exp(-((x-205)**2+(y-55)**2)/9000)
                       + rng.gauss(0, 0.07))), smooth=False, name='sky'))
    # storm cloud mass
    cloud = [(120, 8), (185, -5), (255, 12), (285, 55), (262, 105), (275, 140),
             (225, 152), (180, 132), (140, 140), (112, 95), (128, 45)]
    if tier >= 2:
        S.append(texture(cloud, 700 if tier == 3 else 90, CLOUD_D, slope(0.25),
                         (5, 9), (1.3, 2.0), colour_fn=lambda x, y: min(1, max(0,
                             0.25 + y/220 + rng.gauss(0, 0.1))), name='cloud')
                 + fringe(cloud, CLOUD_D, 90, 8))
    # pale glow behind lightning (density, no gradient/opacity)
    glow = [(178, 30), (212, 22), (238, 42), (232, 78), (244, 105), (215, 122),
            (192, 105), (176, 72), (184, 48)]
    if tier >= 2:
        S.append(texture(glow, 950 if tier == 3 else 90, GLOW, slope(0.5),
                         (6, 10), (1.6, 2.4), colour_fn=lambda x, y: min(1, max(0,
                             0.58 - math.hypot(x-210, y-62)/95 + rng.gauss(0, 0.08))),
                         name='glow') + fringe(glow, GLOW[:3], 220, 13))
    # left pale sky gap
    gap = [(38, 60), (95, 48), (125, 85), (110, 140), (70, 160), (40, 125)]
    if tier >= 2:
        S.append(texture(gap, 240 if tier == 3 else 40, SKY[2:], HORIZ,
                         (6, 12), (1.3, 2.0), name='gap'))

    # --- distant town ---
    town_base = [(95, 192), (100, 168), (130, 160), (170, 166), (215, 158),
                 (248, 170), (250, 192)]
    S.append(shape(town_base, '#c9b894', 200, STONE, HORIZ, tier, (4, 8),
                   (1.1, 1.7), smooth=False, name='town'))
    # dome + towers (fixed shapes)
    S.append(base([(118, 168), (122, 156), (130, 150), (138, 156), (140, 168)], '#cfc0a0'))
    S.append(rect(127, 143, 3, 9, '#cbb894'))
    for (x, y, w, h, c) in [(148, 162, 16, 30, '#d8c8a8'), (168, 148, 13, 44, '#d3c4a4'),
                            (188, 158, 20, 34, '#cfbc96'), (212, 150, 12, 42, '#d8caa9'),
                            (104, 170, 14, 22, '#c4ae86'), (228, 164, 16, 28, '#d3bf9c')]:
        S.append(rect(x, y, w, h, c))
        if tier >= 2:
            S.append(line([(x, y+3), (x+w, y+3)], '#a98a68', 1.0))
    # distant tree line in front of town
    dtree = [(150, 196), (160, 172), (195, 164), (235, 170), (252, 192), (240, 200),
             (165, 202)]
    S.append(shape(dtree, '#465c34', 320, LEAF_L, slope(-0.6), tier, (3, 6),
                   (1.2, 1.9), name='dtree'))

    # --- bridge + river ---
    river = [(112, 196), (262, 194), (256, 232), (228, 252), (165, 254),
             (128, 238), (110, 216)]
    S.append(shape(river, '#1d3438', 520, RIVER, HORIZ, tier, (6, 13), (1.2, 2.0),
                   colour_fn=lambda x, y: min(1, max(0,
                       0.15 + 0.5*math.exp(-((x-185)**2)/2600) + rng.gauss(0, 0.09))),
                   name='river'))
    S.append(rect(112, 186, 168, 6, '#7d6448'))          # deck
    S.append(line([(112, 186), (280, 184)], '#c2a87f', 1.6))
    for px in (132, 168, 204, 240):                       # piers
        S.append(rect(px, 192, 7, 34, '#4a3826'))
        S.append(line([(px+3, 218), (px+3, 232)], '#476a66', 2.0))
    if tier >= 2:
        for px in range(118, 278, 13):                    # rail posts
            S.append(line([(px, 186), (px, 179)], '#7d6448', 1.1))

    # --- mid ground / meadow ---
    ground = [(0, 205), (90, 198), (150, 248), (205, 252), (255, 238),
              (320, 252), (380, 240), (380, 427), (0, 427)]
    S.append(shape(ground, '#3f4c2e', 2200, GRASS, slope(-0.35), tier, (4, 8),
                   (1.2, 2.0), colour_fn=lambda x, y: min(1, max(0,
                       0.62 - (y-200)/330 + 0.25*math.exp(-((x-150)**2+(y-260)**2)/7000)
                       + rng.gauss(0, 0.09))), smooth=False, name='ground'))
    # sunlit meadow path centre-left
    meadow = [(92, 212), (150, 232), (168, 285), (150, 345), (105, 360),
              (78, 300), (76, 240)]
    if tier >= 2:
        S.append(texture(meadow, 420 if tier == 3 else 60, GRASS, slope(-0.5),
                         (4, 8), (1.2, 1.9), smooth=False, name='meadow')
                 + fringe(meadow, GRASS, 90, 7))

    # --- left ruin (arched building) ---
    ruin = [(0, 116), (48, 112), (62, 124), (64, 224), (44, 236), (0, 232)]
    S.append(shape(ruin, '#c8ae86', 420, STONE, HORIZ, tier, (4, 9), (1.1, 1.8),
                   smooth=False, name='ruin'))
    S.append(rect(0, 112, 64, 7, '#e0cfa8'))
    S.append(line([(0, 132), (64, 130)], '#e6d7b4', 1.6))
    for (ax, aw) in [(2, 24), (32, 25)]:                  # blind arches
        arch = [(ax, 218), (ax, 162)] + [
            (ax+aw/2 + aw/2*math.cos(math.pi - k*math.pi/6),
             162 - aw/2*math.sin(k*math.pi/6)) for k in range(7)] + [(ax+aw, 218)]
        S.append(shape(arch, '#b39a78', 120, STONE, slope(1.2), tier, (3, 6),
                       (1.1, 1.7), smooth=False, name=f'arch{ax}'))
        S.append(line(arch, '#e9dcbc', 2.0))
        S.append(ellipse(ax+aw/2, 170, 4, 5, '#cbb28c'))  # medallion

    # --- right tower house + far-right building ---
    far_r = [(350, 92), (380, 82), (380, 196), (356, 200), (348, 140)]
    S.append(shape(far_r, '#bfa27c', 260, STONE, HORIZ, tier, (4, 8), (1.1, 1.8),
                   smooth=False, name='farr'))
    tower = [(244, 140), (284, 132), (292, 150), (290, 214), (248, 214), (241, 168)]
    S.append(shape(tower, '#c8ab80', 520, STONE, HORIZ, tier, (4, 9), (1.1, 1.8),
                   smooth=False, name='tower'))
    S.append(base([(238, 142), (260, 120), (296, 134), (290, 148), (246, 150)],
                  '#6b5138', smooth=False))               # roof
    S.append(rect(272, 112, 8, 20, '#9a7f5c'))            # chimney
    for (wx, wy) in [(256, 156), (272, 152), (260, 180), (276, 186), (252, 196)]:
        S.append(rect(wx, wy, 6, 9, '#3a2e22'))
    if tier >= 2:
        S.append(line([(246, 168), (290, 164)], '#a98a68', 1.2))
        S.append(line([(247, 192), (290, 190)], '#a98a68', 1.2))

    # --- trees & bushes (leaf-cluster pattern fill) ---
    def foliage(pts, dens, pal, name, base_fill):
        # jittered multi-point outline: broken leaf edge, not an oval blob
        cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        irr = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            for k in range(3):
                t = k/3; x = x1+(x2-x1)*t; y = y1+(y2-y1)*t
                d = math.hypot(x-cx, y-cy) or 1
                j = rng.uniform(-7, 7)
                irr.append((x+(x-cx)/d*j, y+(y-cy)/d*j))
        top = min(q[1] for q in pts)
        clusters = ""
        if tier >= 2:
            xs = [q[0] for q in irr]; ys = [q[1] for q in irr]
            for _ in range(20 if tier == 3 else 7):
                for _try in range(12):
                    cx2 = rng.uniform(min(xs), max(xs)); cy2 = rng.uniform(min(ys), max(ys))
                    if in_poly(cx2, cy2, irr):
                        break
                tt = min(1, max(0, 0.9 - (cy2-top)/170 + rng.gauss(0, 0.18)))
                pos = tt*(len(pal)-1); ii = min(len(pal)-2, int(pos))
                clusters += ellipse(cx2, cy2, rng.uniform(4, 9),
                                    rng.uniform(3, 7),
                                    jitter(mix(base_fill,
                                               mix(pal[ii], pal[ii+1], pos-ii),
                                               0.55), 3),
                                    rot=rng.uniform(-25, 25))
        tex = ""
        if tier >= 2:
            tex = texture(irr, int(dens*0.52) if tier == 3 else max(3, dens//42),
                          pal, lambda x, y: rng.uniform(0, math.pi), (2.5, 5.5),
                          (1.2, 2.0), colour_fn=lambda x, y: min(1, max(0,
                              0.88 - (y-top)/150 + rng.gauss(0, 0.12))),
                          smooth=False, name=name)
        return base(irr, base_fill, smooth=False) + clusters + tex + fringe(irr, pal, 80)
    # left tall trees
    S.append(foliage([(48, 18), (92, -4), (138, 22), (146, 72), (122, 118),
                      (92, 132), (60, 112), (40, 62)], 950, LEAF_L, 'treeL', '#3d522c'))
    S.append(foliage([(8, 52), (42, 34), (64, 70), (52, 122), (22, 138), (2, 100)],
                     520, LEAF_D, 'treeL2', '#2c3d22'))
    for (tx, ty) in [(84, 96), (100, 84), (66, 110)]:     # trunks
        S.append(line([(tx, ty), (tx-3, 175), (tx-5, 232)], '#4a3826', 3.2))
        S.append(line([(tx, ty+18), (tx-16, ty-6)], '#4a3826', 1.6))
        S.append(line([(tx, ty+10), (tx+15, ty-14)], '#4a3826', 1.6))
    # right great tree
    S.append(foliage([(232, 30), (292, -4), (380, -2), (380, 88), (348, 128),
                      (300, 118), (256, 92), (230, 58)], 1150, LEAF_D, 'treeR', '#2c3d22'))
    S.append(base([(300, 92), (314, 98), (310, 175), (304, 232), (294, 230),
                   (292, 150)], '#4a3826'))               # trunk
    if tier >= 2:
        S.append(line([(303, 110), (300, 220)], '#65503a', 2.0))
        S.append(line([(306, 105), (338, 66)], '#4a3826', 3.0))
        S.append(line([(300, 100), (268, 62)], '#4a3826', 2.6))
    # bushes framing figures
    S.append(foliage([(0, 196), (40, 184), (78, 200), (92, 240), (78, 305),
                      (30, 330), (0, 318)], 800, LEAF_D, 'bushL', '#26331f'))
    S.append(foliage([(246, 205), (300, 182), (356, 192), (380, 228), (380, 362),
                      (336, 358), (312, 300), (268, 258), (244, 232)],
                     1050, LEAF_D, 'bushR', '#222e1c'))
    S.append(foliage([(196, 178), (232, 166), (254, 192), (244, 220), (208, 222),
                      (192, 202)], 340, LEAF_L, 'bushC', '#3d522c'))

    # --- pedestal + broken columns ---
    S.append(base([(90, 206), (102, 204), (103, 246), (92, 246)], '#bdb6a6', smooth=False))
    S.append(base([(97, 205), (102, 204), (103, 246), (98, 246)], '#9d968a', smooth=False))
    S.append(ellipse(96.5, 205, 6.5, 2.4, '#cfc9ba'))
    S.append(base([(109, 220), (118, 218), (119, 246), (110, 246)], '#b8b0a0', smooth=False))
    S.append(base([(114, 219), (118, 218), (119, 246), (115, 246)], '#8f887c', smooth=False))
    S.append(ellipse(113.5, 219, 5, 2.0, '#cfc8b8'))
    if tier >= 2:
        S.append(line([(93, 210), (94, 244)], '#ddd6c6', 1.2))
        S.append(line([(100, 209), (101, 244)], '#7d776c', 1.2))
    ped_top = [(60, 246), (136, 242), (143, 254), (66, 259)]
    S.append(shape(ped_top, '#d8c8a8', 120, STONE, HORIZ, tier, (4, 8), (1.1, 1.7),
                   smooth=False, name='pedtop'))
    ped = [(67, 259), (139, 254), (137, 313), (70, 316)]
    S.append(shape(ped, '#9a7f5c', 520, STONE_D, HORIZ, tier, (4, 9), (1.1, 1.8),
                   colour_fn=lambda x, y: 0.32 + rng.gauss(0, 0.08),
                   smooth=False, name='ped'))
    S.append(base([(122, 256), (139, 254), (137, 313), (122, 314)], '#8a6f4e', smooth=False))
    S.append(base([(66, 314), (140, 312), (150, 322), (72, 324)], '#33452a'))
    if tier >= 2:
        for yy in range(272, 312, 11):
            S.append(line([(70, yy), (137, yy-4)], '#7d6448', 0.8))

    # --- foreground rock, dirt, dark stream, grass tufts ---
    rock = [(100, 372), (116, 348), (152, 338), (214, 338), (256, 352),
            (282, 376), (284, 404), (240, 420), (146, 421), (102, 402)]
    S.append(shape(rock, '#4a382a', 850, ROCK, slope(0.45), tier, (4, 10),
                   (1.3, 2.2), colour_fn=lambda x, y: min(1, max(0,
                       0.72 - (y-332)/130 + rng.gauss(0, 0.1))), smooth=False, name='rock'))
    if tier >= 2:
        S.append(texture([(105, 362), (150, 340), (210, 340), (235, 356),
                          (190, 368), (130, 374)], 200 if tier == 3 else 30,
                         ROCK[2:], slope(0.3), (4, 9), (1.2, 2.0), name='rockhi'))
    if tier >= 2:
        S.append(line([(120, 368), (175, 356), (235, 366)], '#33261e', 2.0))
        S.append(line([(150, 392), (215, 384)], '#3f2f24', 1.8))
    dirt = [(228, 427), (282, 396), (342, 384), (380, 390), (380, 427)]
    S.append(shape(dirt, '#c6925c', 520, DIRT, slope(-0.18), tier, (4, 9),
                   (1.2, 2.0), smooth=False, name='dirt'))
    stream = [(0, 398), (72, 392), (104, 408), (96, 427), (0, 427)]
    S.append(shape(stream, '#22302c', 300, RIVER, HORIZ, tier, (5, 11), (1.2, 2.0),
                   smooth=False, name='stream'))
    path_b = [(86, 427), (120, 412), (205, 414), (238, 427)]
    S.append(shape(path_b, '#b98d5e', 220, DIRT, HORIZ, tier, (4, 8), (1.1, 1.8),
                   smooth=False, name='pathb'))
    # ================= SOLDIER (left) =================
    # legs + shoes first (behind jacket hem)
    S.append(shape([(11, 374), (25, 376), (23, 408), (12, 410)], '#b98a64', 90,
                   SKIN_SH, slope(1.35), tier, (3, 6), (1.1, 1.7), smooth=False, name='slegL'))
    S.append(shape([(35, 376), (49, 374), (53, 406), (40, 408)], '#a97a58', 90,
                   SKIN_SH, slope(1.35), tier, (3, 6), (1.1, 1.7), smooth=False, name='slegR'))
    S.append(base([(5, 408), (26, 407), (29, 416), (7, 417)], '#2c211a'))
    S.append(base([(38, 406), (59, 408), (62, 416), (40, 416)], '#2c211a'))
    # patterned breeches
    breech = [(10, 340), (56, 338), (59, 376), (40, 384), (32, 358), (25, 384),
              (8, 378)]
    S.append(shape(breech, '#a88a68', 300, ['#7d6448', '#a88a68', '#c2a87f', '#8e4a42'],
                   slope(0.9), tier, (3, 6), (1.2, 1.9), name='breech'))
    # red jacket panels + white shirt
    S.append(shape([(1, 282), (24, 268), (33, 282), (31, 344), (10, 350), (0, 332)],
                   '#9e4048', 330, RED, slope(1.25), tier, (4, 8), (1.2, 2.0), name='jackL'))
    S.append(shape([(43, 268), (62, 279), (68, 316), (57, 348), (43, 342), (40, 292)],
                   '#8e343e', 360, RED, slope(1.25), tier, (4, 8), (1.2, 2.0), name='jackR'))
    S.append(shape([(27, 274), (45, 272), (48, 312), (43, 344), (27, 342), (24, 300)],
                   '#ece2cc', 260, CLOTH_W, slope(1.35), tier, (3, 7), (1.1, 1.8), name='shirt'))
    if tier >= 2:
        S.append(line([(33, 282), (32, 338)], '#b8a98e', 1.2))
        S.append(line([(41, 280), (42, 340)], '#c9bda2', 1.2))
        S.append(line([(26, 276), (45, 274)], '#d3c6ab', 1.6))
    # neck, hair mass, profile face (looking right, toward woman)
    S.append(shape([(30, 256), (44, 256), (46, 276), (29, 278)], '#9a6c4e', 70,
                   SKIN_SH, slope(1.2), tier, (3, 5), (1.1, 1.6), smooth=False, name='sneck'))
    hair_s = [(18, 234), (30, 221), (46, 222), (53, 237), (48, 256), (36, 268),
              (22, 264), (15, 249)]
    S.append(shape(hair_s, '#241a16', 320, ['#171008', '#241a16', '#38271e', '#4a3428'],
                   slope(1.1), tier, (3, 6), (1.2, 1.9), name='shair'))
    face_s = [(37, 229), (44, 231), (47, 236), (46, 240), (51, 245), (47, 248),
              (49, 251), (47, 254), (46, 258), (40, 262), (36, 255), (35, 240)]
    S.append(shape(face_s, '#a97a58', 170, SKIN_SH, slope(0.9), tier, (2.5, 5),
                   (1.0, 1.5), colour_fn=lambda x, y: min(1, max(0,
                       0.25 + (x-33)/30 + rng.gauss(0, 0.08))), name='sface'))
    # staff + gripping hand
    S.append(line([(21, 196), (16, 300), (11, 414)], '#c49a62', 2.6))
    S.append(line([(21, 196), (16, 300), (11, 414)], '#e0bc82', 0.9))
    S.append(ellipse(15, 332, 5, 7, '#b98a64', rot=12))
    if tier >= 2:  # soldier: deep-shadow socket by short strokes, no drawn eye
        for (sx, sy, ex, ey, c, w) in [
                (40, 237, 44.5, 236.2, '#6e4c34', 1.4),   # brow shadow
                (41, 239.2, 44.8, 238.8, '#4a3222', 1.3),  # socket shadow
                (41.5, 241.2, 44.5, 240.8, '#7d563e', 1.0),  # lower lid
                (39, 234.2, 45.5, 233.4, '#38271e', 1.2)]:  # brow
            S.append(line([(sx, sy), (ex, ey)], c, w))
        S.append(line([(46, 238), (50.5, 244.5)], '#d3a67c', 1.1))  # nose bridge light
        S.append(line([(47, 248), (49.5, 248.5)], '#7d563e', 1.0))  # under nose
        S.append(line([(46.5, 252.5), (49.5, 252.5)], '#6e4630', 1.1))  # closed mouth

    # ================= WOMAN + BABY (right) =================
    # trailing white cloth on ground
    S.append(shape([(332, 328), (366, 334), (364, 360), (338, 358), (328, 344)],
                   '#ece2cc', 200, CLOTH_W, slope(0.4), tier, (3, 7), (1.1, 1.8), name='trail'))
    # extended leg to the left, foot pointed
    S.append(base([(240, 336), (300, 344), (306, 356), (252, 352)], '#2c3a22'))
    leg_ext = [(312, 322), (288, 314), (272, 310), (262, 316), (248, 322),
               (238, 326), (242, 333), (262, 334), (292, 340), (310, 336)]
    S.append(shape(leg_ext, '#dda87e', 340, SKIN, slope(0.12), tier, (4, 8),
                   (1.2, 1.9), colour_fn=lambda x, y: min(1, max(0,
                       0.75 - (y-314)/42 + rng.gauss(0, 0.07))), name='legext'))
    S.append(base([(240, 322), (226, 324), (219, 329), (228, 333), (241, 332)],
                  '#e8b98e'))  # pointed foot
    # bent leg: thigh + shin down
    S.append(shape([(300, 332), (338, 326), (350, 346), (332, 364), (306, 356),
                    (296, 344)], '#d9a87c', 320, SKIN, slope(0.35), tier, (4, 8),
                   (1.2, 1.9), name='thigh'))
    S.append(shape([(322, 356), (338, 352), (340, 378), (326, 384), (318, 370)],
                   '#dda87e', 170, SKIN, slope(1.3), tier, (3, 7), (1.1, 1.8), name='shin'))
    S.append(base([(322, 380), (340, 380), (342, 388), (324, 388)], '#e8b98e'))
    # white shoulder cloth (large drape)
    drape = [(294, 256), (326, 254), (354, 280), (360, 324), (340, 346),
             (314, 334), (300, 302), (292, 276)]
    S.append(shape(drape, '#f2ecdc', 620, CLOTH_W, slope(1.05), tier, (4, 9),
                   (1.2, 2.0), colour_fn=lambda x, y: min(1, max(0,
                       0.92 - (x-296)/85 - (y-260)/160 + rng.gauss(0, 0.06))),
                   name='drape'))
    if tier >= 2:
        S.append(line([(322, 272), (330, 330)], '#c9bda2', 1.4))
        S.append(line([(340, 282), (344, 334)], '#b8a98e', 1.3))
        S.append(line([(306, 268), (314, 318)], '#d3c6ab', 1.3))
    # chest / breast
    S.append(shape([(284, 268), (308, 264), (318, 288), (310, 318), (288, 318),
                    (280, 292)], '#d3a67c', 300, SKIN_SH, slope(0.9), tier, (3, 7),
                   (1.1, 1.8), name='chest'))
    S.append(ellipse(304, 296, 8.5, 10, '#dda87e', rot=-14))  # breast
    # dark crescent + white cloth behind baby: silhouette separation
    S.append(base([(252, 288), (256, 266), (272, 256), (290, 262), (296, 276),
                   (284, 268), (268, 268), (258, 282), (258, 300), (252, 302)],
                  '#3d3226'))
    S.append(base([(250, 306), (254, 286), (264, 280), (266, 302), (258, 314)],
                  '#ece2cc'))  # cloth edge behind baby
    BABY = ['#d9a87c', '#e8b98e', '#f2cda4', '#f8dcba']
    # baby body: small horizontal torso, paler than the woman
    S.append(shape([(258, 298), (284, 294), (296, 304), (290, 316), (268, 318),
                    (256, 310)], '#eec39e', 240, BABY, slope(0.35), tier, (3, 6),
                   (1.0, 1.6), name='babybody'))
    # baby head: round, back of head to viewer, profile to breast
    S.append(shape([(266, 279), (271, 268), (283, 266), (292, 274), (294, 286),
                    (289, 296), (278, 298), (268, 293), (264, 286)],
                   '#f0c69e', 260, BABY, slope(0.7), tier, (2.5, 5),
                   (1.0, 1.5), colour_fn=lambda x, y: min(1, max(0,
                       0.85 - (x-262)/55 + rng.gauss(0, 0.06))), name='babyhead'))
    if tier >= 2:
        # outline shadow on back/bottom of head (broken, soft)
        S.append(line([(267, 275), (264, 286), (269, 294)], '#8a5f42', 1.5))
        S.append(line([(269, 294), (278, 299), (287, 296)], '#9a6c4e', 1.2))
        # hair cap: short sparse strokes on crown
        for (hx1, hy1, hx2, hy2) in [(270, 272, 276, 268), (277, 269, 284, 267),
                                     (284, 269, 290, 273)]:
            S.append(line([(hx1, hy1), (hx2, hy2)], '#a97c50', 1.2))
        S.append(ellipse(273, 287, 1.8, 2.4, '#eec39e'))       # ear
        S.append(line([(285, 283.5), (289.5, 284.5)], '#8a5f42', 1.0))  # closed eye
        S.append(line([(292, 287), (294.5, 290)], '#c4936e', 1.0))  # nose to breast
        S.append(line([(260, 306), (272, 316)], '#c4936e', 1.3))  # body crease
        S.append(line([(276, 308), (290, 312)], '#dda87e', 2.4))  # baby arm
        S.append(ellipse(292, 313, 3, 2.2, '#f0c69e'))            # baby hand
    # woman forearm across baby to knee + hand
    S.append(shape([(318, 306), (306, 324), (282, 330), (266, 326), (264, 318),
                    (284, 316), (304, 306)], '#dda87e', 260, SKIN, slope(0.18),
                   tier, (3, 7), (1.1, 1.8), name='forearm'))
    S.append(line([(266, 318), (284, 317), (304, 308)], '#8a5f42', 1.3))  # arm shadow edge
    S.append(ellipse(266, 320, 7.5, 4.2, '#e8b98e', rot=-10))  # hand on knee
    if tier >= 2:
        for fx in (260, 265, 270):
            S.append(line([(fx, 317), (fx-2, 324)], '#b98a64', 0.9))
    if tier >= 2:  # creases separating legs / baby / forearm
        S.append(line([(252, 334), (300, 342)], '#a97a58', 1.6))
        S.append(line([(306, 338), (332, 356)], '#9a6c4e', 1.6))
        S.append(line([(318, 360), (336, 356)], '#a97a58', 1.4))
    # neck + hair + face (head tilted, 3/4, gaze out to viewer-left-down)
    S.append(shape([(291, 252), (305, 254), (309, 272), (293, 275)], '#d3a67c', 80,
                   SKIN, slope(1.2), tier, (3, 5), (1.1, 1.6), smooth=False, name='wneck'))
    hair_w = [(271, 234), (280, 217), (297, 214), (308, 228), (307, 254),
              (298, 268), (286, 263), (274, 252)]
    S.append(shape(hair_w, '#5a4030', 340, ['#3a281c', '#5a4030', '#7a5a40', '#9a7a58'],
                   slope(1.15), tier, (3, 6), (1.1, 1.8), name='whair'))
    # face turned left: viewer-left cheek compressed, jaw toward viewer-left
    face_w = [(279, 227), (291, 224), (301, 233), (300, 247), (292, 259),
              (284, 259), (277, 250), (276, 238)]
    S.append(shape(face_w, '#e0af88', 260, SKIN, slope(0.65), tier, (2.5, 5),
                   (1.0, 1.5), colour_fn=lambda x, y: min(1, max(0,
                       0.95 - (x-274)/42 + rng.gauss(0, 0.06))), name='wface'))
    # hair strands over viewer-left cheek + headscarf band
    if tier >= 2:
        S.append(base([(276, 236), (279, 224), (292, 220), (300, 228),
                       (296, 231), (286, 228), (279, 233)], '#5a4030'))  # hair sweep
        S.append(line([(275, 232), (273, 254), (277, 270)], '#4a3428', 1.7))
        S.append(line([(281, 219), (286, 228)], '#7a5a40', 1.2))  # centre part
        S.append(line([(297, 217), (305, 229), (306, 248)], '#d3c6ab', 1.8))
        S.append(line([(304, 228), (306, 252)], '#4a3428', 2.0))
        # brows on the tilted eye line (viewer-left side lower)
        S.append(line([(276.5, 237), (283.5, 237.8)], '#6e4c34', 1.1))
        S.append(line([(288.5, 235.5), (296.5, 233.8)], '#6e4c34', 1.1))
        # eyes: small almond, iris pushed viewer-left+down -> 8-9 o'clock read
        # viewer-left eye (280,241.5); viewer-right eye (292,238.5)
        for (ex, ey) in [(280, 241.5), (292, 238.5)]:
            S.append(ellipse(ex, ey, 2.15, 1.3, '#e9dcc4', rot=-8))
            S.append(ellipse(ex-1.35, ey+0.65, 1.0, 1.0, '#33241a'))
            S.append(line([(ex-2.7, ey-0.2), (ex-0.4, ey-1.7), (ex+2.6, ey-1.0)],
                          '#5a4030', 1.0))
        # nose shifted viewer-left (3/4 turn), mouth under it, tilted
        S.append(line([(286.5, 240), (283.5, 249)], '#c4936e', 1.1))
        S.append(line([(281.5, 250), (285.5, 250.8)], '#a97a58', 1.0))
        S.append(ellipse(284.5, 256.8, 3.4, 1.25, '#b07a66', rot=-7))
        S.append(line([(281, 256.8), (288, 255.9)], '#7d4c3e', 1.0))

    if tier >= 2:  # fine tufts + dark foreground sprig (as in original)
        lay = Layer()
        for _ in range(46 if tier == 3 else 12):
            gx = rng.uniform(90, 265); gy = rng.uniform(334, 356)
            for _ in range(3):
                a = -math.pi/2 + rng.gauss(0, 0.4); L = rng.uniform(2.5, 5)
                lay.stroke([(gx, gy), (gx+math.cos(a)*L, gy+math.sin(a)*L)],
                           jitter(rng.choice(GRASS[1:3]), 5), rng.uniform(0.7, 1.0))
        for (sx, sy, ex, ey) in [(288, 392, 296, 336), (296, 336, 304, 300),
                                 (292, 360, 272, 330), (298, 344, 320, 322)]:
            lay.stroke([(sx, sy), ((sx+ex)/2, (sy+ey)/2), (ex, ey)],
                       '#26331f', 1.0)
            for k in range(1, 7):
                t = k/7 + rng.gauss(0, 0.03); bx, by = sx+(ex-sx)*t, sy+(ey-sy)*t
                for sd in (-1, 1):
                    if rng.random() < 0.25:
                        continue
                    lay.stroke([(bx, by), (bx+sd*rng.uniform(2, 7),
                                           by-rng.uniform(0, 5))],
                               jitter('#2c3d22', 6), 0.85)
        S.append(lay.render())

    # --- lightning last (fixed shape over glow) ---
    bolt = [(220, 58), (209, 80), (217, 82), (203, 112)]
    S.append(line(bolt, '#d9cda2', 3.4))
    S.append(line(bolt, '#fff6d8', 1.5))

    defs = "<defs>" + "".join(
        f'<clipPath id="{k}"><path d="{v}"/></clipPath>' for k, v in clips.items()) + "</defs>"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
           f'width="{W}" height="{H}">' + defs + "".join(S) + "</svg>")
    assert 'Gradient' not in svg and 'opacity' not in svg and '<text' not in svg
    assert 'script' not in svg and 'filter' not in svg
    return svg, subpaths

if __name__ == '__main__':
    for tier in (1, 2, 3):
        svg, n = build(tier)
        p = os.path.join(OUT, f'tier{tier}.svg')
        open(p, 'w').write(svg)
        print(f'tier{tier}: subpaths~{n} bytes={len(svg)} -> {p}')
