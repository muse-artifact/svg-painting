#!/usr/bin/env python3
"""Cot The Storm v16: invisible granularity, joint-measured figures.
No gradients/opacity/blur. Flat bases + fine (w~1) high-coverage strokes,
colour close to local tone. Canvas 380x575.
Joints (measured): man shoulder(88,232) elbow(62,190) wrist(68,128)
 hip(150,318) knee(152,425) ankle(196,502); woman shoulder(218,222)
 elbow(236,196) wrist(182,154) hip(215,300) knee-ext(300,398) ankle-ext(348,402)
 knee-stand(228,440) ankle-stand(226,512). Shoulder line man tilts down-right,
woman shoulder line tilts down-left; hip lines oppose -> running twist.
"""
import math, os
W,H=380,575
OUT=os.path.dirname(os.path.abspath(__file__))
_seed=20261220
def rnd():
    global _seed; _seed=(_seed*16807)%2147483647; return (_seed-1)/2147483646
def hx(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def mix(a,b,t):
    a,b=hx(a),hx(b); return '#%02x%02x%02x'%tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
def shade(c,f):
    r,g,b=hx(c); return '#%02x%02x%02x'%tuple(max(0,min(255,round(v*f))) for v in (r,g,b))
def smooth(pts,close=True):
    # Catmull-Rom to bezier
    p=pts; n=len(p); d=f"M{p[0][0]:.1f} {p[0][1]:.1f} "
    rng=range(n) if close else range(n-1)
    for i in rng:
        p0=p[(i-1)%n]; p1=p[i%n]; p2=p[(i+1)%n]; p3=p[(i+2)%n]
        if not close:
            p0=p[max(0,i-1)]; p3=p[min(n-1,i+2)]
        c1=(p1[0]+(p2[0]-p0[0])/14,p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/14,p2[1]-(p3[1]-p1[1])/6)
        d+=f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} "
    return d+("Z" if close else "")
def path(pts,fill,extra=""): return f'<path d="{smooth(pts)}" fill="{fill}" {extra}/>'
def inpoly(x,y,pts):
    inside=False; n=len(pts); j=n-1
    for i in range(n):
        xi,yi=pts[i]; xj,yj=pts[j]
        if ((yi>y)!=(yj>y)) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: inside=not inside
        j=i
    return inside

# ---- shapes (measured silhouettes) ----
BG_TOP=[(0,0),(380,0),(380,300),(300,330),(200,300),(90,320),(0,290)]
GROUND=[(0,445),(60,425),(140,435),(240,405),(380,375),(380,575),(0,575)]
PATH_LIT=[(0,545),(90,505),(190,478),(300,482),(380,515),(380,575),(0,575)]
ROCK=[(0,285),(35,280),(60,320),(70,400),(55,480),(30,540),(0,560)]
BUSH=[(8,345),(30,315),(52,332),(72,308),(92,335),(108,365),(96,395),(112,425),(92,460),(98,488),(60,500),(35,478),(12,492),(4,440),(16,405),(2,375)]
# gold cloak: independent region, folds run from left knot to right billow
CLOAK=[(48,138),(58,118),(82,112),(112,104),(136,80),(150,56),(168,54),(184,78),(214,72),(248,82),(270,108),(278,148),(268,196),(248,236),(230,262),(216,240),(224,198),(208,158),(182,134),(142,126),(104,134),(72,146),(54,148)]
CLOAK_FLAP=[(215,272),(258,258),(300,268),(312,282),(282,296),(240,298),(218,290)]
CLOAK_LOW=[(100,262),(140,252),(165,275),(150,315),(115,322),(98,295)]
# man
M_ARM_UP=[(60,128),(71,125),(74,172),(80,222),(94,240),(84,250),(68,230),(58,178)]  # raised arm
M_HEAD=[(92,178),(100,158),(128,150),(150,160),(152,186),(140,208),(118,214),(98,204),(90,190)]
M_HAIR=[(88,182),(92,156),(118,144),(146,150),(156,170),(148,188),(132,176),(112,172),(96,186),(88,196)]
M_TORSO=[(88,240),(114,224),(146,230),(158,260),(150,300),(130,318),(110,304),(96,272)]
M_LEG=[(132,330),(168,332),(182,378),(168,428),(188,478),(204,505),(192,516),(172,500),(150,448),(140,405),(128,365)]
M_FOOT=[(188,500),(206,508),(212,522),(196,528),(176,526),(180,512)]
M_FUR=[(118,300),(165,292),(198,312),(206,344),(188,362),(196,376),(168,368),(150,380),(138,362),(118,368),(112,332)]
M_SASH=[(126,300),(168,294),(192,304),(184,314),(142,316),(126,310)]
# woman
W_ARM_UP=[(180,150),(191,147),(218,166),(234,194),(228,218),(214,220),(212,194),(192,166)] # raised arm bent
W_HEAD=[(150,196),(158,172),(184,164),(204,176),(206,202),(194,224),(172,228),(154,216)]
W_HAIR=[(144,204),(146,172),(168,156),(196,158),(214,178),(212,204),(198,210),(190,186),(168,178),(154,194),(150,220),(160,244),(146,242),(140,220)]
W_DRESS=[(170,234),(204,220),(228,234),(234,266),(216,298),(234,340),(258,398),(262,436),(244,462),(252,478),(232,486),(218,472),(206,438),(202,386),(188,330),(168,286),(162,256)]
W_SLEEVE=[(205,222),(240,218),(258,238),(248,262),(218,258),(204,242)]
W_LEG_EXT=[(222,382),(280,386),(338,394),(352,401),(346,409),(282,406),(230,400)]
W_FOOT_EXT=[(340,392),(360,394),(368,404),(356,414),(342,408)]
W_LEG_ST=[(212,440),(234,442),(236,490),(232,516),(218,516),(212,478)]
W_FOOT_ST=[(214,510),(234,512),(238,526),(220,532),(206,528),(208,516)]
W_ARM_WAIST=[(196,262),(222,258),(234,272),(224,286),(198,284)] # man's hand at her waist area (skin)
HAND_WAIST=[(204,264),(228,260),(238,270),(232,284),(208,286),(200,276)]

REGIONS=[
 # pts, base, light, dark, direction(deg), density, tone fn type
 (BG_TOP,"#14201d","#1a2924","#0b1411",0,1800,'bg'),
 (GROUND,"#6d5b3f","#84704c","#55452e",0,3200,'ground'),
 (PATH_LIT,"#a68d5e","#bda473","#8f7950",-8,2200,'ground'),
 (ROCK,"#4a4234","#6e6350","#2a251c",80,1200,'vert'),
 (BUSH,"#24381f","#2e4526","#182a14",-30,2600,'bush'),
 (CLOAK,"#a5762f","#dcb264","#5f3d14",18,9000,'cloak'),
 (CLOAK_FLAP,"#9c6c2a","#d3a856","#573812",10,1400,'cloak'),
 (CLOAK_LOW,"#8f6226","#c79a4c","#4e320f",60,1200,'cloak'),
 (M_ARM_UP,"#c99a76","#e8c49c","#8a5f3e",82,1400,'skin'),
 (M_TORSO,"#c99a76","#ecc9a2","#7d5433",75,3200,'skin'),
 (M_LEG,"#c2946e","#e2ba90","#7d5433",68,3200,'skin'),
 (M_FUR,"#4a2f1a","#6e4a26","#241407",80,1800,'fur'),
 (W_ARM_UP,"#dfb494","#f6dcc0","#a4744e",55,1600,'skin'),
 (W_DRESS,"#e8e0d2","#fbf6ea","#b3a48c",78,9000,'dress'),
 (W_SLEEVE,"#e2d8c6","#f8f2e4","#a89880",30,1200,'dress'),
 (W_LEG_EXT,"#dfb494","#f6dcc0","#a4744e",4,1600,'skin'),
 (W_LEG_ST,"#dfb494","#f6dcc0","#a4744e",85,1200,'skin'),
]
def tone(kind,x,y):
    if kind=='bg': return max(0,min(1,(y/300)*0.7+ (x/380)*0.2))
    if kind=='ground': return max(0,min(1,0.25+ (575-y)/575*0.4 + abs(x-190)/380*0.3))
    if kind=='cloak':
        d1=math.hypot(x-70,y-125); d2=math.hypot(x-185,y-150)
        f=0.5+0.5*math.sin(min(d1,d2)/16.0)
        return max(0,min(1,0.34+f*0.16+(y-60)/300*0.22))
    if kind=='dress':
        f=0.5+0.5*math.sin((x-190)/11.0+(y-220)/90.0)
        return max(0,min(1,0.24+f*0.14+(y-220)/320*0.2))
    if kind=='skin': return max(0,min(1,0.32+ (x/380)*0.25))
    if kind=='bush': return rnd()*0.8
    if kind=='fur': return 0.3+rnd()*0.6
    return 0.4
def strokes(pts,base,light,dark,ang,n,kind,width=1.0):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    buckets={}
    placed=0; tries=0
    while placed<n and tries<n*6:
        tries+=1
        x=x0+rnd()*(x1-x0); y=y0+rnd()*(y1-y0)
        if not inpoly(x,y,pts): continue
        t=tone(kind,x,y)
        c=mix(base,mix(light,dark,t),0.24)
        # quantize colour to merge
        r,g,b=hx(c); q=lambda v: max(0,min(255,round(v/14)*14))
        c='#%02x%02x%02x'%(q(r),q(g),q(b))
        aa=ang+(28 if kind=='cloak' and x>205 else -18 if kind=='cloak' and y<125 else 0)
        a=math.radians(aa+(rnd()-0.5)*30)
        L=2.6+rnd()*2.4
        dx,dy=math.cos(a)*L/2,math.sin(a)*L/2
        buckets.setdefault(c,[]).append(f"M{x-dx:.1f} {y-dy:.1f}L{x+dx:.1f} {y+dy:.1f}")
        placed+=1
    return ''.join(f'<path d="{"".join(v)}" stroke="{c}" stroke-width="{width}" stroke-linecap="round" fill="none"/>' for c,v in buckets.items())

def face(cx,cy,scale,flip,gaze_dx,lip_w,gaze_dy=0,skin="#e3b995",shadow="#a4744e",rot=0,smile=0):
    # drawn in 100x120 local coords, scaled down (local enlargement rule)
    s=scale; tr=f'transform="translate({cx} {cy}) rotate({rot}) scale({s*flip} {s})"'
    g=[f'<g {tr}>']
    g.append(f'<path d="M-34 -38 C-20 -54 22 -54 34 -36 C42 -12 38 22 24 40 C12 54 -12 54 -24 40 C-38 22 -42 -14 -34 -38Z" fill="{skin}"/>')
    g.append(f'<path d="M24 -40 C34 -28 40 -8 36 16 C32 36 24 48 16 52 C26 24 27 -14 24 -40Z" fill="{shadow}"/>')
    # brows
    g.append('<path d="M-26 -16 C-18 -21 -8 -21 -2 -17" stroke="#5a4030" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    g.append('<path d="M8 -17 C15 -21 24 -20 29 -15" stroke="#5a4030" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    # eyes almond, iris offset by gaze
    for ex,ew in [(-14,11),(18,10)]:
        g.append(f'<path d="M{ex-ew} -6 C{ex-ew/2} -12 {ex+ew/2} -12 {ex+ew} -6 C{ex+ew/2} -1 {ex-ew/2} -1 {ex-ew} -6Z" fill="#f4ead8"/>')
        ix=ex+gaze_dx
        g.append(f'<circle cx="{ix}" cy="{-6.5+gaze_dy}" r="4.6" fill="#3a2a1c"/><circle cx="{ix}" cy="-6.5" r="2.1" fill="#120c06"/><circle cx="{ix-1.4}" cy="{-8.4+gaze_dy}" r="1.1" fill="#fff8ec"/>')
        g.append(f'<path d="M{ex-ew} -6 C{ex-ew/2} -12.5 {ex+ew/2} -12.5 {ex+ew} -6" stroke="#4a3423" stroke-width="1.8" fill="none"/>')
    # nose
    g.append('<path d="M2 -2 C0 8 -1 16 -3 22 C1 26 8 26 11 22" stroke="#b98a62" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    # lips: width lip_w (local), upper thinner
    hw=lip_w/2
    g.append(f'<path d="M{-hw+4} 36 C{-hw/2} 31 {hw/2} 31 {hw+4} 36 C{hw/2} 39 {-hw/2} 39 {-hw+4} 36Z" fill="#a85a4c"/>')
    g.append(f'<path d="M{-hw+6} 37 C{-hw/2} 44 {hw/2} 44 {hw+2} 37 C{hw/2} 40 {-hw/2} 40 {-hw+6} 37Z" fill="#c47a66"/>')
    g.append(f'<path d="M{-hw+4} {36.5-smile} C0 {38.5+smile} {hw} {38+smile} {hw+4} {36.5-smile}" stroke="#6e3a30" stroke-width="1.4" fill="none"/>')
    g.append('</g>')
    return ''.join(g)
def hair_man(n=900):
    pts=M_HAIR; out=[path(pts,"#171310")]
    out.append(strokes(pts,"#241c16","#2e241a","#171008",40,n,'fur',0.6))
    return ''.join(out)
def hair_woman(n=1600):
    out=[path(W_HAIR,"#7a5228")]
    out.append(strokes(W_HAIR,"#8a5f30","#a87c44","#654321",70,n,'fur',0.6))
    # curls
    curls=[]
    for i in range(46):
        x=148+rnd()*62; y=162+rnd()*70
        if inpoly(x,y,W_HAIR):
            r=2.5+rnd()*3.5
            curls.append(f'<path d="M{x-r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 1 {r*1.4:.1f} {r:.1f}" stroke="{mix("#c79a58","#5a3a16",rnd())}" stroke-width="1" fill="none"/>')
    out.append(''.join(curls)); return ''.join(out)
def details(tier):
    d=[]
    # environment: hill, lightning, ground shadow, plants
    d.append('<path d="M318 18 L348 44 M330 14 L352 34" stroke="#cbb98a" stroke-width="1.2"/>')
    d.append('<ellipse cx="205" cy="532" rx="80" ry="9" fill="#6d5836"/>')
    for i in range(70 if tier>=2 else 0):
        x=300+rnd()*76; y=500+rnd()*66
        d.append(f'<path d="M{x:.0f} {y:.0f} q{4+rnd()*8:.0f} {-6-rnd()*10:.0f} {10+rnd()*10:.0f} {-4-rnd()*8:.0f}" stroke="{mix("#3f5c2e","#141f10",rnd())}" stroke-width="1.1" fill="none"/>')
    # leaf clusters on bush
    for i in range(0):
        x=4+rnd()*104; y=305+rnd()*190
        if inpoly(x,y,BUSH):
            r=1.2+rnd()*2.0
            d.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{mix("#4a6e36","#16260f",rnd())}"/>')
    # sash + horn
    d.append(path(M_SASH,"#0f454d"))
    d.append('<ellipse cx="160" cy="316" rx="13" ry="9" fill="#c8a468" transform="rotate(-18 160 316)"/><ellipse cx="160" cy="316" rx="7" ry="4.5" fill="#8a683c" transform="rotate(-18 160 316)"/>')
    # feet / hands
    d.append(path(M_FOOT,"#d9ac84")); d.append(path(W_FOOT_EXT,"#e8bf9c")); d.append(path(W_FOOT_ST,"#e8bf9c"))
    d.append(path(HAND_WAIST,"#d9ac84"))
    for i in range(4): # fingers at waist
        d.append(f'<path d="M{206+i*6} 282 C{208+i*6} 288 {212+i*6} 290 {216+i*6} 289" stroke="#a4744e" stroke-width="1.4" fill="none"/>')
    d.append('<ellipse cx="66" cy="126" rx="7" ry="10" fill="#e0b48c" transform="rotate(-12 66 126)"/>')
    d.append('<ellipse cx="184" cy="150" rx="9" ry="6" fill="#eec39e" transform="rotate(24 184 150)"/>')
    for i in range(3):
        d.append(f'<path d="M{178+i*5} 146 q3 6 8 7" stroke="#a4744e" stroke-width="1.2" fill="none"/>')
    # toes
    for bx,by in [(186,522),(214,526)]:
        for i in range(4):
            d.append(f'<path d="M{bx+i*6} {by} q2 3 5 2" stroke="#a4744e" stroke-width="1" fill="none"/>')
    d.append(path([(205,330),(240,368),(262,398),(238,410),(212,378),(198,348)],"#e8e0d2"))  # skirt over thigh root
    d.append(path([(152,266),(188,264),(212,270),(210,281),(178,280),(154,276)],"#d9ac84"))  # man's forearm across
    d.append(path([(52,140),(66,118),(86,122),(84,144),(64,152)],"#b98a3e"))  # cloak knot at man hand
    d.append(path([(168,158),(184,140),(202,148),(196,168),(176,170)],"#b98a3e"))  # cloak knot at woman hand
    d.append(path([(114,208),(134,206),(136,228),(118,230)],"#d9ac84"))
    d.append(path([(170,220),(190,218),(192,238),(174,240)],"#e8bf9c"))
    for pts in [[(70,130),(130,112),(200,104),(252,128)],[(72,140),(140,140),(215,160),(252,205)],[(185,152),(220,120),(248,150),(244,210)],[(185,158),(205,200),(218,245)]]:
        d.append(f'<path d="{smooth(pts,False)}" stroke="#7d521e" stroke-width="1.3" fill="none"/>')
    d.append('<ellipse cx="66" cy="128" rx="6" ry="9" fill="#e0b48c"/>')
    d.append('<ellipse cx="186" cy="150" rx="8" ry="5.5" fill="#eec39e" transform="rotate(20 186 150)"/>')
    for i in range(3):
        d.append(f'<path d="M{61+i*4} 122 q2 7 6 9 M{180+i*5} 146 q3 6 8 7" stroke="#a4744e" stroke-width="1.1" fill="none"/>')
    # bent extended leg: thigh diagonal + calf + pointed foot over skirt
    d.append(path([(208,330),(248,362),(292,388),(306,400),(292,412),(238,392),(210,362)],"#e8bf9c"))
    d.append(path([(292,388),(332,392),(354,400),(350,412),(300,410)],"#e8bf9c"))
    # woman's hand resting on man's shoulder/neck
    d.append(path([(168,232),(140,222),(118,214),(112,204),(122,198),(146,208),(170,218)],"#e8bf9c"))
    d.append('<ellipse cx="114" cy="206" rx="8" ry="6" fill="#eec39e" transform="rotate(-24 114 206)"/>')
    for i in range(3):
        d.append(f'<path d="M{108+i*5} 202 q1 7 6 10" stroke="#a4744e" stroke-width="1.1" fill="none"/>')
    # cloak fold light/dark bands
    for pts,c,w_ in [([(70,132),(140,104),(215,92),(258,120)],"#d9b264",2.4),([(76,146),(150,138),(222,158),(254,200)],"#7d521e",2.4),([(190,150),(226,118),(252,152),(246,214)],"#d3a856",2),([(196,164),(212,206),(220,244)],"#6e4514",2)]:
        d.append(f'<path d="{smooth(pts,False)}" stroke="{c}" stroke-width="{w_}" fill="none" stroke-linecap="round"/>')
    # dress sheer layers: pale fold ribbons
    for pts in [[(188,250),(204,310),(214,380),(224,450)],[(214,246),(230,320),(246,400),(240,462)],[(176,280),(192,350),(204,430)]]:
        d.append(f'<path d="{smooth(pts,False)}" stroke="#f3ecdc" stroke-width="1.7" fill="none" stroke-linecap="round"/>')
        d.append(f'<path d="{smooth([(x+5,y) for x,y in pts],False)}" stroke="#c2b49a" stroke-width="1.0" fill="none"/>')
    # cloak fold faces (filled light/dark planes, not lines)
    d.append(path([(72,132),(150,102),(222,94),(254,118),(220,128),(140,128),(84,144)],"#d9b264"))
    d.append(path([(84,148),(160,140),(228,162),(250,204),(222,196),(150,162),(96,160)],"#7d521e"))
    d.append(path([(196,150),(230,120),(252,152),(244,212),(224,190),(208,168)],"#c79a4c"))
    # dress sheer layers: scalloped hem + sleeve ruffles
    for yy in (438,458,476):
        d.append(f'<path d="M206 {yy} q14 14 28 2 q14 12 26 -2" stroke="#c2b49a" stroke-width="2" fill="none"/>')
    d.append(path([(208,228),(238,222),(252,240),(242,260),(218,256),(208,244)],"#efe6d4"))
    d.append(path([(216,234),(240,230),(248,244),(234,254),(220,248)],"#e2d8c6"))
    # woman's hand clearly on man's shoulder, drawn late
    d.append('<ellipse cx="108" cy="226" rx="10" ry="7" fill="#eec39e" transform="rotate(-28 112 212)"/>')
    for i in range(4):
        d.append(f'<path d="M{100+i*6} 224 q0 9 5 14" stroke="#a4744e" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
    d.append(path([(204,322),(240,352),(282,382),(296,396),(282,408),(228,384),(204,352)],"#e8bf9c"))
    for pts,c in [([(92,120),(168,88),(232,92),(214,112),(130,122)],"#e8c476"),([(100,158),(180,150),(238,182),(226,214),(160,182),(108,172)],"#8a5c1e"),([(214,196),(240,230),(232,258),(214,236)],"#6e4514")]:
        d.append(path(pts,c))
    # faces: man gaze right toward woman; woman gaze viewer-right-up (1-2 o'clock), own left-up
    d.append(face(126,196,0.44,1,5.2,24,gaze_dy=1.2,rot=10,smile=3.0))
    d.append(face(182,208,0.47,1,4.6,21,gaze_dy=-2.6,skin="#eec39e",rot=-9))
    d.append('<ellipse cx="182" cy="226" rx="4.5" ry="2.2" fill="#6e3a30"/>'); d.append(hair_man(900 if tier==3 else 120) if tier>=2 else path(M_HAIR,'#171310')); d.append(hair_woman(1600 if tier==3 else 160) if tier>=2 else path(W_HAIR,'#7a5228'))
    # signature描形
    if tier>=2:
        d.append('<g stroke="#9a8a68" stroke-width="0.9" fill="none"><path d="M20 558 v-6 h3 a2 2 0 0 1 0 4 h-3 M28 558 l2.5-6 l2.5 6 M29.2 555.5 h2.6 M40 552 a3 3 0 1 0 0.1 0 M46 558 v-6 h4 M48 552 v6 M54 558 v-6 M54 552 h4 M58 552 v6 M54 558 h4"/></g>')
    return ''.join(d)
def build(tier):
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="#101a17"/>']
    order=[0,1,2,3,4,5,6,7,8,9,10,11,15,16,13,14,12]
    defs=['<defs>']+[f'<clipPath id="c{i}"><path d="{smooth(REGIONS[i][0])}"/></clipPath>' for i in order]+['</defs>']
    parts.append(''.join(defs))
    for i in order:
        if i==5: parts.append('<g transform="translate(190 540) skewX(8) translate(-190 -540)">')
        if i==5: parts.append('<g transform="translate(0 575) skewX(-5.5) translate(0 -575)">')
        pts,base,light,dark,ang,n,kind=REGIONS[i]
        parts.append(path(pts,base))
        if tier==3:
            parts.append(f'<g clip-path="url(#c{i})">'+strokes(pts,base,light,dark,ang,n,kind,0.65)+'</g>')
        elif tier==2:
            parts.append(f'<g clip-path="url(#c{i})">'+strokes(pts,base,light,dark,ang,n//60,kind,1.2)+'</g>')
    parts.append(details(tier)); parts.append('</g></g>')
    parts.append('</svg>')
    return ''.join(parts)
for t in (1,2,3):
    open(os.path.join(OUT,f'tier{t}.svg'),'w').write(build(t))
    print(t,'done')
