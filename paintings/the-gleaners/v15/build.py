#!/usr/bin/env python3
"""The Gleaners (Millet, 1857) v15 generator. Canvas 380x284.
No gradients, no opacity, no blur: soft transitions via stroke density/direction.
Fixed seed; edit parameters here, regenerate tier1/2/3.svg.
"""
import math, random, os
W,H=380,284
rng=random.Random(20261219)
OUT=os.path.dirname(os.path.abspath(__file__))

def smooth(pts):
    # closed Catmull-Rom -> cubic
    n=len(pts); d=f"M{pts[0][0]:.1f} {pts[0][1]:.1f} "
    for i in range(n):
        p0=pts[(i-1)%n]; p1=pts[i]; p2=pts[(i+1)%n]; p3=pts[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d+=f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} "
    return d+"Z"

def shade(hexc,f):
    r,g,b=(int(hexc[i:i+2],16) for i in (1,3,5))
    if f>=0: r,g,b=[int(c+(255-c)*f) for c in (r,g,b)]
    else: r,g,b=[int(c*(1+f)) for c in (r,g,b)]
    return f"#{r:02x}{g:02x}{b:02x}"

# ---- regions: name -> (points, base colour, stroke angle deg, tier3 count, width)
# angles: 0=horizontal, 90=vertical down
REGIONS={}
def reg(name,pts,color,angle,count,width=2.0):
    REGIONS[name]=(pts,color,angle,count,width)

reg("sky",[(0,0),(380,0),(380,86),(0,86)],"#d2c2ac",0,340,2.0)
reg("field_far",[(0,86),(380,86),(380,128),(0,128)],"#a99c72",4,650,2.2)
reg("field_mid",[(0,128),(380,128),(380,198),(0,198)],"#99865a",10,900,2.2)
reg("field_fg",[(0,198),(380,198),(380,284),(0,284)],"#655539",65,1100,2.0)
reg("hay1",[(52,92),(54,70),(66,58),(82,60),(92,74),(94,92)],"#9c8a62",80,90,1.8)
reg("hay2",[(86,92),(90,68),(104,60),(120,64),(128,76),(130,92)],"#94835e",80,90,1.8)
reg("hay3",[(202,100),(208,84),(220,80),(230,88),(232,100)],"#c2ab80",80,40,1.6)

# women parts (drawn in dict order per woman below)
# LEFT: blue cap, brown top, dark skirt, arm reaching down-left
reg("L_skirt",[(114,116),(140,108),(158,118),(163,152),(162,192),(138,200),(114,194),(108,158)],"#2e2c30",82,260,2.0)
reg("L_torso",[(98,144),(108,124),(130,111),(152,112),(156,124),(140,135),(116,145),(102,149)],"#66543e",18,170,2.0)
reg("L_arm",[(96,142),(106,147),(86,187),(77,189),(80,168),(88,150)],"#5a4a38",62,90,1.9)
reg("L_cap",[(74,134),(78,122),(94,118),(102,126),(112,122),(106,134),(98,150),(84,154),(75,146)],"#4a6874",35,80,1.8)
reg("L_face",[(88,138),(102,134),(100,150),(90,152),(85,146)],"#7c4c36",55,25,1.5)
# MIDDLE: red cap, pale top, dark skirt, arm straight down
reg("M_skirt",[(160,130),(190,118),(218,126),(232,156),(234,200),(204,210),(168,206),(154,178),(154,146)],"#2b292c",82,300,2.0)
reg("M_torso",[(152,152),(162,133),(186,121),(210,125),(216,138),(200,151),(174,158),(156,159)],"#97876a",14,180,2.0)
reg("M_arm_down",[(145,156),(156,158),(154,206),(145,207),(142,180)],"#9c7460",88,80,1.9)
reg("M_arm_bent",[(196,130),(214,134),(214,158),(200,164),(192,148)],"#a08c6e",60,60,1.9)
reg("M_apron",[(168,162),(200,159),(210,180),(198,196),(174,195),(163,179)],"#57503f",75,110,1.9)
reg("M_cap",[(138,146),(142,134),(156,132),(162,144),(158,162),(146,166),(138,158)],"#7d4632",70,70,1.8)
reg("M_face",[(152,146),(164,146),(164,160),(154,164),(150,156)],"#7c4c36",60,25,1.5)
# RIGHT: olive cap, pale blue-grey top, cream apron, teal-dark skirt, standing bent
reg("R_skirt",[(270,148),(314,144),(324,190),(328,238),(298,244),(272,240),(266,194)],"#37423c",86,320,2.0)
reg("R_torso",[(254,108),(270,92),(298,88),(314,100),(316,118),(300,132),(276,131),(260,122)],"#7e8c7c",16,200,2.0)
reg("R_arm",[(251,108),(265,110),(268,138),(266,164),(255,165),(249,136)],"#9a9c86",84,110,1.9)
reg("R_apron",[(284,120),(312,124),(318,150),(316,170),(290,175),(278,158),(277,134)],"#9c8662",78,180,2.0)
reg("R_cap",[(234,94),(240,81),(256,79),(264,90),(266,104),(254,114),(240,112),(233,104)],"#77683f",55,80,1.8)
reg("R_face",[(240,104),(254,102),(254,116),(243,118),(238,112)],"#71452f",70,25,1.5)

WOMEN=["L_skirt","L_torso","L_arm","L_face","L_cap",
       "M_skirt","M_torso","M_arm_down","M_arm_bent","M_apron","M_face","M_cap",
       "R_skirt","R_torso","R_arm","R_apron","R_face","R_cap"]
BACK=["sky","field_far","hay1","hay2","hay3","field_mid","field_fg"]

POLY={"hay1","hay2","hay3","L_skirt","L_torso","L_arm","M_skirt","M_torso","M_arm_down","M_arm_bent","M_apron","R_skirt","R_torso","R_arm","R_apron","field_far","field_mid","field_fg","sky"}
def shape_d(name):
    pts=REGIONS[name][0]
    if name in POLY:
        if name in ("sky","field_far","field_mid","field_fg"):
            return "M"+" L".join(f"{x} {y}" for x,y in pts)+" Z"
        n=len(pts); d=""
        for i in range(n):
            v=pts[i]; pv=pts[(i-1)%n]; nv=pts[(i+1)%n]
            pin=(v[0]+(pv[0]-v[0])*0.22, v[1]+(pv[1]-v[1])*0.22)
            pout=(v[0]+(nv[0]-v[0])*0.22, v[1]+(nv[1]-v[1])*0.22)
            d+=(f"M{pin[0]:.1f} {pin[1]:.1f} " if i==0 else f"L{pin[0]:.1f} {pin[1]:.1f} ")
            d+=f"Q{v[0]} {v[1]} {pout[0]:.1f} {pout[1]:.1f} "
        return d+"Z"
    return smooth(pts)
def path_el(name,fill=None):
    pts,color,_,_,_=REGIONS[name]
    return f'<path d="{shape_d(name)}" fill="{fill or color}"/>'

def inside(x,y,pts):
    c=False; n=len(pts); j=n-1
    for i in range(n):
        xi,yi=pts[i]; xj,yj=pts[j]
        if ((yi>y)!=(yj>y)) and (x < (xj-xi)*(y-yi)/(yj-yi)+xi): c=not c
        j=i
    return c

def strokes_for(name,tier):
    pts,color,angle,count,width=REGIONS[name]
    if tier==2: count=max(5,count//22)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    groups={}
    placed=0; tries=0
    while placed<count and tries<count*30:
        tries+=1
        x=rng.uniform(min(xs),max(xs)); y=rng.uniform(min(ys),max(ys))
        if not inside(x,y,pts): continue
        a=math.radians(angle+rng.gauss(0,13))
        ln=rng.uniform(4,8) if tier==3 else rng.uniform(5,10)
        # colour: local variation; foreground/field get straw highlights sometimes
        f=rng.gauss(0,0.045)
        if name in ("field_fg","field_mid") and rng.random()<0.10: f=rng.uniform(0.18,0.38)
        if name=="sky": f=rng.gauss(0,0.02)
        c=shade(color,max(-0.45,min(0.55,f)))
        w=round(width*0.7*rng.uniform(0.75,1.2),1)
        seg=f"M{x:.1f} {y:.1f}L{x+ln*math.cos(a):.1f} {y+ln*math.sin(a):.1f}"
        groups.setdefault((c,w),[]).append(seg); placed+=1
    return "".join(f'<path d="{"".join(s)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
                   for (c,w),s in groups.items())

def clip_defs(names):
    return "<defs>"+"".join(f'<clipPath id="c_{n}"><path d="{shape_d(n)}"/></clipPath>' for n in names)+"</defs>"

def field_strokes(tier):
    # strokes over whole field, colour lerped by y (no band stripes)
    stops=[(86,(169,156,114)),(140,(150,134,92)),(200,(120,102,70)),(284,(84,70,46))]
    def col(y):
        for (y0,c0),(y1,c1) in zip(stops,stops[1:]):
            if y<=y1:
                t=(y-y0)/(y1-y0); return tuple(int(c0[i]+(c1[i]-c0[i])*t) for i in range(3))
        return stops[-1][1]
    n=2600 if tier==3 else 130
    groups={}
    for i in range(n):
        x=rng.uniform(0,380); y=86+198*(rng.random()**0.8)
        ang=math.radians(6+55*max(0,(y-170))/114+rng.gauss(0,12))
        ln=rng.uniform(4,8); r,g,b=col(y)
        f=rng.gauss(0,0.07)
        if y>195 and rng.random()<0.07: f=rng.uniform(0.18,0.36)
        c=shade(f"#{r:02x}{g:02x}{b:02x}",max(-0.4,min(0.5,f)))
        w=round(rng.uniform(1.1,1.7),1)
        groups.setdefault((c,w),[]).append(f"M{x:.1f} {y:.1f}L{x+ln*math.cos(ang):.1f} {y+ln*math.sin(ang):.1f}")
    return "".join(f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for (c,w),v in groups.items())

def clipped(name,tier):
    return f'<g clip-path="url(#c_{name})">{strokes_for(name,tier)}</g>'

# ---- fixed details (tier>=1 skeleton extras, tier>=2 detail)
def distant(tier):
    s=[]
    # cart + horse left-centre
    s.append('<path d="M122 94 C124 78 138 70 150 76 C158 80 158 90 156 94 Z" fill="#9c8662"/>')
    s.append('<path d="M126 94 L154 94 L152 99 L128 99 Z" fill="#6e5f47"/>')
    s.append('<path d="M156 96 L158 82 L169 80 L171 96 L166 96 L164 87 L160 96 Z" fill="#6a5c48"/>')  # horse
    # trees right horizon
    s.append('<path d="M318 90 C322 78 340 76 350 84 C362 76 378 82 380 90 Z" fill="#8f8f74"/>')
    s.append('<path d="M292 90 C296 82 308 82 312 90 Z" fill="#8b8b70"/>')
    if tier>=2:
        # distant harvest crowd: small pale/dark figures band x172-330 y88-101
        segs={}
        for i in range(70):
            x=rng.uniform(172,332); y=rng.uniform(89,99)
            if 228<x<270 and y<100: continue  # keep right woman head clear-ish (drawn later anyway)
            c=rng.choice(["#cbb894","#bfae88","#9a8a68","#7a6e56"])
            h=rng.uniform(2.5,4.5)
            segs.setdefault(c,[]).append(f"M{x:.1f} {y:.1f}L{x+rng.uniform(-1,1):.1f} {y+h:.1f}")
        s+= [f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-width="1.3" stroke-linecap="round"/>' for c,v in segs.items()]
        # overseer on horse far right
        s.append('<path d="M336 99 L340 93 L350 93 L353 99 L348 99 L346 96 L341 99 Z" fill="#7a6c54"/>')
        # lone figure near haystacks
        s.append('<path d="M96 100 L97 90 L100 90 L101 100 Z" fill="#cbb894"/>')
    else:
        s.append('<path d="M172 96 L332 94 L332 100 L172 101 Z" fill="#c4b28e"/>')
    return "".join(s)

def shadows(tier):
    s=['<path d="M96 202 C130 194 170 196 196 204 C170 214 120 214 96 202 Z" fill="#5a4c34"/>',
       '<path d="M150 212 C190 204 238 206 258 214 C226 224 176 224 150 212 Z" fill="#544631"/>',
       '<path d="M240 246 C280 238 332 240 356 250 C324 260 268 260 240 246 Z" fill="#4c3f2c"/>']
    return "".join(s)

def hands_wheat(tier):
    s=[]
    # hands (skin ellipses)
    for cx,cy,rx,ry in [(68,193,6,4),(147,213,6,4.5),(211,165,5,4),(257,169,5.5,4.5)]:
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#7c4c36"/>')
    s.append('<ellipse cx="262" cy="245" rx="9" ry="4" fill="#5e4632"/>')  # right shoe
    s.append('<ellipse cx="160" cy="209" rx="8" ry="4" fill="#4c3a2a"/>')  # middle shoe
    # wheat bundles: fan of strands
    bundles=[((211,163),30,-18,14),((258,172),64,102,20),((150,116),30,-8,10)]  # origin,len,base angle deg,count
    nscale={1:5,2:12,3:26}[tier]
    for (ox,oy),ln,base,_ in bundles:
        segs={}
        for i in range(nscale):
            a=math.radians(base+rng.gauss(0,4.5)); l=ln*rng.uniform(0.7,1.15)
            c=rng.choice(["#c8ab72","#a98a52","#8a6f42","#dcc08a"])
            mx,my=ox+l*0.5*math.cos(a),oy+l*0.5*math.sin(a)
            ex,ey=ox+l*math.cos(a+0.12),oy+l*math.sin(a+0.12)
            segs.setdefault(c,[]).append(f"M{ox} {oy}Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}")
        s+=[f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-width="1.3" stroke-linecap="round"/>' for c,v in segs.items()]
    return "".join(s)

def folds():
    lines=[  # clothing fold / highlight lines, tier>=2
      ("M128 140 C124 160 124 178 130 194","#454050",1.6),("M146 138 C148 158 148 178 144 196","#3a3644",1.6),
      ("M104 132 C122 122 142 118 154 120","#7d6c56",1.8),
      ("M186 162 C184 178 185 192 188 202","#3d3a44",1.6),("M212 164 C215 180 215 194 214 202","#3d3a44",1.6),
      ("M162 142 C182 130 204 128 214 134","#c2b294",1.4),
      ("M286 156 C284 186 284 216 288 240","#4c5850",1.8),("M308 152 C312 184 314 214 312 240","#454f47",1.8),
      ("M262 100 C282 92 304 94 314 106","#aeb49c",1.4),
      ("M282 128 C292 144 296 160 294 174","#a08c64",1.6),
      ("M80 128 C88 124 96 124 102 128","#7f9aa0",1.8),
      ("M144 142 C150 138 156 138 160 142","#a86a4c",1.8),
      ("M240 90 C248 85 256 86 262 92","#96854f",1.8),
    ]
    return "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for d,c,w in lines)

def cloud_bands(tier):
    s=[]
    for y,c,w in [(22,"#e0d2bc",5),(38,"#c9b8a2",4),(54,"#ddd0ba",4),(68,"#c4b198",3)]:
        s.append(f'<path d="M-5 {y} C90 {y-4} 200 {y+3} 385 {y-2}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
    return "".join(s)

def build(tier):
    global rng; rng=random.Random(20261219+tier)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    names=BACK+WOMEN
    if tier>=2: parts.append(clip_defs(names))
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#d2c2ac"/>')
    def lerp(c0,c1,t): return tuple(int(c0[i]+(c1[i]-c0[i])*t) for i in range(3))
    for i in range(4):
        c=lerp((206,193,174),(216,203,182),i/3)
        parts.append(f'<rect x="0" y="{i*86/4:.1f}" width="380" height="{86/4+1:.1f}" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
    fstops=[(86,(169,156,114)),(140,(150,134,92)),(200,(118,100,68)),(284,(82,68,45))]
    for i in range(28):
        y=86+i*198/28; c=fstops[-1][1]
        for (y0,c0),(y1,c1) in zip(fstops,fstops[1:]):
            if y<=y1: c=lerp(c0,c1,(y-y0)/(y1-y0)); break
        parts.append(f'<rect x="0" y="{y:.1f}" width="380" height="{198/28+1:.1f}" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
    if tier>=2: parts.append(clipped("sky",tier))
    parts.append('<rect x="0" y="80" width="380" height="7" fill="#c9ba9c"/>')
    for n in ["hay1","hay2","hay3"]:
        parts.append(path_el(n))
        if tier>=2: parts.append(clipped(n,tier))
    parts.append(distant(tier))
    if tier>=2: parts.append(field_strokes(tier))
    parts.append(shadows(tier))
    # women base, then texture clipped per part, then fixed details
    for n in WOMEN:
        parts.append(path_el(n))
        if tier>=2: parts.append(clipped(n,tier))
    if tier>=2: parts.append(folds())
    parts.append(hands_wheat(tier))
    if tier>=3:
        # foreground stubble front layer (sparse, over shadows' front edge)
        segs={}
        for i in range(170):
            x=rng.uniform(0,380); y=rng.uniform(205,283)
            c=rng.choice(["#b09668","#8a6f42","#453a28","#9c7f52"])
            ln=rng.uniform(3,7); a=math.radians(rng.uniform(-115,-65))
            segs.setdefault(c,[]).append(f"M{x:.1f} {y:.1f}L{x+ln*math.cos(a):.1f} {y+ln*math.sin(a):.1f}")
        parts+=[f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-width="0.9" stroke-linecap="round"/>' for c,v in segs.items()]
    parts.append("</svg>")
    return "".join(parts)

if __name__=="__main__":
    import re
    for tier in (1,2,3):
        svg=build(tier)
        with open(os.path.join(OUT,f"tier{tier}.svg"),"w") as f: f.write(svg)
        sub=len(re.findall(r'[MLCQ](?=[-\d])',svg))
        print(f"tier{tier}: bytes={len(svg)} subpaths~{sub} opacity={svg.count('opacity')} gradient={svg.lower().count('gradient')}")
