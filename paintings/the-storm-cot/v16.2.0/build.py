#!/usr/bin/env python3
"""Generator: single-layer gradient modelling + low-contrast texture strokes.
Fixed seed; same input -> identical SVG. Tiers 1/2/3 share coordinates."""
import math, os, sys

SEED = 20261220
_s = SEED
def rnd():
    global _s
    _s = (_s * 16807) % 2147483647
    return (_s - 1) / 2147483646
def rr(a, b): return a + (b - a) * rnd()

def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def unhx(t): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in t)
def mix(a, b, t):
    A, B = hx(a), hx(b); return unhx(tuple(A[i] + (B[i]-A[i])*t for i in range(3)))
def shade(c, f):  # f>0 lighten toward white, f<0 darken
    return mix(c, '#ffffff' if f > 0 else '#000000', abs(f))

def grad_color(stops, axis, x, y):
    x1, y1, x2, y2 = axis; dx, dy = x2-x1, y2-y1
    t = ((x-x1)*dx + (y-y1)*dy) / max(1e-6, dx*dx+dy*dy)
    t = max(0.0, min(1.0, t))
    for i in range(len(stops)-1):
        p0, c0 = stops[i]; p1, c1 = stops[i+1]
        if p0 <= t <= p1:
            return mix(c0, c1, 0 if p1 == p0 else (t-p0)/(p1-p0))
    return stops[-1][1]

def smooth(pts, close=True, tension=0.16):
    """Catmull-Rom -> cubic Bezier path through pts."""
    n = len(pts)
    if n < 3: return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + (' Z' if close else '')
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    rng = range(n) if close else range(n-1)
    for i in rng:
        p0 = pts[(i-1) % n] if close else pts[max(0, i-1)]
        p1 = pts[i]; p2 = pts[(i+1) % n] if close else pts[i+1]
        p3 = pts[(i+2) % n] if close else pts[min(n-1, i+2)]
        c1 = (p1[0]+(p2[0]-p0[0])*tension, p1[1]+(p2[1]-p0[1])*tension)
        c2 = (p2[0]-(p3[0]-p1[0])*tension, p2[1]-(p3[1]-p1[1])*tension)
        d += f' C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d + (' Z' if close else '')

def limb(pts, widths):
    """Tapered limb polygon along polyline."""
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i-1)]; b = pts[min(len(pts)-1, i+1)]
        dx, dy = b[0]-a[0], b[1]-a[1]; m = math.hypot(dx, dy) or 1
        nx, ny = -dy/m, dx/m; w = widths[i]/2
        L.append((x+nx*w, y+ny*w)); R.append((x-nx*w, y-ny*w))
    return L + R[::-1]

def in_poly(pts, x, y):
    c = False; n = len(pts); j = n-1
    for i in range(n):
        xi, yi = pts[i]; xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/(yj-yi)+xi: c = not c
        j = i
    return c

def edge_dist(pts, x, y):
    best = 1e9; n = len(pts)
    for i in range(n):
        ax, ay = pts[i]; bx, by = pts[(i+1) % n]
        dx, dy = bx-ax, by-ay; L2 = dx*dx+dy*dy or 1e-6
        t = max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/L2))
        best = min(best, math.hypot(x-(ax+dx*t), y-(ay+dy*t)))
    return best

def area(pts):
    return abs(sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1]
                   for i in range(len(pts))))/2

class Canvas:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.items = []; self.defs = []; self.n = 0
    def shape(self, pts, stops, axis, tier=1, angle=0.6, density=0.055,
              contrast=0.10, opacity=None, tension=0.16, width=0.85):
        """Gradient-filled shape; tier3 adds texture strokes clipped inside,
        edge density decay for soft edges. angle: stroke dir (rad) or fn(x,y)."""
        self.n += 1; gid = f'g{self.n}'; cid = f'c{self.n}'
        d = smooth(pts, tension=tension)
        st = ''.join(f'<stop offset="{p}" stop-color="{c}"/>' for p, c in stops)
        self.defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
                         f'x1="{axis[0]}" y1="{axis[1]}" x2="{axis[2]}" y2="{axis[3]}">{st}</linearGradient>')
        self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        op = f' opacity="{opacity}"' if opacity is not None else ''
        def render(t):
            if t < tier: return ''
            out = [f'<path d="{d}" fill="url(#{gid})"{op}/>']
            if t >= 3 and density > 0:
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                want = int(area(pts)*density*0.42); got = 0; tries = 0; groups = {}
                while got < want and tries < want*14+50:
                    tries += 1
                    x = rr(min(xs), max(xs)); y = rr(min(ys), max(ys))
                    if not in_poly(pts, x, y): continue
                    if rnd() > min(1.0, edge_dist(pts, x, y)/6.0): continue
                    a = angle(x, y) if callable(angle) else angle
                    a += rr(-0.35, 0.35); ln = rr(3.5, 7.5)
                    col = grad_color(stops, axis, x, y)
                    col = shade(col, rr(-contrast, contrast))
                    q = tuple(round(v/10)*10 for v in hx(col))
                    groups.setdefault(unhx(q), []).append(
                        f'M{x:.1f} {y:.1f} L{x+ln*math.cos(a):.1f} {y+ln*math.sin(a):.1f}')
                    got += 1
                paths = ''.join(f'<path d="{" ".join(v)}" stroke="{k}" stroke-width="{width}" '
                                f'fill="none" stroke-linecap="round"/>' for k, v in groups.items())
                out.append(f'<g clip-path="url(#{cid})">{paths}</g>')
            return ''.join(out)
        self.items.append(render); return cid
    def raw(self, fn, tier=2):
        self.items.append(lambda t, fn=fn, tier=tier: fn(t) if t >= tier else '')
    def build(self, tier):
        global _s; _s = SEED
        body = ''.join(f(tier) for f in self.items)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" '
                f'width="{self.W}" height="{self.H}"><defs>{"".join(self.defs)}</defs>{body}</svg>')

# ---- shared detail painters (tier>=2) ----
def strokes(segs, color, width=1.0):
    if not segs: return ''
    d = ' '.join(segs)
    return (f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" '
            f'stroke-linecap="round"/>')

def fold_lines(lines, dark, light, width=1.1):
    """lines: list of point-lists; dark line + offset light line (opaque)."""
    out = []
    for pts in lines:
        out.append(strokes([smooth(pts, close=False, tension=0.2)], dark, width))
        off = [(x+1.6, y+0.8) for x, y in pts]
        out.append(strokes([smooth(off, close=False, tension=0.2)], light, width*0.8))
    return ''.join(out)

def leaves(region, palette, count, size=(3, 7), tier3_extra=1.6):
    """Pattern fill: small leaf ellipses inside polygon region."""
    def fn(t):
        global _s; keep = _s; _s = SEED + 777
        n = count if t == 2 else int(count*tier3_extra)
        xs = [p[0] for p in region]; ys = [p[1] for p in region]
        groups = {}; got = 0; tries = 0
        while got < n and tries < n*20+50:
            tries += 1; x = rr(min(xs), max(xs)); y = rr(min(ys), max(ys))
            if not in_poly(region, x, y): continue
            a = rr(0, 6.28); s = rr(*size)
            col = palette[int(rnd()*len(palette)) % len(palette)]
            col = shade(col, rr(-0.08, 0.14))
            p = [(x+s*math.cos(a), y+s*0.45*math.sin(a)),
                 (x+s*0.4*math.cos(a+1.57), y+s*0.4*math.sin(a+1.57)),
                 (x-s*math.cos(a), y-s*0.45*math.sin(a)),
                 (x-s*0.4*math.cos(a+1.57), y-s*0.4*math.sin(a+1.57))]
            groups.setdefault(col, []).append(smooth(p, tension=0.25))
            got += 1
        _s = keep
        return ''.join(f'<path d="{" ".join(v)}" fill="{k}"/>' for k, v in groups.items())
    return fn

def curls(region, palette, count, r=(2.2, 4.5), exclude=None):
    """Hair curl arcs inside region."""
    def fn(t):
        global _s; keep = _s; _s = SEED + 4242
        n = count if t == 2 else int(count*1.8)
        xs = [p[0] for p in region]; ys = [p[1] for p in region]
        groups = {}; got = 0; tries = 0
        while got < n and tries < n*20+50:
            tries += 1; x = rr(min(xs), max(xs)); y = rr(min(ys), max(ys))
            if not in_poly(region, x, y): continue
            if exclude and ((x-exclude[0])/exclude[2])**2+((y-exclude[1])/exclude[3])**2 < 1: continue
            rad = rr(*r); a0 = rr(0, 6.28)
            pts = [(x+rad*math.cos(a0+k*0.9), y+rad*0.8*math.sin(a0+k*0.9)) for k in range(4)]
            col = shade(palette[int(rnd()*len(palette)) % len(palette)], rr(-0.05, 0.18))
            groups.setdefault(col, []).append(smooth(pts, close=False, tension=0.3))
            got += 1
        _s = keep
        return ''.join(strokes(v, k, 1.0) for k, v in groups.items())
    return fn

def eye(cx, cy, w, gaze, iris='#4a5a68', lid='#5a4034'):
    """gaze: (dx,dy) in -1..1 viewer coords; iris offset accordingly."""
    h = w*0.42
    white = (f'M{cx-w/2:.1f} {cy:.1f} Q{cx:.1f} {cy-h:.1f} {cx+w/2:.1f} {cy:.1f} '
             f'Q{cx:.1f} {cy+h*0.75:.1f} {cx-w/2:.1f} {cy:.1f} Z')
    ix, iy = cx+gaze[0]*w*0.20, cy+gaze[1]*h*0.38
    return (f'<path d="{white}" fill="#f2e9dd"/>'
            f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{w*0.21:.1f}" fill="{iris}"/>'
            f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{w*0.10:.1f}" fill="#1a120c"/>'
            f'<circle cx="{ix-w*0.06:.1f}" cy="{iy-w*0.07:.1f}" r="{w*0.045:.1f}" fill="#ffffff"/>'
            f'<path d="M{cx-w/2:.1f} {cy:.1f} Q{cx:.1f} {cy-h*1.15:.1f} {cx+w/2:.1f} {cy:.1f}" '
            f'stroke="{lid}" stroke-width="1.1" fill="none" stroke-linecap="round"/>')

def face(cx, cy, w, h, tilt, gaze, skin_shadow, lip='#a85a52', brow='#4a3220',
         mouth_w=0.34, smile=0.0, iris='#4a5a68'):
    """Fixed-shape facial features over an already-drawn skin shape.
    Eyes at cy-0.08h, nose to cy+0.22h, mouth cy+0.36h (local, pre-tilt)."""
    ex = w*0.21; ey = cy-h*0.10; ew = w*0.30
    parts = [eye(cx-ex, ey, ew, gaze, iris), eye(cx+ex, ey, ew*0.92, gaze, iris)]
    for sx in (-1, 1):
        bx = cx+sx*ex
        parts.append(f'<path d="M{bx-ew*0.55:.1f} {ey-h*0.17:.1f} Q{bx:.1f} {ey-h*0.26:.1f} '
                     f'{bx+ew*0.55:.1f} {ey-h*0.15:.1f}" stroke="{brow}" stroke-width="1.6" '
                     f'fill="none" stroke-linecap="round"/>')
    # nose: shadow side line + tip
    parts.append(f'<path d="M{cx+w*0.03:.1f} {ey+h*0.06:.1f} L{cx+w*0.07:.1f} {cy+h*0.20:.1f} '
                 f'Q{cx:.1f} {cy+h*0.26:.1f} {cx-w*0.08:.1f} {cy+h*0.21:.1f}" '
                 f'stroke="{skin_shadow}" stroke-width="1.2" fill="none" stroke-linecap="round"/>')
    mw = w*mouth_w; my = cy+h*0.38
    parts.append(f'<path d="M{cx-mw/2:.1f} {my:.1f} Q{cx:.1f} {my-h*0.055:.1f} {cx+mw/2:.1f} {my-smile:.1f} '
                 f'Q{cx:.1f} {my+h*0.10:.1f} {cx-mw/2:.1f} {my:.1f} Z" fill="{lip}"/>')
    parts.append(f'<path d="M{cx-mw/2:.1f} {my:.1f} Q{cx:.1f} {my+h*0.03:.1f} {cx+mw/2:.1f} {my-smile:.1f}" '
                 f'stroke="{shade(lip,-0.35)}" stroke-width="1.0" fill="none"/>')
    return f'<g transform="rotate({tilt} {cx} {cy})">{"".join(parts)}</g>'

def hand(cx, cy, w, h, angle, skin, shadow):
    """Gripping/relaxed hand: palm blob + finger lines."""
    pts = [(cx+math.cos(a)*w/2, cy+math.sin(a)*h/2) for a in
           [i*0.785 for i in range(8)]]
    out = [f'<path d="{smooth(pts, tension=0.2)}" fill="{skin}" '
           f'transform="rotate({angle} {cx} {cy})"/>']
    segs = []
    for i in range(4):
        fx = cx-w*0.3+i*w*0.2
        segs.append(f'M{fx:.1f} {cy-h*0.32:.1f} Q{fx+1:.1f} {cy:.1f} {fx:.1f} {cy+h*0.3:.1f}')
    out.append(f'<g transform="rotate({angle} {cx} {cy})">{strokes(segs, shadow, 0.9)}</g>')
    return ''.join(out)

def foot(ankle, toe_dir, length, skin, shadow):
    """Elongated foot from ankle toward toe_dir (unit-ish), toes hinted."""
    ax, ay = ankle; dx, dy = toe_dir
    m = math.hypot(dx, dy); dx, dy = dx/m, dy/m; nx, ny = -dy, dx
    pts = [(ax+nx*5, ay+ny*5), (ax+dx*length*0.55+nx*6, ay+dy*length*0.55+ny*6),
           (ax+dx*length, ay+dy*length), (ax+dx*length*0.8-nx*4, ay+dy*length*0.8-ny*4),
           (ax-nx*5, ay-ny*5)]
    segs = []
    for i in range(3):
        t = 0.82+i*0.05
        segs.append(f'M{ax+dx*length*t+nx*(2-i*2):.1f} {ay+dy*length*t+ny*(2-i*2):.1f} '
                    f'l{dx*4:.1f} {dy*4:.1f}')
    return (f'<path d="{smooth(pts, tension=0.18)}" fill="{skin}"/>'
            + strokes(segs, shadow, 0.8))

def write_all(cv, outdir):
    os.makedirs(outdir, exist_ok=True)
    for tier in (1, 2, 3):
        svg = cv.build(tier)
        with open(os.path.join(outdir, f'tier{tier}.svg'), 'w') as f: f.write(svg)
        print(f'tier{tier}: {svg.count(chr(77))} M, {len(svg)} bytes')

# ---- Pierre Auguste Cot, The Storm (1880), canvas 380x575 ----
# Gaze adjudication: woman viewer coords right-up 1-2 o'clock.
cv = Canvas(380, 575)
SKIN_W = [(0,'#f6ddc4'),(0.55,'#eec39e'),(1,'#cf9a72')]
SKIN_M = [(0,'#eec39e'),(0.55,'#dda87c'),(1,'#b57f56')]

# background: storm-dark sky / hills
cv.shape([(-5,-5),(385,-5),(385,580),(-5,580)],
         [(0,'#16242a'),(0.45,'#0e1a1e'),(1,'#1c2016')], (0,0,120,575),
         angle=0.15, density=0.03, contrast=0.06)
cv.shape([(0,60),(90,28),(190,18),(290,40),(380,20),(380,150),(300,120),(180,95),(60,110),(0,130)],
         [(0,'#101e24'),(1,'#0a1418')], (0,0,0,150), angle=0.1, density=0.03, contrast=0.05)
# right slope
cv.shape([(245,268),(325,242),(380,238),(380,470),(300,500),(258,420),(242,335)],
         [(0,'#2e3022'),(0.6,'#23251b'),(1,'#1b1d15')], (240,230,380,470),
         angle=0.5, density=0.05, contrast=0.09)
# ground path, light diagonal
cv.shape([(0,520),(120,492),(260,462),(380,448),(380,580),(0,580)],
         [(0,'#6d5a3e'),(0.5,'#a8895c'),(1,'#c9ab7c')], (0,580,380,450),
         angle=0.05, density=0.05, contrast=0.08)
cv.shape([(30,545),(200,512),(380,492),(380,580),(0,580),(0,560)],
         [(0,'#bfa071'),(1,'#dec294')], (0,575,380,500), angle=0.03, density=0.04, contrast=0.06)
# left rock + bush
cv.shape([(0,292),(38,300),(52,380),(40,500),(0,530)],
         [(0,'#6a5f4c'),(1,'#3e382c')], (0,300,50,520), angle=1.2, density=0.05, contrast=0.1)
BUSH = [(4,360),(26,322),(52,336),(74,306),(98,326),(122,348),(108,386),(124,424),(100,462),(108,500),(72,518),(44,500),(20,522),(6,470),(16,420),(2,392)]
cv.shape(BUSH, [(0,'#2e4426'),(0.6,'#1e3019'),(1,'#14220f')], (20,310,110,520),
         angle=0.8, density=0.06, contrast=0.1)
cv.raw(leaves(BUSH, ['#24381d','#1c2e18','#2c4426','#3a4626','#4a3a20'], 340, size=(2.2,4.5)), tier=2)
# dark hanging fur/cloth left of man
cv.shape([(102,258),(128,300),(122,352),(96,368),(72,340),(78,292)],
         [(0,'#241a12'),(1,'#0f0b08')], (90,260,120,365), angle=1.3, density=0.05, contrast=0.12)

# gold cloak billowing overhead (back layer)
CLOAK = [(56,134),(64,110),(90,114),(114,94),(146,64),(168,54),(186,72),(218,66),
         (252,84),(276,116),(278,162),(264,214),(244,258),(224,232),(202,192),
         (172,164),(130,156),(94,152),(62,150)]
cv.shape(CLOAK, [(0,'#e8c078'),(0.35,'#c98f42'),(0.7,'#a96f2c'),(1,'#7d4f1e')],
         (70,60,270,260), angle=lambda x,y: 0.5+0.4*math.sin(x/60), density=0.06, contrast=0.09)
for _pts,_st in [
 ([(92,118),(150,100),(205,102),(190,124),(135,128),(98,136)],[(0,'#e8c078'),(1,'#c98f42')]),
 ([(150,72),(185,110),(200,158),(180,162),(160,112),(140,84)],[(0,'#b57f36'),(1,'#96662a')]),
 ([(222,84),(256,116),(264,168),(242,172),(232,122),(214,96)],[(0,'#c98f42'),(1,'#8a5a24')]),
 ([(196,168),(228,200),(240,244),(220,248),(202,204),(188,180)],[(0,'#a96f2c'),(1,'#7d4f1e')]),
 ([(84,140),(140,148),(190,162),(186,178),(128,166),(88,158)],[(0,'#a96f2c'),(1,'#8a5a24')])]:
    cv.shape(_pts,_st,(80,70,270,250),tier=2,angle=0.6,density=0.04,contrast=0.07)
# cloak knot at woman's hand + flutter piece at waist right
cv.shape([(168,140),(196,132),(208,156),(192,178),(168,168)],
         [(0,'#d9a856'),(1,'#8a5a24')], (170,135,205,175), angle=0.7, density=0.06, contrast=0.1)
cv.shape([(236,276),(272,266),(310,280),(288,288),(268,300),(244,292)],
         [(0,'#c98f42'),(1,'#7d4f1e')], (240,265,312,298), tension=0.08, angle=0.2, density=0.06, contrast=0.1)

# man: raised arm, torso, front leg
cv.shape(limb([(68,124),(58,178),(66,222),(94,242)],[15,16,19,24]), SKIN_M, (55,120,100,245),
         angle=1.35, density=0.06, contrast=0.07)
cv.shape([(96,234),(122,220),(146,228),(154,268),(148,314),(124,328),(104,300),(94,262)],
         SKIN_M, (95,225,158,325), angle=1.1, density=0.06, contrast=0.07)
cv.shape(limb([(152,350),(146,404),(166,466),(190,512)],[34,26,19,14]), SKIN_M, (140,350,195,515),
         angle=1.25, density=0.06, contrast=0.07)
cv.shape(limb([(185,360),(198,420),(204,478)],[28,22,16]),
         [(0,'#d9a87c'),(1,'#a8744c')], (180,360,210,480), angle=1.3, density=0.05, contrast=0.07)
# fur skirt + teal sash + horn
cv.shape([(120,308),(166,296),(206,310),(214,356),(198,392),(186,366),(168,398),(152,368),
          (134,394),(124,356),(112,332)],
         [(0,'#5a3a20'),(0.6,'#3e2814'),(1,'#261708')], (120,295,210,395),
         angle=1.35, density=0.07, contrast=0.12)
cv.raw(lambda t: fold_lines([[(130,310),(140,350),(138,385)],[(165,305),(172,348),(168,388)],
                             [(196,318),(200,355),(194,385)]], '#1e1206', '#7a5230', 1.4), tier=2)
cv.shape([(126,306),(168,296),(204,302),(202,312),(162,316),(128,316)],
         [(0,'#1f6a72'),(1,'#0f3d46')], (125,300,205,320), angle=0.1, density=0.06, contrast=0.1, tension=0.05)
cv.shape([(154,320),(174,317),(178,330),(164,339),(154,332)],
         [(0,'#e0c090'),(1,'#9a7440')], (150,315,180,340), angle=0.4, density=0.05, contrast=0.08)

# woman body under sheer (torso, hips, legs) - named occluded form
cv.shape([(168,238),(208,230),(232,262),(230,318),(214,368),(196,330),(178,300),(164,268)],
         SKIN_W, (165,235,232,365), angle=1.2, density=0.05, contrast=0.06)
# extended leg (skin, emerges right of skirt) + standing leg
cv.shape(limb([(228,378),(282,392),(330,398)],[30,22,16]), SKIN_W, (225,375,335,405),
         angle=0.08, density=0.06, contrast=0.07)
cv.shape(limb([(222,420),(228,478),(232,514)],[26,19,14]), SKIN_W, (215,420,240,515),
         angle=1.45, density=0.06, contrast=0.07)

cv.shape([(182,300),(224,300),(244,360),(262,424),(240,470),(214,462),(202,400),(190,345)],
         [(0,'#f2d7ba'),(1,'#d9ae86')], (185,300,260,470), angle=1.2, density=0.04, contrast=0.05)
# sheer dress: bodice + sleeve + skirt, SINGLE path, opacity 0.42 (thin gauze)
# (two subpaths in one path element via raw, gradient defined by shape below trick:
#  use shape() with combined outline instead)
DRESS = [(176,242),(206,232),(228,248),(244,238),(262,252),(258,278),(240,284),
         (238,322),(252,372),(282,412),(322,438),(326,462),(292,470),(258,458),
         (246,478),(232,494),(218,480),(210,494),(204,460),(204,410),(196,356),(182,308),(168,272)]
cv.shape(DRESS, [(0,'#ffffff'),(0.5,'#f4e8da'),(1,'#d9c4ae')], (175,235,320,490),
         angle=lambda x,y: 1.15+0.3*math.sin(y/70), density=0.045, contrast=0.05, opacity=0.5)
cv.raw(lambda t: fold_lines([
    [(196,258),(200,320),(206,400),(214,472)],
    [(222,262),(230,330),(244,410),(262,458)],
    [(248,300),(262,362),(292,420),(314,450)],
    [(184,280),(190,345),(196,420)],
    [(236,252),(250,262),(254,276)]], '#c4b29c', '#efe6da', 0.7), tier=2)

# man hand on woman waist (over dress)
cv.raw(lambda t: hand(218, 284, 28, 16, -18, '#e2ac7e', '#a8744c'), tier=2)
cv.shape([(206,272),(232,268),(238,282),(224,294),(206,288)],
         [(0,'#eec39e'),(1,'#c68f5e')], (205,270,238,292), angle=0.2, density=0.04, contrast=0.06, tier=1)

# heads: hair masses first, then faces, then features
MANHAIR = [(92,196),(98,168),(124,156),(150,166),(158,192),(148,216),(128,224),(104,220),(90,210)]
cv.shape(MANHAIR, [(0,'#2c2018'),(1,'#0e0a08')], (95,160,155,222), angle=0.8, density=0.07, contrast=0.14)
cv.shape([(104,190),(126,178),(146,188),(148,214),(134,234),(114,232),(102,214)],
         SKIN_M, (104,182,148,232), angle=1.0, density=0.05, contrast=0.06)
cv.raw(curls(MANHAIR, ['#3a2a1c','#191008','#54402a'], 90, exclude=(126,208,24,30)), tier=2)
# woman hair (behind face, over cloak)
WHAIR = [(150,206),(154,178),(180,164),(208,172),(224,198),(220,232),(204,252),
         (188,238),(172,256),(158,282),(148,258),(146,228)]
cv.shape(WHAIR, [(0,'#a87c48'),(0.55,'#7d552c'),(1,'#4e3018')], (150,168,222,280),
         angle=1.1, density=0.07, contrast=0.11)
cv.shape([(164,200),(186,188),(206,198),(208,224),(196,246),(178,244),(164,226)],
         SKIN_W, (164,192,208,245), angle=1.0, density=0.05, contrast=0.05)
cv.raw(curls(WHAIR, ['#c9a068','#96703e','#5f3f20'], 110, exclude=(186,218,24,30)), tier=2)
# woman raised arm over hair right side
cv.shape(limb([(188,150),(222,172),(234,208),(226,242)],[13,14,15,19]), SKIN_W, (185,148,238,245),
         angle=1.0, density=0.06, contrast=0.07)
cv.raw(lambda t: hand(184, 148, 26, 18, -25, '#f0cba6', '#c08a5e')
       + hand(66, 120, 22, 26, 10, '#e2ac7e', '#a8744c'), tier=2)
# faces: man gaze right toward woman; woman gaze viewer right-up 1-2 o'clock
cv.raw(lambda t: face(127, 209, 36, 46, 7, (0.85, 0.05), '#a8744c',
                      lip='#9a5548', mouth_w=0.42, smile=2.0, iris='#3a2c20'), tier=2)
cv.raw(lambda t: face(186, 217, 37, 48, -9, (0.8, -0.75), '#c08a5e',
                      lip='#b06058', mouth_w=0.32, smile=0.0, iris='#54626e'), tier=2)
# woman hand near man neck
cv.raw(lambda t: hand(102, 232, 20, 24, 15, '#f0cba6', '#c08a5e'), tier=2)

# feet
cv.raw(lambda t: foot((192,514), (-0.55,0.75), 30, '#e2ac7e', '#a8744c')
       + foot((233,516), (-0.6,0.7), 28, '#f0cba6', '#c08a5e')
       + foot((332,399), (0.85,0.55), 26, '#f0cba6', '#c08a5e'), tier=1)
# foreground plants bottom right + lightning + signature (tier2)
cv.raw(leaves([(292,505),(345,488),(380,500),(380,560),(320,568),(292,540)],
              ['#24381f','#2c4426','#3d502c','#5a4626'], 110, size=(2.2,4.5)), tier=2)
cv.raw(lambda t: strokes(['M318 12 L352 34','M300 34 L332 40'], '#c9b490', 1.2), tier=2)
cv.raw(lambda t: strokes(['M28 552 q4-6 8 0 q4-6 8 0 M52 552 q3-7 7-1 q5 5 8 0 M76 552 l8-3 M88 549 l2 5'],
                         '#8a7554', 0.9), tier=2)

if __name__ == '__main__':
    write_all(cv, os.path.dirname(os.path.abspath(__file__)))
