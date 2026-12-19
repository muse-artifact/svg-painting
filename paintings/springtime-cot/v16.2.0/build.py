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

# ---- Pierre Auguste Cot, Springtime (1873), canvas 380x661 ----
cv = Canvas(380, 661)
SKIN_W = [(0,'#f8e2c8'),(0.55,'#f0c9a2'),(1,'#d3a276')]
SKIN_M = [(0,'#eec39e'),(0.55,'#dda87c'),(1,'#b57f56')]

# forest background
cv.shape([(-5,-5),(385,-5),(385,666),(-5,666)],
         [(0,'#5d6b4e'),(0.4,'#42503a'),(1,'#232b1e')], (0,0,200,661),
         angle=1.2, density=0.03, contrast=0.07)
# distant trunks
for _x,_w,_c in [(18,5,'#3a4634'),(48,4,'#46523c'),(150,4,'#3f4c38'),(196,5,'#4a563e')]:
    cv.shape([(_x,0),(_x+_w,0),(_x+_w+4,330),(_x+2,330)],
             [(0,_c),(1,shade(_c,-0.25))],(_x,0,_x+8,330),tier=2,angle=1.5,density=0.04,contrast=0.08)
cv.raw(lambda t: '<rect x="233" y="-4" width="17" height="138" fill="#a89e8a"/>'
       + strokes(['M234 30 h15','M234 62 h15','M235 96 h14'],'#4a4438',2.2), tier=2)
# sunlit foliage centre-right
FOL = [(178,96),(240,66),(302,92),(322,160),(306,246),(262,300),(206,286),(176,220),(168,150)]
cv.shape(FOL, [(0,'#8fa354'),(0.55,'#6d8444'),(1,'#465a34')], (300,80,190,300),
         angle=0.7, density=0.05, contrast=0.1)
cv.raw(leaves(FOL, ['#a8b45e','#8fa354','#6d8444','#52663a','#c2cc74'], 380, size=(2,4.2)), tier=2)
FOL2 = [(20,60),(110,30),(168,80),(150,180),(90,230),(24,200)]
cv.shape(FOL2, [(0,'#5d6d4a'),(1,'#38462f')], (30,40,160,220), angle=0.9, density=0.04, contrast=0.09)
cv.raw(leaves(FOL2, ['#6d7d54','#526344','#3f4e36','#7d8f5e'], 240, size=(2,4.2)), tier=2)
for _pts in [[(150,120),(205,92),(238,130),(220,190),(168,196),(146,160)],
             [(258,210),(312,196),(330,252),(300,306),(258,282)],
             [(36,210),(104,196),(128,252),(84,300),(30,272)]]:
    cv.shape(_pts,[(0,'#52663a'),(1,'#38462c')],(40,100,330,300),tier=2,angle=0.8,density=0.04,contrast=0.09)
# big tree trunk right
cv.shape([(300,0),(380,0),(380,430),(338,430),(318,330),(322,220),(306,110)],
         [(0,'#7a5f46'),(0.55,'#5a4430'),(1,'#382818')], (310,0,380,430),
         angle=1.35, density=0.055, contrast=0.1)
cv.raw(lambda t: fold_lines([[(332,40),(336,180),(340,330)],[(356,30),(358,200),(356,380)],
                             [(318,120),(326,250),(330,380)]], '#2c1e10', '#96785a', 1.3), tier=2)
cv.raw(leaves([(300,240),(360,220),(380,270),(370,360),(322,380),(302,310)],
              ['#5d7440','#7d9248','#9db45c','#42562e'], 150, size=(2.4,5)), tier=2)
# dark water / shadow left-lower, ground rocks
cv.shape([(0,330),(90,320),(120,430),(80,540),(0,560)],
         [(0,'#33402e'),(1,'#1c241a')], (0,330,110,550), angle=0.4, density=0.04, contrast=0.08)
cv.shape([(0,540),(150,522),(300,540),(380,528),(380,666),(0,666)],
         [(0,'#4a4030'),(0.6,'#5f5138'),(1,'#8a6f42')], (0,661,380,530),
         angle=0.08, density=0.045, contrast=0.09)
cv.shape([(96,576),(190,556),(258,578),(240,618),(140,626),(100,606)],
         [(0,'#6d604c'),(1,'#453b2c')], (100,560,255,625), angle=0.2, density=0.05, contrast=0.09)
cv.shape([(0,632),(160,620),(320,630),(380,624),(380,666),(0,666)],
         [(0,'#8a6836'),(1,'#b58c4a')], (0,661,380,625), angle=0.03, density=0.04, contrast=0.07)

# swing seat
cv.shape([(84,402),(120,394),(122,416),(88,424)],
         [(0,'#c9a86e'),(1,'#8a6c40')], (85,395,122,422), angle=0.1, density=0.04, contrast=0.08)

# man: raised arm, red robe
cv.shape(limb([(92,122),(58,178),(52,222),(78,248)],[16,17,19,24]), SKIN_M, (50,120,95,250),
         angle=1.2, density=0.055, contrast=0.07)
ROBE = [(76,238),(118,222),(162,238),(186,292),(196,362),(176,424),(132,438),(104,410),
        (92,350),(66,306),(58,268)]
cv.shape(ROBE, [(0,'#b4502a'),(0.5,'#8f3818'),(1,'#5f2210')], (70,230,195,435),
         angle=1.25, density=0.055, contrast=0.09)
cv.shape([(58,262),(84,250),(96,300),(82,352),(60,330),(52,292)],
         [(0,'#c05c30'),(1,'#7d2e14')], (55,255,95,350), angle=1.3, density=0.05, contrast=0.09)
cv.raw(lambda t: fold_lines([[(104,250),(112,330),(118,408)],[(146,246),(158,330),(162,416)],
                             [(80,300),(92,360),(104,404)]], '#4e1a0a', '#d97c4a', 1.2), tier=2)
# sash
cv.shape([(108,330),(156,322),(184,334),(180,348),(132,352),(110,344)],
         [(0,'#a81e1e'),(1,'#5f0f14')], (105,320,185,358), angle=0.15, density=0.05, contrast=0.1, tension=0.05)
# woman body under sheer (torso + legs, named occluded form)
cv.shape([(178,282),(232,278),(266,326),(296,400),(314,478),(296,544),(256,550),
          (236,470),(212,392),(190,332)],
         SKIN_W, (180,280,305,545), angle=1.25, density=0.045, contrast=0.06)
# sheer dress + shoulder scarf + tail: single path, opacity 0.48
DRESS = [(196,282),(238,286),(282,266),(308,274),(300,294),(272,306),(300,360),
         (328,440),(332,516),(306,552),(272,540),(258,576),(226,606),(206,588),
         (222,540),(222,460),(206,380),(188,322)]
cv.shape(DRESS, [(0,'#ffffff'),(0.5,'#f4e8da'),(1,'#d3bda6')], (200,270,330,600),
         angle=lambda x,y: 1.2+0.25*math.sin(y/80), density=0.04, contrast=0.05, opacity=0.5)
cv.raw(lambda t: fold_lines([
    [(224,310),(238,400),(244,500),(236,572)],
    [(258,322),(282,410),(296,500)],
    [(206,350),(218,450),(226,540)],
    [(252,286),(286,276),(308,282)]], '#c4b29c', '#efe6da', 0.7), tier=2)
# blue ribbon edge on scarf
cv.raw(lambda t: strokes([smooth([(252,284),(288,272),(312,280)],close=False)], '#7d9ab5', 1.4), tier=2)

# man legs crossed in front of dress
cv.shape(limb([(182,388),(222,368),(248,360)],[34,31,27]), SKIN_M, (175,360,255,395),
         angle=0.15, density=0.05, contrast=0.07)
cv.shape(limb([(248,362),(234,438),(244,516),(262,568)],[27,22,17,13]), SKIN_M, (235,365,268,570),
         angle=1.45, density=0.055, contrast=0.07)
cv.shape(limb([(196,420),(210,478),(196,512)],[26,20,15]),
         [(0,'#d9a87c'),(1,'#a8744c')], (190,420,215,515), angle=1.3, density=0.045, contrast=0.07)
cv.raw(lambda t: foot((264,570),(0.8,0.35),32,'#e2ac7e','#a8744c')
       + foot((196,514),(-0.3,0.8),24,'#dda87c','#a8744c')
       + foot((282,544),(0.25,0.85),24,'#f0cba6','#c08a5e'), tier=1)

# woman arms: raised right, left around man's neck
cv.shape(limb([(292,160),(258,198),(234,240)],[15,16,20]), SKIN_W, (230,158,296,245),
         angle=0.9, density=0.055, contrast=0.07)
cv.shape(limb([(92,226),(140,262),(196,282),(228,286)],[17,18,19,20]), SKIN_W, (90,224,232,290),
         angle=0.25, density=0.055, contrast=0.07)

# heads
MANHAIR = [(96,208),(100,176),(122,156),(154,150),(180,166),(186,196),(172,224),(146,238),(116,234),(98,226)]
cv.shape(MANHAIR, [(0,'#4a3220'),(0.55,'#2c1c10'),(1,'#140c06')], (108,156,194,238),
         angle=0.8, density=0.065, contrast=0.13)
# man profile face (forehead-nose-lips-chin silhouette) in hair shadow
cv.shape([(158,196),(178,202),(182,216),(176,224),(180,234),(168,246),(152,242),(148,218)],
         [(0,'#dda87c'),(1,'#a8744c')], (158,198,192,245), angle=1.1, density=0.045, contrast=0.07)
cv.raw(curls(MANHAIR, ['#5f4230','#2c1c10','#7d5c3e'], 110, exclude=(166,222,26,30)), tier=2)
cv.raw(lambda t: strokes(['M156 216 Q166 220 176 217'], '#2c1c10', 1.6)
       + strokes(['M172 236 Q177 238 180 235'], '#8a4f42', 1.2), tier=2)
WHAIR = [(158,238),(166,208),(196,196),(226,208),(238,238),(226,266),(204,258),
         (184,268),(164,262)]
cv.shape(WHAIR, [(0,'#e0c088'),(0.55,'#c09a5c'),(1,'#8a683a')], (160,200,236,266),
         angle=0.9, density=0.06, contrast=0.1)
cv.shape([(172,228),(196,216),(218,228),(220,254),(204,272),(184,268),(172,250)],
         SKIN_W, (172,220,220,270), angle=1.0, density=0.045, contrast=0.05)
cv.raw(curls(WHAIR, ['#eed09c','#c9a468','#96703e'], 90, exclude=(196,244,26,30)), tier=2)
# woman face: gaze viewer left-up ~10:30 / 10:00
cv.raw(lambda t: face(196, 245, 40, 48, -13, (-0.75,-0.6), '#c08a5e',
                      lip='#b06a5e', mouth_w=0.34, smile=1.6, iris='#54626e'), tier=2)
cv.raw(lambda t: hand(88, 224, 22, 20, -20, '#f0cba6', '#c08a5e'), tier=2)

# ropes over figures + gripping hands
for _pts in [[(84,-4),(90,120),(100,260),(110,402)],[(322,-4),(306,140),(292,262),(288,330)]]:
    cv.shape(limb(_pts,[7,7,7,7]), [(0,'#6d5638'),(1,'#3e2f1c')],
             (_pts[0][0],0,_pts[-1][0],400), angle=1.5, density=0.05, contrast=0.12)
cv.raw(lambda t: strokes([f'M{86+i*2.2:.0f} {i*26} l7 9' for i in range(16)]
                         + [f'M{318-i*2.0:.0f} {i*22} l-7 9' for i in range(15)],
                         '#2c2010', 1.3), tier=2)
cv.raw(lambda t: hand(92, 120, 24, 28, 8, '#e2ac7e', '#a8744c')
       + hand(294, 158, 24, 26, -12, '#f0cba6', '#c08a5e'), tier=2)

# foreground iris leaves bottom-left + flowers + signature
def iris_leaves(t):
    global _s; keep=_s; _s=SEED+99; segs=[]; cols=['#223c22','#2c4a2a','#3d5f34','#182c18']
    groups={}
    for i in range(46 if t==2 else 70):
        x=rr(2,104); h=rr(90,215); bend=rr(-26,30)
        col=cols[int(rnd()*4)%4]
        groups.setdefault(col,[]).append(
            f'M{x:.0f} 661 Q{x+bend*0.3:.0f} {661-h*0.6:.0f} {x+bend:.0f} {661-h:.0f}')
    _s=keep
    return ''.join(strokes(v,k,2.2) for k,v in groups.items())
cv.raw(iris_leaves, tier=2)
cv.raw(lambda t: ''.join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#f4ecd8"/>'
                         f'<circle cx="{x}" cy="{y}" r="1.3" fill="#d9a83e"/>'
                         for x,y in [(188,612),(206,620),(240,614)]), tier=2)
cv.raw(lambda t: strokes(['M292 646 q4-6 8 0 q4-6 8 0 M316 646 q3-7 7-1 q5 5 8 0'],
                         '#6d5638', 1.0), tier=2)
# butterflies
cv.raw(lambda t: '<ellipse cx="176" cy="96" rx="6" ry="3.4" fill="#e8d878" transform="rotate(-24 176 96)"/>'
       '<ellipse cx="202" cy="112" rx="5.4" ry="3" fill="#e8d878" transform="rotate(20 202 112)"/>', tier=2)

if __name__ == '__main__':
    write_all(cv, os.path.dirname(os.path.abspath(__file__)))
