#!/usr/bin/env python3
"""Last Supper tiers generator (guide 18.0.0 trial). Fixed seed, static SVG out."""
import math, os
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 380, 207

class RNG:
    def __init__(self, s=20261221): self.s = s
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

def pts(p): return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)
def poly(p, fill, op=1): return f'<polygon points="{pts(p)}" fill="{fill}" opacity="{op}"/>'
def path(d, fill="none", stroke="none", sw=1, op=1, cap="round"):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" opacity="{op}"/>'
def ell(cx, cy, rx, ry, fill, rot=0, op=1):
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" opacity="{op}"{t}/>'
def line(p, stroke, sw, op=1):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in p)
    return path(d, stroke=stroke, sw=sw, op=op)

# ---- architecture (skeleton coordinates) ----
def architecture(tier):
    e = []
    e.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#8a7d6d"/>')
    # outer frame / cornice
    e.append(poly([(0,0),(380,0),(380,14),(0,14)], "#a99a86"))
    e.append(poly([(0,14),(380,14),(366,20),(14,20)], "#7d6f5e"))
    # ceiling
    e.append(poly([(14,20),(366,20),(272,52),(108,52)], "#6b5d4e"))
    # side walls
    e.append(poly([(14,20),(108,52),(125,147),(33,147),(33,202),(14,202)], "#77685a"))
    e.append(poly([(366,20),(272,52),(255,147),(349,147),(349,202),(366,202)], "#b3a48f"))
    # back wall
    e.append(poly([(108,52),(272,52),(255,147),(125,147)], "#4a4038"))
    # tapestries left (perspective quads) and right
    tapL = [([(20,34),(52,44),(52,150),(20,168)], "#4a3428"),
            ([(66,58),(88,64),(88,128),(66,138)], "#54382a"),
            ([(97,72),(112,76),(112,122),(97,128)], "#4e362a"),
            ([(117,80),(126,83),(126,118),(117,121)], "#463026")]
    tapR = [([(360,34),(328,44),(328,150),(360,168)], "#513626"),
            ([(314,58),(292,64),(292,128),(314,138)], "#5a3d2a"),
            ([(283,72),(268,76),(268,122),(283,128)], "#52382a"),
            ([(263,80),(254,83),(254,118),(263,121)], "#4a3226")]
    for p, c in tapL + tapR: e.append(poly(p, c))
    # windows (3) with landscape
    for (x0, x1) in [(146,161),(172,208),(219,233)]:
        e.append(poly([(x0,92),(x1,92),(x1,125),(x0,125)], "#b9c4c6"))
        e.append(poly([(x0,112),(x0+(x1-x0)*.4,104),(x0+(x1-x0)*.7,110),(x1,106),(x1,125),(x0,125)], "#7d8b8d"))
    # floor + doorway arch
    e.append(poly([(14,171),(366,171),(366,207),(14,207)], "#6e5a45"))
    e.append(path("M143 207 L143 176 Q190 158 237 176 L237 207 Z", fill="#a08e76"))
    e.append(path("M150 207 L150 180 Q190 166 230 180 L230 207 Z", fill="#97836c"))
    if tier >= 2:
        # coffered ceiling grid in perspective
        for i in range(1, 6):
            t = i / 6
            x0 = 14 + (366-14) * t; x1 = 108 + (272-108) * t
            e.append(line([(x0,20),(x1,52)], "#4c4136", .8, .7))
        for j in range(1, 4):
            t = j / 4
            y = 20 + 32 * t; xl = 14 + 94 * t; xr = 366 - 94 * t
            e.append(line([(xl,y),(xr,y)], "#4c4136", .8, .7))
        # cornice beads
        for x in range(8, 380, 10):
            e.append(ell(x, 7, 2.6, 2.2, "#8d7d68"))
        # tapestry inner borders
        for p, c in tapL + tapR:
            cx = sum(q[0] for q in p)/4; cy = sum(q[1] for q in p)/4
            inner = [(cx+(q[0]-cx)*.82, cy+(q[1]-cy)*.9) for q in p]
            e.append(path("M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in inner)+" Z",
                          stroke="#6e4c34", sw=.7, op=.6))
    return e

# ---- figures: name, head(cx,cy,tilt), hair, skin, robeA, robeB, torso poly, arms[(points,sleeve)], hands[(x,y)] ----
SKIN = "#c9a184"; SKIN_D = "#a87f63"
FIGS = [
 ("Bartholomew",(61,104,24),"#6e4a30","#5d7290","#4d5c3e",
  [(38,147),(40,120),(52,108),(66,112),(72,128),(70,147)],
  [([(50,118),(42,134),(40,145)],"#5d7290"),([(66,120),(72,136),(76,144)],"#4d5c3e")],[(40,146),(77,145)]),
 ("JamesLess",(77,108,14),"#8a6a48","#c08a7d","#a97a6d",
  [(64,147),(66,122),(76,112),(88,116),(90,147)],
  [([(84,122),(92,132),(96,140)],"#c08a7d")],[(97,141)]),
 ("Andrew",(90,107,-6),"#9a8d7c","#b08a4e","#5d6b45",
  [(78,147),(80,120),(90,112),(102,118),(104,147)],
  [([(86,122),(82,132),(84,124)],"#b08a4e"),([(98,122),(102,132),(100,124)],"#b08a4e")],[(84,122),(100,122)]),
 ("Judas",(119,117,20),"#4c3a2c","#6d7d8c","#7a6a4e",
  [(104,147),(106,128),(116,120),(128,126),(130,147)],
  [([(112,132),(120,140),(128,143)],"#6d7d8c")],[(129,144)]),
 ("Peter",(132,112,26),"#8d8578","#7d8a99","#6b7a5c",
  [(116,140),(120,120),(132,114),(144,122),(146,142)],
  [([(140,124),(146,128),(150,130)],"#7d8a99")],[(151,130)]),
 ("John",(143,113,34),"#7a5a3e","#7d90a8","#c49a8d",
  [(128,147),(132,126),(143,118),(156,126),(164,140),(162,147)],
  [([(148,130),(154,140),(158,145)],"#c49a8d")],[(159,146)]),
 ("Jesus",(190,110,2),"#6e4c34","#b06a52","#5d7290",
  [(166,147),(172,124),(182,114),(198,114),(208,124),(214,147)],
  [([(176,126),(168,138),(164,145)],"#b06a52"),([(204,126),(212,138),(216,145)],"#5d7290")],[(163,146),(217,146)]),
 ("Thomas",(226,107,-20),"#5d4632","#a8935e","#8a7a52",
  [(214,140),(218,118),(228,112),(238,120),(240,142)],
  [([(222,122),(218,114),(217,108)],"#a8935e")],[(217,106)]),
 ("JamesGreat",(234,114,-10),"#6e5138","#b3a06a","#9a8a5c",
  [(220,147),(224,124),(234,117),(248,124),(252,147)],
  [([(228,128),(220,138),(216,144)],"#b3a06a"),([(244,128),(250,138),(254,143)],"#b3a06a")],[(215,145),(255,144)]),
 ("Philip",(247,105,-24),"#7a5a3c","#c08d6d","#a8765a",
  [(236,147),(240,118),(248,110),(260,116),(264,140),(262,147)],
  [([(246,122),(242,130),(246,134)],"#c08d6d"),([(256,122),(258,130),(252,134)],"#c08d6d")],[(247,135),(251,135)]),
 ("Matthew",(298,108,-22),"#8a5f3d","#6d87a3","#5d7290",
  [(280,147),(284,120),(296,112),(310,118),(314,147)],
  [([(288,124),(272,132),(256,138)],"#6d87a3"),([(306,126),(300,136),(294,140)],"#6d87a3")],[(254,139),(293,141)]),
 ("Thaddeus",(320,110,-14),"#8d8578","#b08d4e","#9a7a44",
  [(306,147),(308,122),(319,114),(332,120),(334,147)],
  [([(316,128),(312,136),(316,140)],"#b08d4e")],[(317,141)]),
 ("Simon",(340,111,-12),"#9a8d7c","#c4b49c","#a88d74",
  [(326,147),(328,120),(339,113),(352,120),(356,147)],
  [([(334,128),(326,136),(320,140)],"#c4b49c"),([(346,128),(342,138),(336,141)],"#c4b49c")],[(319,141),(335,142)]),
]
ORDER = [4,7,0,1,2,3,5,8,9,6,10,11,12]  # back row Peter, Thomas first; Jesus after right-center

def figure(f, tier):
    name,(hx,hy,tilt),hair,robeA,robeB,torso,arms,hands = f
    e = []
    e.append(poly(torso, robeA))
    # robe B sash / shadow side
    xs = [p[0] for p in torso]; cx = sum(xs)/len(xs)
    sash = [(cx-2,hy+8),(cx+10,hy+14),(cx+12,147),(cx-4,147)]
    e.append(poly(sash, robeB, .85))
    for pth, col in arms:
        e.append(line(pth, col, 5.2))
    for (x,y) in hands:
        e.append(ell(x,y,3.2,2.2,SKIN))
    # hair mass behind face
    e.append(ell(hx,hy-1,6.4,8.6,hair,tilt))
    e.append(ell(hx,hy+1,5.0,7.2,SKIN,tilt))
    if tier >= 2:
        # hair side locks, face shadow, fold lines
        e.append(line([(hx-5,hy-4),(hx-6,hy+6),(hx-4,hy+12)], hair, 2.6))
        e.append(line([(hx+5,hy-4),(hx+6,hy+6),(hx+4,hy+12)], hair, 2.6))
        e.append(ell(hx+2.6,hy+1.5,1.9,5.2,SKIN_D,tilt,.45))
        e.append(ell(hx-1.8,hy-.5,.55,.8,"#5d4632",tilt,.8))
        e.append(ell(hx+1.8,hy-.5,.55,.8,"#5d4632",tilt,.8))
        e.append(line([(hx-1.4,hy+4.2),(hx+1.4,hy+4.2)], "#8a5f4c", .7, .8))
        tx = [p[0] for p in torso]
        for fx in (min(tx)+6, cx, max(tx)-6):
            e.append(line([(fx,hy+16),(fx-2,132),(fx,146)], robeB, .9, .65))
    return e

def table(tier):
    e = []
    e.append(poly([(33,147),(349,147),(349,171),(33,171)], "#cfc8bd"))
    e.append(poly([(33,147),(349,147),(349,152),(33,152)], "#ddd6ca"))
    if tier >= 2:
        for x in range(45, 345, 22):
            e.append(line([(x,152),(x-2,170)], "#a89d8d", .8, .7))
        e.append(line([(33,163),(349,163)], "#b3a892", .7, .6))
        # plates, bread, cups
        for x in (70,105,140,190,232,268,305,332):
            e.append(ell(x,146,7,1.8,"#b9b2a4"))
            e.append(ell(x,145.4,5,1.3,"#d8d2c6"))
        for x in (58,92,124,176,204,248,282,318):
            e.append(ell(x,146.5,3.4,1.7,"#b98d5e"))
        for x in (82,158,222,292):
            e.append(poly([(x-2,142),(x+2,142),(x+1.4,146),(x-1.4,146)], "#9aa4a8"))
    return e

def base(tier):
    e = architecture(tier)
    for i in ORDER:
        e += figure(FIGS[i], tier)
    e += table(tier)
    # table legs / feet hints below cloth
    if tier >= 2:
        for x in (58,120,300,330):
            e.append(line([(x,171),(x-4,196)], "#5d4632", 3))
        e.append(ell(46,196,5,2.4,SKIN_D)); e.append(ell(322,194,5,2.4,SKIN_D))
    return e

# ---- tier3 fresco grain: low-contrast short strokes clipped by region ----
REGIONS = [  # (x0,y0,x1,y1, colors, count, angle_deg)
 (14,20,366,52,["#756552","#5f5142"],700,0),
 (14,20,125,147,["#82715f","#6a5a4c"],650,12),
 (255,20,366,147,["#c0b09a","#a08c74"],650,12),
 (108,52,272,147,["#574b40","#403830"],600,12),
 (20,34,126,150,["#5a4030","#3e2c22"],500,20),
 (254,34,360,150,["#614632","#453022"],500,20),
 (33,98,352,147,["#8a7a66","#6e5f4e"],900,25),
 (33,147,349,171,["#ddd6ca","#bfb6a8"],500,0),
 (14,171,366,207,["#7d6750","#5d4a38"],500,0),
]
def grain():
    r = RNG(); out = []
    for (x0,y0,x1,y1,cols,n,ang) in REGIONS:
        by = {}
        for _ in range(n):
            x = x0 + r()*(x1-x0); y = y0 + r()*(y1-y0)
            a = math.radians(ang + (r()-.5)*30); L = 1.8 + r()*2.6
            c = cols[int(r()*len(cols)) % len(cols)]
            by.setdefault(c, []).append(f"M{x:.1f} {y:.1f} L{x+L*math.cos(a):.1f} {y+L*math.sin(a):.1f}")
        for c, ds in by.items():
            out.append(path(" ".join(ds), stroke=c, sw=0.9, op=.20))
    return out

def svg(elems):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">\n' + "\n".join(elems) + "\n</svg>\n")

def subpaths(s):
    import re
    n = 0
    for d in re.findall(r'\bd="([^"]*)"', s): n += d.count("M")
    n += len(re.findall(r'<(polygon|ellipse|circle|rect|polyline)\b', s))
    return n

if __name__ == "__main__":
    for tier in (1,2,3):
        elems = base(2 if tier == 3 else tier)
        if tier == 3:
            elems = elems + grain()
        s = svg(elems)
        with open(os.path.join(OUT, f"tier{tier}.svg"), "w") as fh: fh.write(s)
        print(f"tier{tier}: subpaths={subpaths(s)} bytes={len(s)}")
