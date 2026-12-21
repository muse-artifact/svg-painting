#!/usr/bin/env python3
"""Sunflowers (Van Gogh) redraw, guide 18.0.0, revised after review.
Fixed-seed, static SVG out. Tier1 dense overlapping flower masses;
drooping heads hang in their measured directions; wide slightly
tilted vase, diagonal blue signature, no white highlight ellipse;
tier3 strokes zoned by form (seed-head arcs, petal-direction strokes,
hanging droop strokes, horizontal wall/table, vase contour bands)."""
import math, os
W,H=380,483
OUT=os.path.dirname(os.path.abspath(__file__))
_s=[20261222]
def rnd():
    _s[0]=(_s[0]*16807)%2147483647
    return (_s[0]-1)/2147483646
def rr(a,b): return a+rnd()*(b-a)
def pick(seq): return seq[int(rnd()*len(seq))%len(seq)]

BG="#e9dc96"; BG2="#e0cf80"; TABLE="#c2a01c"; TABLE2="#a8890c"
VASE="#d8a13a"; VASE_D="#c98f2a"; VASE_LO="#e9dcb4"; BLUE="#1f6f9f"
SEED=["#a8741a","#96650f","#b9821f","#8a5c0d","#7d5410"]
PETAL=["#e3b81e","#d9a916","#ecc93a","#c9970f","#e8c832"]
PALE=["#e8d06a","#dfc04e","#d9b83a"]
ORANGE="#c96a12"; DARK="#4a2f0d"; GREEN=["#4a7d2a","#2e6b3e","#6a9a34","#1f5c46"]

# kind: seed / open / orange / droop(dir deg where petals hang) / bud
# cx,cy,rx,ry,kind,dir
FLOWERS=[
 (215,55,54,52,"seed",0),        # top seed head
 (140,90,52,48,"seed",0),        # upper-left seed
 (165,148,48,45,"seed",0),       # mid seed
 (56,140,36,38,"open",-15),      # left open, dark centre
 (218,168,27,27,"orange",0),     # centre orange
 (272,138,40,56,"droop",95),     # right pale droop, petals hang down
 (340,150,38,36,"seed",0),       # far-right seed
 (96,228,54,36,"droop",160),     # left droop, petals sweep left/down
 (296,236,42,42,"open",10),      # right open
 (176,276,56,54,"seed",0),       # lower seed mass left
 (238,260,54,50,"seed",0),       # lower seed mass right
 (180,320,48,38,"seed",0),       # seed head over vase mouth
 (260,342,48,30,"droop",45),     # bottom-right droop over vase
 (70,348,24,30,"bud",110),       # left thin green bud, hanging
 (346,198,14,16,"bud",80),       # small bud under far-right seed
]
# filler petal/leaf masses so tier1 bouquet reads dense, no wall gaps
FILLERS=[(105,120,34,30),(200,120,36,34),(245,205,34,30),(140,200,36,30),
         (215,300,40,34),(120,290,30,34),(320,290,30,28),(85,175,30,28)]
STEMS=[(215,105,205,335),(150,185,185,335),(218,195,200,338),(300,190,238,340),
       (90,175,168,330),(120,255,172,335),(262,300,232,340)]

def scallop(cx,cy,rx,ry,n=20,amp=0.07,rot=0):
    pts=[]
    for i in range(n*2):
        a=math.pi*i/n+math.radians(rot)
        f=1+(amp if i%2==0 else -amp)*rr(0.6,1.3)
        pts.append((cx+rx*f*math.cos(a),cy+ry*f*math.sin(a)))
    d=f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1,len(pts)+1):
        p=pts[i%len(pts)]; q=pts[(i-1)%len(pts)]
        mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2
        d+=f" Q{q[0]:.1f} {q[1]:.1f} {mx:.1f} {my:.1f}"
    return d+" Z"

def petal_shape(cx,cy,ang,L,bw):
    # curled broken petal: bends sideways, tip hooks, one edge torn shorter
    curl=rr(-0.55,0.55)
    px,py=-math.sin(ang),math.cos(ang)
    tip=(cx+L*math.cos(ang)+px*L*curl*0.45,cy+L*math.sin(ang)+py*L*curl*0.45)
    b1=(cx+px*bw*0.35,cy+py*bw*0.35); b2=(cx-px*bw*0.35,cy-py*bw*0.35)
    m1=(cx+(tip[0]-cx)*0.4+px*bw*1.15,cy+(tip[1]-cy)*0.4+py*bw*1.15)
    m2=(cx+(tip[0]-cx)*0.55-px*bw*0.7,cy+(tip[1]-cy)*0.55-py*bw*0.7)
    t1=(tip[0]+px*bw*0.3,cy+(tip[1]-cy)+py*bw*0.3)
    notch=(tip[0]-math.cos(ang)*bw*0.9+px*bw*0.1,tip[1]-math.sin(ang)*bw*0.9+py*bw*0.1)
    return (f"M{b1[0]:.1f} {b1[1]:.1f} Q{m1[0]:.1f} {m1[1]:.1f} {tip[0]:.1f} {tip[1]:.1f} "
            f"L{notch[0]:.1f} {notch[1]:.1f} Q{m2[0]:.1f} {m2[1]:.1f} {b2[0]:.1f} {b2[1]:.1f} Z")

def petals(cx,cy,rx,ry,n,dir_deg,bias=0.0,length=1.3,colors=PETAL):
    """Petals around head; bias>0 concentrates/lengthens toward dir_deg (droop)."""
    out=[]; d0=math.radians(dir_deg)
    for i in range(n):
        a=2*math.pi*i/n+rr(-0.28,0.28)     # irregular spacing, gaps show
        if rnd()<0.14: continue             # missing petals: breathing gaps
        w=0.5+0.5*math.cos(a-d0)
        L=(rx*abs(math.cos(a))+ry*abs(math.sin(a)))*length*(1-bias+2*bias*w)*rr(0.55,1.05)
        if bias and w<0.18 and rnd()<0.6:
            L*=0.4
        out.append(f'<path d="{petal_shape(cx,cy,a,L,rx*0.34)}" fill="{pick(colors)}"/>')
    return "".join(out)

def leaves(cx,cy,n,dir_deg,ln=34,thin=False):
    out=[]
    for _ in range(n):
        a=math.radians(dir_deg)+rr(-1.0,1.0)
        L=ln*rr(0.65,1.25)
        out.append(f'<path d="{petal_shape(cx,cy,a,L,3.2 if thin else 5.5)}" fill="{pick(GREEN)}"/>')
    return "".join(out)

VASE_PATH=("M140 348 Q142 332 162 327 Q190 321 214 327 Q236 331 239 348 "
           "Q244 384 236 416 Q228 448 206 457 L170 457 Q148 452 140 422 "
           "Q134 388 140 348 Z")
def vase(detail=False):
    # wide, slightly tilted: left wall near-vertical, right wall slants in,
    # flat-ish base offset left; ochre upper, cream lower, blue dividing line
    s=f'<path d="{VASE_PATH}" fill="{VASE}"/>'
    s+=f'<path d="M120 388 Q188 402 256 384 L256 470 L120 470 Z" fill="{VASE_LO}" clip-path="url(#vclip)"/>'
    s+=f'<path d="M136 390 Q188 402 241 386" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
    s+=f'<path d="M150 330 Q188 342 226 331 Q212 350 187 352 Q160 350 150 330 Z" fill="{VASE_D}" opacity="0.45"/>'
    s+=f'<path d="M144 350 Q140 400 152 444" fill="none" stroke="{VASE_D}" stroke-width="6" opacity="0.5"/>'
    if detail:
        # signature: diagonal blue strokes on left of vase, sloping down-right
        # along the belly curve ("Vincent" as stroke approximation)
        s+=(f'<g transform="translate(134 356) rotate(30) scale(0.95)" fill="none" stroke="{BLUE}" '
            f'stroke-width="2.6" stroke-linecap="round">'
            f'<path d="M0-3 l3 11 l5-12 M11-1 l1 8 M11-5 l0 1 M15 3 q2-5 5-4 q1 4 1 8 '
            f'M24 2 q-4 0-4 4 q1 3 5 2 M32 3 q2-5 5-4 q1 4 1 8 M42-2 l1 9 q4 1 6-3 '
            f'M52-6 l1 12 M48 0 l8-1"/></g>')
        s+=f'<path d="M140 418 Q146 440 158 450" fill="none" stroke="{BLUE}" stroke-width="2"/>'
    return s

def flower(f,tier):
    cx,cy,rx,ry,kind,dirg=f
    if kind=="seed":
        s=petals(cx,cy,rx*0.82,ry*0.82,15,dirg,0.15,0.95,SEED[2:]+PETAL[3:])
        s+=f'<path d="{scallop(cx,cy,rx*0.9,ry*0.9,30,0.045,dirg)}" fill="{SEED[0]}" stroke="#6e4a0a" stroke-width="2.5"/>'
        if tier>=2:
            s+=f'<ellipse cx="{cx-rx*0.14:.0f}" cy="{cy+ry*0.1:.0f}" rx="{rx*0.26:.0f}" ry="{ry*0.22:.0f}" fill="#7d7a2e" opacity="0.85"/>'
            for _ in range(30):
                a=rr(0,6.28); d=math.sqrt(rnd())*0.88
                s+=f'<circle cx="{cx+rx*d*math.cos(a):.1f}" cy="{cy+ry*d*math.sin(a):.1f}" r="{rr(1.2,2.8):.1f}" fill="{pick(SEED[1:]+[DARK])}"/>'
        return s
    if kind=="orange":
        s=petals(cx,cy,rx,ry,15,dirg,0.1,1.45,PALE+PETAL)
        s+=leaves(cx,cy+ry*0.75,7,90,26,thin=True)
        s+=f'<circle cx="{cx}" cy="{cy}" r="{rx*0.78:.0f}" fill="{ORANGE}"/>'
        if tier>=2:
            s+=f'<circle cx="{cx+2}" cy="{cy}" r="{rx*0.36:.0f}" fill="none" stroke="{DARK}" stroke-width="3"/><circle cx="{cx-2}" cy="{cy-2}" r="3.5" fill="{DARK}"/>'
        return s
    if kind=="open":
        s=petals(cx,cy,rx,ry,15 if tier>=2 else 11,dirg,0.25,1.12)
        s+=leaves(cx,cy,6,dirg+130,30,thin=True)
        s+=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*0.56:.0f}" ry="{ry*0.56:.0f}" fill="#9c5a14"/>'
        if tier>=2:
            s+=f'<ellipse cx="{cx+3}" cy="{cy+2}" rx="{rx*0.36:.0f}" ry="{ry*0.38:.0f}" fill="{DARK}"/>'
            for _ in range(12):
                s+=f'<circle cx="{cx+rr(-rx*0.32,rx*0.32):.1f}" cy="{cy+rr(-ry*0.32,ry*0.32):.1f}" r="1.9" fill="#7a4a1a"/>'
        return s
    if kind=="droop":
        cols=PALE+PETAL if cx>240 and cy<200 else PETAL
        # petals only fan toward hanging direction, none radiating back
        s=""
        for i in range(16 if tier>=2 else 11):
            a=math.radians(dirg)+rr(-1.25,1.25)
            L=(rx*abs(math.cos(a))+ry*abs(math.sin(a)))*rr(0.75,1.25)
            s+=f'<path d="{petal_shape(cx,cy,a,L,rx*0.3)}" fill="{pick(cols)}"/>'
        s+=leaves(cx,cy,7,dirg-170,30,thin=True)   # green sepals at back of head
        ox,oy=cx+rx*0.22*math.cos(math.radians(dirg)),cy+ry*0.22*math.sin(math.radians(dirg))
        s+=f'<ellipse cx="{ox:.0f}" cy="{oy:.0f}" rx="{rx*0.44:.0f}" ry="{ry*0.4:.0f}" fill="#a8741a" transform="rotate({dirg} {ox:.0f} {oy:.0f})"/>'
        if tier>=2:
            for _ in range(10):
                s+=f'<circle cx="{cx+rr(-rx*0.3,rx*0.3):.1f}" cy="{cy+rr(-ry*0.28,ry*0.28):.1f}" r="2" fill="{pick([DARK,SEED[3]])}"/>'
        return s
    if kind=="bud":
        # thin hanging bud: narrow green sepals drooping down, small head
        s=leaves(cx,cy-6,15 if tier>=2 else 10,dirg,40,thin=True)
        s+=f'<ellipse cx="{cx}" cy="{cy+8}" rx="8" ry="13" fill="#8a9a3a" transform="rotate(18 {cx} {cy+8})"/>'
        s+=leaves(cx,cy+14,7,dirg+25,26,thin=True)
        return s
    return ""

def base(tier):
    s=f'<rect width="{W}" height="{H}" fill="{BG}"/>'
    s+=f'<rect y="386" width="{W}" height="{H-386}" fill="{TABLE}"/>'
    s+=f'<path d="M0 388 L{W} 384" stroke="{BLUE}" stroke-width="3"/>'
    # no under-mass: wall gaps between heads keep bouquet airy, per-head
    # boundaries stay readable
    for (x1,y1,x2,y2) in STEMS:
        s+=f'<path d="M{x1} {y1} Q{(x1+x2)/2+8} {(y1+y2)/2} {x2} {y2}" fill="none" stroke="{GREEN[1]}" stroke-width="6" stroke-linecap="round"/>'
    # thin curved stem to the hanging left bud
    s+=f'<path d="M108 282 Q92 312 76 330" fill="none" stroke="{GREEN[1]}" stroke-width="4" stroke-linecap="round"/>'
    for (cx,cy,rx,ry) in FILLERS:
        s+=petals(cx,cy,rx,ry,11,90,0.3,1.05,PETAL[1:]+SEED[2:])
    s+=leaves(118,300,5,150,42)+leaves(255,318,5,15,38)
    s+=vase(tier>=2)
    order=[0,1,5,6,3,2,4,7,8,14,10,9,11,12,13]
    for i in order:
        s+=flower(FLOWERS[i],tier)
    return s

def strokes():
    """Tier3 impasto zoned by form, clipped per region."""
    defs=[]; groups=[]
    def clip(cid,shape): defs.append(f'<clipPath id="{cid}">{shape}</clipPath>')
    def stroke(x,y,ang,ln,wid,col,op=0.85):
        x2,y2=x+ln*math.cos(ang),y+ln*math.sin(ang)
        mx,my=(x+x2)/2+rr(-1.5,1.5),(y+y2)/2+rr(-1.5,1.5)
        return (f'<path d="M{x:.1f} {y:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}" fill="none" '
                f'stroke="{col}" stroke-width="{wid:.1f}" stroke-linecap="round" opacity="{op}"/>')
    # wall: short horizontal; table: longer horizontal, denser
    clip("bg",f'<rect width="{W}" height="386"/>')
    clip("tb",f'<rect y="386" width="{W}" height="{H-386}"/>')
    groups.append('<g clip-path="url(#bg)">'+"".join(
        stroke(rr(0,W),rr(0,386),rr(-0.18,0.18),rr(7,16),rr(2.2,3.6),
               pick([BG,BG2,"#eee0a0","#e6d68e"]),0.5) for _ in range(800))+"</g>")
    groups.append('<g clip-path="url(#tb)">'+"".join(
        stroke(rr(0,W),rr(386,H),rr(-0.1,0.1),rr(14,30),rr(3,5),
               pick([TABLE,TABLE2,"#cdb02a","#b3920f"]),0.75) for _ in range(320))+"</g>")
    for idx,f in enumerate(FLOWERS):
        cx,cy,rx,ry,kind,dirg=f
        R=1.3 if kind in("open","orange","droop") else 1.05
        clip(f"f{idx}",f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*R:.0f}" ry="{ry*R:.0f}"/>')
        g=[]; n=int(rx*ry/4.6)
        for _ in range(n):
            a=rr(0,6.28); d=math.sqrt(rnd())*R
            x,y=cx+rx*d*math.cos(a),cy+ry*d*math.sin(a)
            if kind=="seed":
                # concentric-arc tangent strokes + speckle, not radial
                if rnd()<0.72:
                    ang=a+math.pi/2+rr(-0.35,0.35) if rnd()<0.55 else a+rr(-0.5,0.5)
                    g.append(stroke(x,y,ang,rr(3.5,7),rr(1.8,3),
                                    pick(SEED+["#6e4a0a","#c9970f"]),0.72))
                else:
                    g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr(1.1,2.4):.1f}" fill="{pick(SEED[1:]+[DARK])}" opacity="0.8"/>')
            elif kind=="droop":
                # strokes hang toward droop direction, longer on that side
                w=0.5+0.5*math.cos(a-math.radians(dirg))
                g.append(stroke(x,y,math.radians(dirg)+rr(-0.5,0.5),rr(6,10)+7*w,
                                rr(2,3.2),pick(PETAL+PALE+["#a8741a"]),0.8))
            elif kind=="bud":
                g.append(stroke(x,y,math.radians(dirg)+rr(-0.6,0.6),rr(6,13),
                                rr(1.6,2.6),pick(GREEN+["#8a9a3a"]),0.85))
            else:
                # petal ring: along petal direction; centre: short arcs
                if d>0.55:
                    cols=PALE+PETAL if kind=="orange" else PETAL+["#d9a916"]
                    g.append(stroke(x,y,a+rr(-0.25,0.25),rr(7,13),rr(2,3.2),pick(cols),0.8))
                else:
                    g.append(stroke(x,y,a+math.pi/2+rr(-0.4,0.4),rr(3.5,7),rr(1.8,2.8),
                                    pick(["#9c5a14",DARK,ORANGE]),0.8))
        groups.append(f'<g clip-path="url(#f{idx})">{"".join(g)}</g>')
    # vase: curved bands following belly contour
    clip("vase",f'<path d="{VASE_PATH}"/>')
    g=[]
    for _ in range(340):
        y=rr(318,458); t=(y-318)/140
        half=56-20*abs(t-0.35)
        x=187+rr(-half,half)
        col=pick([VASE,VASE_D,"#e8b44e"]) if y<392 else pick([VASE_LO,"#dcc894","#f0e4bc"])
        g.append(stroke(x,y,rr(-0.22,0.22)+(x-187)*0.0016,rr(8,17),rr(2.2,3.6),col,0.7))
    groups.append('<g clip-path="url(#vase)">'+"".join(g)+"</g>")
    return f"<defs>{''.join(defs)}</defs>"+"".join(groups)

def centers():
    out=""
    for f in FLOWERS:
        cx,cy,rx,ry,kind,dirg=f
        if kind=="orange":
            out+=f'<circle cx="{cx}" cy="{cy}" r="{rx*0.72:.0f}" fill="{ORANGE}"/><circle cx="{cx+2}" cy="{cy}" r="{rx*0.34:.0f}" fill="none" stroke="{DARK}" stroke-width="3"/>'
        elif kind=="open":
            out+=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*0.52:.0f}" ry="{ry*0.52:.0f}" fill="#9c5a14"/><ellipse cx="{cx+3}" cy="{cy+2}" rx="{rx*0.33:.0f}" ry="{ry*0.35:.0f}" fill="{DARK}"/>'
        elif kind=="seed":
            out+=f'<ellipse cx="{cx-rx*0.14:.0f}" cy="{cy+ry*0.1:.0f}" rx="{rx*0.23:.0f}" ry="{ry*0.19:.0f}" fill="#7d7a2e" opacity="0.8"/>'
    return out

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs><clipPath id="vclip"><path d="{VASE_PATH}"/></clipPath></defs>{body}</svg>\n')

def skeleton():
    paths=[
     ("bouquet-envelope","M215 8 Q300 25 325 95 Q378 115 372 185 Q350 255 312 280 Q345 330 322 368 Q255 390 205 345 Q145 385 92 355 Q38 382 40 318 Q18 255 52 212 Q4 188 16 125 Q42 75 92 65 Q118 22 178 28 Q198 8 215 8 Z"),
     ("vase-envelope","M112 356 Q108 322 145 318 L228 318 Q260 326 262 356 Q258 405 238 436 Q205 458 158 456 Q124 448 116 410 Q110 385 112 356 Z"),
     ("table-line","M0 388 L380 384"),
     ("top-seed-head","M162 55 Q215 2 268 55 Q268 108 215 108 Q162 108 162 55 Z"),
     ("lower-seed-mass","M122 276 Q180 212 252 228 Q302 252 290 312 Q240 350 175 338 Q120 330 122 276 Z"),
     ("left-open-flower","M14 140 Q56 96 98 140 Q98 186 56 186 Q14 186 14 140 Z"),
     ("centre-orange","M188 168 Q218 138 248 168 Q248 198 218 198 Q188 198 188 168 Z"),
     ("right-droop-mass","M232 92 Q292 72 312 140 Q306 208 264 200 Q232 155 232 92 Z"),
     ("stem-bundle","M202 338 Q198 265 214 200"),
     ("bottom-right-droop","M232 344 Q282 312 330 340 Q326 374 278 378 Q238 372 232 344 Z"),
    ]
    body=f'<rect width="{W}" height="{H}" fill="{BG}"/>'
    for pid,d in paths:
        body+=f'<path id="{pid}" d="{d}" fill="none" stroke="#8a5c0d" stroke-width="2.5"/>'
    return svg(body)

def main():
    _s[0]=20261222
    open(os.path.join(OUT,"skeleton.svg"),"w").write(skeleton())
    _s[0]=20261222
    open(os.path.join(OUT,"tier1.svg"),"w").write(svg(base(1)))
    _s[0]=20261222
    open(os.path.join(OUT,"tier2.svg"),"w").write(svg(base(2)))
    _s[0]=20261222
    open(os.path.join(OUT,"tier3.svg"),"w").write(svg(base(2)+strokes()+centers()+vase(True)))
    print("done")
if __name__=="__main__":
    main()
