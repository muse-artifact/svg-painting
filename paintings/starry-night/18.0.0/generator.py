#!/usr/bin/env python3
"""Starry Night redraw per guide 18.0.0. Fixed-seed, static SVG output."""
import math, os
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 380, 301
s = 20261222
def r():
    global s
    s = (s * 16807) % 2147483647
    return (s - 1) / 2147483646
def pick(a): return a[min(len(a)-1, int(r()*len(a)))]

STARS = [(45,23,9),(90,50,10),(132,19,8),(188,33,11),(240,26,9),(263,65,9),
         (40,105,8),(15,133,7),(123,105,8),(98,171,16)]
MOON = (334,52,25)
SWIRLS = [(185,105,1.0,52),(262,140,0.8,27)]
CYPRESS = ("M72 18 C64 52 60 82 56 108 L48 88 C44 128 50 164 42 202 "
           "C32 238 26 268 28 301 L178 301 C174 270 162 246 148 226 "
           "C138 210 128 194 120 178 C115 204 108 224 99 242 "
           "C95 200 93 158 91 122 C89 84 83 44 72 18 Z")
HILL = "M0 228 C60 214 120 205 175 200 C230 195 280 188 325 178 C350 172 368 168 380 166 L380 301 L0 301 Z"
PALE = "M0 196 C70 182 140 172 205 164 C270 156 330 138 380 116 L380 168 C330 182 275 196 215 205 C145 215 70 224 0 232 Z"

def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs>{body}</svg>')

def star_shapes(scale=1.0, detail=False):
    out=[]
    for x,y,rad in STARS:
        out.append(f'<circle cx="{x}" cy="{y}" r="{rad*1.7*scale:.1f}" fill="#7d8f6a" opacity="0.35"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="{rad*1.15*scale:.1f}" fill="#c9bd6d"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="{rad*0.55*scale:.1f}" fill="#e8c832"/>')
        if detail:
            out.append(f'<circle cx="{x}" cy="{y}" r="{rad*0.28*scale:.1f}" fill="#f4e27a"/>')
    x,y,rad=MOON
    out.append(f'<circle cx="{x}" cy="{y}" r="{rad*1.55:.0f}" fill="#8a9a72" opacity="0.32"/>')
    out.append(f'<circle cx="{x}" cy="{y}" r="{rad*1.15:.0f}" fill="#d8cf8a"/>')
    # crescent: two-arc path
    out.append(f'<path d="M{x+12} {y-21} A{rad} {rad} 0 1 0 {x+12} {y+21} '
               f'A{rad*0.85:.0f} {rad*0.85:.0f} 0 1 1 {x+12} {y-21} Z" fill="#eac33a"/>')
    return "".join(out)

def village(detail=False):
    houses=[(150,252,26,14),(182,246,22,16),(228,250,30,15),(262,244,24,14),
            (292,252,28,16),(324,246,26,15),(160,272,34,18),(205,276,30,17),
            (245,272,36,19),(290,276,32,18),(330,270,34,20),(120,262,24,14)]
    out=[]
    for x,y,w,h in houses:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#2a3358"/>')
        out.append(f'<polygon points="{x-2},{y} {x+w/2:.0f},{y-8} {x+w+2},{y}" fill="#1d2748"/>')
        if detail:
            out.append(f'<rect x="{x+4}" y="{y+4}" width="3" height="4" fill="#e8c832"/>')
            if w>26: out.append(f'<rect x="{x+w-8}" y="{y+5}" width="3" height="4" fill="#d8b83a"/>')
    # church + spire
    out.append('<polygon points="206,252 216,236 226,252" fill="#39466e"/>')
    out.append('<rect x="207" y="252" width="18" height="16" fill="#46537c"/>')
    out.append('<polygon points="213,240 216,192 219,240" fill="#2c3860"/>')
    out.append('<rect x="214" y="252" width="4" height="7" fill="#e8c832"/>')
    return "".join(out)

def base_layers(detail=False):
    b=[f'<rect width="{W}" height="{H}" fill="#24356e"/>']
    b.append(f'<path d="{PALE}" fill="#5d7396"/>')
    # swirl masses
    for cx,cy,st,rad in SWIRLS:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="#2a4484"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{rad*0.62:.0f}" fill="#3a5a9c"/>')
    b.append(star_shapes(detail=detail))
    b.append(f'<path d="{HILL}" fill="#2c3f74"/>')
    b.append('<path d="M300 196 C330 178 360 166 380 162 L380 214 C350 216 322 208 300 196 Z" fill="#1e2a4e"/>')
    b.append(village(detail))
    b.append(f'<path d="{CYPRESS}" fill="#14201c"/>')
    if detail:
        b.append(f'<path d="{CYPRESS}" fill="none" stroke="#2c4034" stroke-width="3" transform="translate(3 0) scale(0.97 1)"/>')
    return "".join(b)

# ---------- skeleton ----------
skel_paths=[
 ("cypress-envelope", CYPRESS),
 ("main-swirl","M118 78 C150 48 205 44 238 72 C262 94 258 132 228 150 C200 166 162 158 148 132 C137 110 150 88 174 84"),
 ("small-swirl","M232 122 C252 108 282 112 292 132 C300 150 286 166 266 164 C250 162 242 146 252 134"),
 ("moon","M306 30 A28 28 0 1 0 362 74 A28 28 0 1 1 306 30"),
 ("pale-band","M0 196 C80 180 160 168 230 158 C290 150 340 132 380 114"),
 ("hill-line","M0 228 C70 212 140 202 205 196 C270 190 330 176 380 164"),
 ("village-top","M118 246 C180 238 260 236 380 242"),
 ("church-spire","M216 192 L216 252"),
 ("star-band","M20 40 C90 18 180 14 270 30"),
 ("cypress-flame","M118 182 C130 214 150 246 166 301"),
]
skel = svg(f'<rect width="{W}" height="{H}" fill="#ffffff"/>' + "".join(
    f'<path id="{i}" d="{d}" fill="none" stroke="#c0392b" stroke-width="2"/>' for i,d in skel_paths))
open(f"{OUT}/skeleton.svg","w").write(skel)

# ---------- tier1 ----------
open(f"{OUT}/tier1.svg","w").write(svg(base_layers()))

# ---------- tier2 ----------
def arc_strokes(cx,cy,rad,n,color,wdt,dash=""):
    out=[]
    for i in range(n):
        rr=rad*(0.35+0.65*i/max(1,n-1)); a0=r()*6.28; sweep=2.2+r()*2.5
        pts=[(cx+rr*math.cos(a0+sweep*k/6), cy+rr*math.sin(a0+sweep*k/6)*0.92) for k in range(7)]
        d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{wdt}" stroke-linecap="round" {dash}/>')
    return "".join(out)

t2=[base_layers(detail=True)]
for cx,cy,st,rad in SWIRLS:
    t2.append(arc_strokes(cx,cy,rad,9,"#8fa8cc",2.6))
    t2.append(arc_strokes(cx,cy,rad*0.7,7,"#c8d4e4",2.0))
for x,y,rad in STARS: t2.append(arc_strokes(x,y,rad*1.8,4,"#b9c48a",1.8))
t2.append(arc_strokes(MOON[0],MOON[1],MOON[2]*1.6,6,"#cfd09a",2.2))
# sky wave lines
for i in range(8):
    y=24+i*22; d=f"M0 {y} C90 {y-10} 190 {y+8} 380 {y-6}"
    t2.append(f'<path d="{d}" fill="none" stroke="#3d5a9c" stroke-width="2.4" stroke-dasharray="16 10" stroke-linecap="round"/>')
# cypress inner lines
for i in range(9):
    x=52+i*13
    t2.append(f'<path d="M{x} 296 C{x-6} 240 {x+8} 190 {x-2} {120+i*8}" fill="none" stroke="#33503e" stroke-width="2" stroke-linecap="round"/>')
# hill / village texture
for i in range(6):
    y=208+i*9; t2.append(f'<path d="M120 {y} C220 {y-8} 320 {y-4} 380 {y-10}" fill="none" stroke="#4a639e" stroke-width="2" stroke-dasharray="12 5"/>')
open(f"{OUT}/tier2.svg","w").write(svg("".join(t2)))

# ---------- tier3: flow field ----------
def field(x,y):
    vx,vy=1.0,0.35*math.sin(x/40+y/30)
    for cx,cy,st,rad in SWIRLS+[(sx,sy,0.35,sr*1.6) for sx,sy,sr in STARS]+[(MOON[0],MOON[1],0.4,34)]:
        dx,dy=x-cx,y-cy
        f=st*math.exp(-(dx*dx+dy*dy)/(2*rad*rad))
        vx+=-dy/rad*f*2.2; vy+=dx/rad*f*2.2
    n=math.hypot(vx,vy) or 1
    return vx/n,vy/n

SKY=["#1d2f66","#243a7c","#2c4a96","#385cae","#4a6fb8","#6d8cc0","#93aacd","#bccadb"]
PALE_C=["#7d95b4","#9db2c6","#c2cfd8","#dde3d2","#e8e6c4"]
YEL=["#c9a52e","#e0bc34","#eccd4e","#f2dd7e","#b9c48a"]

def stroke(pts,color,wdt):
    d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{wdt}" stroke-linecap="round"/>'

t3=[base_layers(detail=True)]
# sky flow strokes, clipped above hills by y limit function
def hill_y(x): return 228-0.17*x
for _ in range(3400):
    x,y=r()*W,r()*215
    if y>hill_y(x)+6: continue
    pts=[(x,y)]
    for _ in range(4):
        vx,vy=field(x,y); x+=vx*3.2; y+=vy*3.2; pts.append((x,y))
    near_star=min(math.hypot(x-sx,y-sy) for sx,sy,sr in STARS)
    near_moon=math.hypot(x-MOON[0],y-MOON[1])
    if near_star<15 or near_moon<33: c=pick(YEL+YEL+SKY[4:])
    elif y>155 and x>200: c=pick(PALE_C+SKY[4:])
    elif y>172: c=pick(PALE_C+SKY[3:])
    else: c=pick(SKY)
    t3.append(stroke(pts,c,round(1.6+r()*1.6,1)))
# hills strokes
for _ in range(700):
    x=110+r()*270; y=hill_y(x)+r()*34
    pts=[(x,y),(x+7,y-2.5),(x+14,y-4)]
    t3.append(stroke(pts,pick(["#263a70","#304a8a","#3d5c9c","#4d6c9e"]),round(1.5+r()*1.4,1)))
# village/tree strokes
for _ in range(480):
    x=110+r()*270; y=232+r()*66
    pts=[(x,y),(x+5,y-2),(x+10,y-1)]
    t3.append(stroke(pts,pick(["#1e2a52","#26365e","#2e4468","#38506a","#425e58"]),round(1.4+r()*1.3,1)))
# cypress vertical flame strokes (clip)
defs=f'<clipPath id="cyp"><path d="{CYPRESS}"/></clipPath>'
cyp=[]
for _ in range(1150):
    x=28+r()*150; y=36+r()*262
    pts=[(x,y),(x+2-r()*4,y-9),(x+3-r()*6,y-18)]
    cyp.append(stroke(pts,pick(["#101a16","#18281f","#22382a","#2e4a34","#3d5a3a","#54482a"]),round(1.5+r()*1.6,1)))
t3.append(f'<g clip-path="url(#cyp)">{"".join(cyp)}</g>')
t3.append(village(detail=True))  # fixed shapes on top
t3.append(star_shapes(detail=True))
open(f"{OUT}/tier3.svg","w").write(svg("".join(t3),defs))
print("done")
