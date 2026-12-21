#!/usr/bin/env python3
"""Tier2 fix round2: spiral arms (not concentric), broken-arc halos (no discs/radials),
slope arcs on hills, flame curves in cypress, de-iconised village. Tier1/3 untouched."""
import math, os
SRC = os.path.expanduser("~/workspace/starry-night-v18-tiers/generator.py")
code = open(SRC).read().split("# ---------- skeleton ----------")[0]
g = {'__file__': SRC}; exec(code, g)
r, pick, svg = g['r'], g['pick'], g['svg']
STARS, MOON, SWIRLS, CYPRESS, HILL, PALE, W, H = (g[k] for k in
    ('STARS','MOON','SWIRLS','CYPRESS','HILL','PALE','W','H'))
OUT = os.path.expanduser("~/workspace/starry-night-v18-tiers")
# reseed for this round
g['s'] = 20261223

def P(pts, color, wdt, op=1.0):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{wdt:.1f}" '
            f'stroke-linecap="round" opacity="{op:.2f}"/>')

def hill_y(x): return 228 - 0.17 * x

t2 = [f'<rect width="{W}" height="{H}" fill="#24356e"/>',
      f'<path d="{PALE}" fill="#5d7396"/>']

# ---- sky flow strokes (under swirls), tangent field ----
def field(x, y):
    vx, vy = 1.0, 0.30 * math.sin(x / 45 + y / 32)
    for cx, cy, st, rad in SWIRLS:
        dx, dy = x - cx, y - cy
        f = st * math.exp(-(dx*dx + dy*dy) / (2 * rad * rad))
        vx += -dy / rad * f * 2.4; vy += dx / rad * f * 2.4
    n = math.hypot(vx, vy) or 1
    return vx / n, vy / n

for _ in range(300):
    x, y = r() * W, r() * 205
    if y > hill_y(x) - 4: continue
    if min(math.hypot(x-sx, y-sy) for sx, sy, sr in STARS) < 12: continue
    if math.hypot(x-MOON[0], y-MOON[1]) < 30: continue
    ln = 9 + r() * 16; pts = [(x, y)]
    for _ in range(3):
        vx, vy = field(x, y); x += vx * ln / 3; y += vy * ln / 3; pts.append((x, y))
    col = pick(["#8fa8bc","#a9bcc8","#c2cfd0","#7490c2"]) if (y > 150 and x > 190) \
        else pick(["#2c4a96","#385cae","#4668b4","#5d7cb4","#7490c2"])
    t2.append(P(pts, col, 1.7 + r() * 1.5, 0.7 + r() * 0.3))

# ---- swirls: multiple phase-offset Archimedean spiral arms, broken into strokes ----
SKY_L = ["#7490c2","#8fa8cc","#93aacd","#a9bcd6","#c8d4e4"]
SKY_D = ["#2c4a96","#385cae","#4668b4"]
for cx, cy, st, rad in SWIRLS:
    # soft mass, irregular (no disc edge): overlapping offset ellipses low opacity
    for k in range(5):
        t2.append(f'<ellipse cx="{cx+(r()-.5)*rad:.0f}" cy="{cy+(r()-.5)*rad*0.7:.0f}" '
                  f'rx="{rad*(0.75+r()*0.4):.0f}" ry="{rad*(0.55+r()*0.3):.0f}" '
                  f'fill="#2a4484" opacity="0.35"/>')
    arms = 7 if rad > 40 else 5
    turns = 2.6 if rad > 40 else 2.2
    for arm in range(arms):
        phase = arm * 2 * math.pi / arms + r() * 0.6
        # walk the spiral, emit broken stroke segments with gaps
        a = phase; seg = []
        a_end = phase + turns * 2 * math.pi
        while a < a_end:
            t = (a - phase) / (turns * 2 * math.pi)
            rr = 2.5 + (rad * 1.12 - 2.5) * t ** 0.92
            rr *= 1 + 0.07 * math.sin(a * 2.3 + arm * 1.7)
            seg.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9))
            a += 0.16
            if len(seg) >= 11 and r() < 0.38:  # break: gap in the arm
                col = pick(SKY_L[1:]) if t < 0.75 else pick(SKY_L[:3] + SKY_D)
                t2.append(P(seg, col, 2.6 - 1.1 * t + r() * 0.7))
                seg = []; a += 0.10 + r() * 0.22
        if len(seg) > 2:
            t2.append(P(seg, pick(SKY_L[:3]), 1.6 + r() * 0.6))
    # centre knot: tight filled spiral, not empty
    pts = []
    for k in range(46):
        a = k * 0.42; rr = 0.6 + k * 0.19
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9))
    t2.append(P(pts, "#a9bcd6", 2.0))
    t2.append(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="#c8d4e4"/>')

# ---- stars & moon: broken tangent arcs only, no discs, no radials ----
def halo(cx, cy, rad, cols, n_arcs):
    out = []
    for j in range(n_arcs):
        rr = rad * (1.12 + 0.55 * j / max(1, n_arcs - 1)) * (0.92 + r() * 0.16)
        a0 = r() * 6.28; sweep = 0.7 + r() * 1.2
        pts = [(cx + rr * (1 + 0.08 * math.sin(a * 3 + j)) * math.cos(a),
                cy + rr * (1 + 0.08 * math.sin(a * 3 + j)) * math.sin(a))
               for a in [a0 + sweep * k / 8 for k in range(9)]]
        out.append(P(pts, pick(cols), 1.5 + r() * 0.9, 0.55 + r() * 0.4))
    return "".join(out)

for x, y, rad in STARS:
    t2.append(halo(x, y, rad, ["#b9c48a","#cfd09a","#a9b87e","#d8dcb0"], 7))
    t2.append(f'<circle cx="{x}" cy="{y}" r="{rad*0.62:.1f}" fill="#e8c832"/>')
    t2.append(f'<circle cx="{x}" cy="{y}" r="{rad*0.34:.1f}" fill="#f4e27a"/>')
mx, my, mrad = MOON
t2.append(halo(mx, my, mrad*0.92, ["#cfd09a","#e0d9a8","#b9c48a","#e6e2bc"], 12))
t2.append(f'<path d="M{mx+12} {my-21} A{mrad} {mrad} 0 1 0 {mx+12} {my+21} '
          f'A{mrad*0.85:.0f} {mrad*0.85:.0f} 0 1 1 {mx+12} {my-21} Z" fill="#eac33a"/>')
# crescent inner shading arcs
for j in range(3):
    rr = mrad * (0.55 + j * 0.16)
    pts = [(mx - 4 + rr * math.cos(a), my + rr * math.sin(a))
           for a in [2.2 + 1.9 * k / 8 for k in range(9)]]
    t2.append(P(pts, "#d8a82e", 1.8, 0.8))

# ---- hills: arcs following the slope, offset contour bands ----
t2.append(f'<path d="{HILL}" fill="#2c3f74"/>')
t2.append('<path d="M300 196 C330 178 360 166 380 162 L380 214 C350 216 322 208 300 196 Z" fill="#1e2a4e"/>')
for band in range(7):
    off = 3 + band * 6.5
    x = 96 + r() * 30
    while x < 372:
        ln = 16 + r() * 22
        pts = []
        for k in range(5):
            xx = x + ln * k / 4
            pts.append((xx, hill_y(xx) + off - (xx - x) * 0.38 + math.sin(xx / 38 + band) * 2.2))
        if pts[0][1] < 246:
            t2.append(P(pts, pick(["#3d5c9c","#4d6c9e","#5d7cb4","#304a8a","#6d8cc0"]),
                        1.7 + r() * 1.1, 0.85))
        x += ln + 4 + r() * 9

# ---- village: irregular houses, overlapping tree masses, few windows ----
# tree canopy masses first (behind + between houses)
for _ in range(60):
    x = 108 + r() * 268; y = 224 + r() * 34; rr = 5 + r() * 8
    a0 = math.pi + r() * 0.8
    pts = [(x + rr * math.cos(a), y + rr * 0.72 * math.sin(a))
           for a in [a0 + (2.0 + r()) * k / 7 for k in range(8)]]
    t2.append(P(pts, pick(["#38506a","#425e58","#4d6c5e","#2e4468","#546a5e"]), 2.1 + r() * 1.1))
houses = [(146,254,30,15),(180,248,20,17),(204,256,24,13),(232,250,34,16),
          (270,246,22,14),(296,254,30,17),(330,248,24,15),(356,254,26,14),
          (128,268,26,16),(158,274,36,18),(198,278,28,16),(230,274,38,19),
          (272,278,30,17),(306,274,34,18),(344,272,32,19)]
wall = ["#2a3358","#323c62","#262f52","#39466e","#2e3a5e"]
roof = ["#1d2748","#232f54","#1a2342","#2c3860"]
for x, y, w, h in houses:
    y += (r()-0.5)*7; x += (r()-0.5)*6
    skew = (r() - 0.5) * 5; peak = x + w * (0.35 + r() * 0.3); rh = 6 + r() * 6
    t2.append(f'<polygon points="{x+skew:.0f},{y} {x+w+skew:.0f},{y} {x+w},{y+h} {x},{y+h}" fill="{pick(wall)}"/>')
    t2.append(f'<polygon points="{x-3+skew:.0f},{y+1} {peak:.0f},{y-rh:.0f} {x+w+3+skew:.0f},{y+1} '
              f'{x+w-2:.0f},{y+3} {x+2:.0f},{y+3}" fill="{pick(roof)}"/>')
    # roof slope strokes following each pitch
    for k in range(2):
        t2.append(P([(x + 2 + k * 4, y), (peak, y - rh + 1 + k * 2)], pick(["#46537c","#54648e"]), 1.3, 0.8))
        t2.append(P([(peak, y - rh + 1 + k * 2), (x + w - 2 - k * 4, y)], pick(["#39466e","#46537c"]), 1.3, 0.8))
    if r() < 0.75:
        t2.append(f'<rect x="{x+3+r()*(w-9):.0f}" y="{y+4+r()*4:.0f}" width="3" height="4" fill="#e8c832"/>')
# church
t2.append('<polygon points="206,252 216,236 226,252" fill="#39466e"/>')
t2.append('<rect x="207" y="252" width="18" height="16" fill="#46537c"/>')
t2.append('<polygon points="213,240 216,192 219,240" fill="#2c3860"/>')
t2.append('<rect x="214" y="252" width="4" height="7" fill="#e8c832"/>')
# foreground shrubs overlapping house bases
for _ in range(52):
    x = 106 + r() * 272; y = 264 + r() * 34; rr = 4 + r() * 6
    a0 = math.pi + r() * 0.7
    pts = [(x + rr * math.cos(a), y + rr * 0.7 * math.sin(a))
           for a in [a0 + (1.9 + r()) * k / 7 for k in range(8)]]
    t2.append(P(pts, pick(["#2e4468","#38506a","#425e58","#4d6c5e"]), 1.8 + r()))

# ---- cypress: flame S-curves, tapering, branching ----
t2.append(f'<path d="{CYPRESS}" fill="#14201c"/>')
flames = []
for i in range(58):
    x0 = 38 + r() * 128
    top = 34 + abs(x0 - 72) * 1.15 + r() * 46
    if x0 > 118: top = 168 + r() * 60
    amp = 3 + r() * 6; ph = r() * 6.28; drift = (72 - x0) * 0.16
    pts = []; yy = 300.0
    while yy > top:
        t = (300 - yy) / max(1, 300 - top)
        pts.append((x0 + drift * t + math.sin(yy / 21 + ph) * amp * (1 - t * 0.55), yy))
        yy -= 13 + r() * 7
    pts.append((x0 + drift + math.sin(top / 21 + ph) * amp * 0.45, top))
    flames.append(P(pts, pick(["#22382a","#2c4636","#38543e","#18281f","#43543a","#54482a"]),
                    1.7 + r() * 1.5, 0.65 + r() * 0.35))
t2.append(f'<defs><clipPath id="cyp2"><path d="{CYPRESS}"/></clipPath></defs>'
          f'<g clip-path="url(#cyp2)">{"".join(flames)}</g>')

open(f"{OUT}/tier2.svg", "w").write(svg("".join(t2)))
print("tier2 written", os.path.getsize(f"{OUT}/tier2.svg"))
