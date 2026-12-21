#!/usr/bin/env python3
"""Cot Springtime tiers 1-3 generator. Fixed seed, static SVG output."""
import math, os
OUT=os.path.dirname(os.path.abspath(__file__))
W,H=380,661
seed=20261221
def rnd():
    global seed
    seed=(seed*16807)%2147483647
    return (seed-1)/2147483646
def rr(a,b): return a+(b-a)*rnd()
def mix(c1,c2,t):
    a=[int(c1[i:i+2],16) for i in (1,3,5)]; b=[int(c2[i:i+2],16) for i in (1,3,5)]
    return '#%02x%02x%02x'%tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
def jitter(c,amt=0.08):
    t=rr(-amt,amt)
    return mix(c,'#ffffff',t) if t>0 else mix(c,'#000000',-t)

DEFS='''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0.7" y2="1">
<stop offset="0" stop-color="#7d8560"/><stop offset="0.35" stop-color="#47543a"/>
<stop offset="0.7" stop-color="#33382a"/><stop offset="1" stop-color="#241f18"/></linearGradient>
<linearGradient id="skin" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#f0c49c"/><stop offset="1" stop-color="#c98a5e"/></linearGradient>
<linearGradient id="skinW" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#f6d3ae"/><stop offset="1" stop-color="#d69a6d"/></linearGradient>
<linearGradient id="orange" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#c05a20"/><stop offset="0.55" stop-color="#8f3c14"/><stop offset="1" stop-color="#5e270d"/></linearGradient>
<linearGradient id="trunk" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#8a6f52"/><stop offset="0.5" stop-color="#5d4632"/><stop offset="1" stop-color="#33261b"/></linearGradient>
<linearGradient id="veilG" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#e3d5c2"/></linearGradient>
</defs>'''

def P(d,fill,op=None,extra=''):
    o=f' opacity="{op}"' if op is not None else ''
    return f'<path d="{d}" fill="{fill}"{o} {extra}/>'
def S(d,color,w,op=None,dash=None):
    o=f' opacity="{op}"' if op is not None else ''
    da=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{o}{da}/>'
def E(cx,cy,rx,ry,fill,op=None,rot=None):
    o=f' opacity="{op}"' if op is not None else ''
    t=f' transform="rotate({rot} {cx} {cy})"' if rot else ''
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{o}{t}/>'
def SEG(x1,y1,x2,y2,w1,w2,fill,op=None):
    dx,dy=x2-x1,y2-y1; L=max(1,(dx*dx+dy*dy)**.5); nx,ny=-dy/L,dx/L
    pts=[(x1+nx*w1/2,y1+ny*w1/2),(x2+nx*w2/2,y2+ny*w2/2),(x2-nx*w2/2,y2-ny*w2/2),(x1-nx*w1/2,y1-ny*w1/2)]
    d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+' Z'
    return P(d,fill,op)
def C(cx,cy,r,fill,op=None):
    o=f' opacity="{op}"' if op is not None else ''
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{o}/>'

# ---- tier 1 shapes (coordinates from skeleton/body notes) ----
def base_shapes():
    s=[]
    s.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    # light foliage centre-top, dark left, trunk right
    s.append(P('M120 0 L330 0 L320 150 C290 210 250 250 210 235 C160 215 130 150 125 80 Z','#8f985e',0.65))
    s.append(P('M0 120 C60 150 90 240 80 340 C70 440 40 540 0 600 Z','#2c3124',0.85))
    s.append(P('M285 0 L380 0 L380 470 C350 450 330 400 322 330 C315 260 300 180 292 110 C288 70 286 35 285 0 Z','url(#trunk)'))
    s.append(P('M310 0 L380 60 L380 150 C350 110 325 55 310 0 Z','#4a3828'))
    # birch trunk centre top
    s.append(P('M228 0 L252 0 L248 130 C240 140 232 135 230 110 Z','#b9b3a0',0.8))
    # ground / rocks
    s.append(P('M0 540 C90 520 180 535 260 525 C320 518 360 535 380 545 L380 661 L0 661 Z','#4a3a28'))
    s.append(P('M70 610 C120 565 200 555 250 580 C280 600 260 635 200 645 C130 655 60 640 70 610 Z','#6e5a42'))
    s.append(P('M0 635 C120 620 260 625 380 640 L380 661 L0 661 Z','#8a5c28',0.8))
    # iris leaves lower left
    for i,(x,h) in enumerate([(18,150),(38,175),(58,160),(78,140),(98,120)]):
        s.append(P(f'M{x} 661 C{x-6} {661-h*0.6:.0f} {x+2} {661-h:.0f} {x+8} {661-h-18:.0f} C{x+12} {661-h*0.55:.0f} {x+14} 610 {x+16} 661 Z','#44502c'))
    # seat
    s.append(P('M86 394 L140 388 L140 414 L86 420 Z','#9a7a52'))
    s.append(P('M86 394 L104 382 L150 378 L140 388 Z','#b89468'))
    # ---- man far leg, woman far leg (behind) ----
    # man far leg: thigh to high knee, calf down-left (body r2)
    s.append(SEG(195,365,248,350,34,27,'#c98a5e'))
    s.append(SEG(248,350,204,470,26,17,'#bd7f56'))
    s.append(E(248,350,15,13,'#d69a6d',rot=-18))
    # woman far leg under veil, darker/cooler than near leg
    s.append(SEG(278,375,322,424,30,25,'#c99a7d'))
    s.append(SEG(322,424,306,512,24,16,'#bd8f72'))
    s.append(E(322,424,14,12,'#d8ae8d',rot=20))
    # ---- man torso orange drape ----
    s.append(P('M78 238 C60 260 44 300 48 340 C52 368 72 378 88 362 C96 330 96 285 92 252 Z','#a84a1c'))  # hanging sleeve left
    s.append(P('M92 232 C130 218 178 228 205 262 C228 292 232 340 218 385 C205 420 175 438 140 432 C108 426 92 400 90 355 C88 310 86 265 92 232 Z','url(#orange)'))
    s.append(P('M120 330 C155 318 195 328 212 352 C200 378 160 388 128 376 C112 362 110 342 120 330 Z','#7e1f12'))  # sash
    s.append(P('M140 405 C175 398 212 405 228 425 C215 448 175 455 148 442 C132 430 130 412 140 405 Z','#8f3c14'))  # skirt of drape
    # man raised arm
    s.append(S('M84 242 C62 228 48 214 46 205 C58 175 76 145 90 124','#d69a6d',27))
    s.append(E(92,116,13,17,'#e0aa7c',rot=-15))  # hand
    # man near leg
    s.append(P('M196 462 C208 470 212 484 204 496 C192 494 184 480 188 468 Z','#c98a5e'))  # far foot at ankle
    # ---- woman torso skin (under veil) + legs under veil ----
    # woman torso under veil: leaning chest + abdomen, narrower than veil mass
    s.append(P('M207 278 C226 268 246 276 255 296 C262 314 258 334 246 348 C252 366 246 384 230 390 C214 394 202 382 199 360 C196 332 198 294 207 278 Z','url(#skinW)'))
    s.append(P('M214 300 C228 292 244 300 248 316 C240 330 222 332 212 322 C206 314 207 305 214 300 Z','#f0c49c',0.75))
    # near leg under veil: thigh and calf as separate tapered volumes, knee fixed
    s.append(SEG(242,360,300,406,34,27,'#d9ae8b'))
    s.append(SEG(300,406,286,516,26,17,'#cfa07e'))
    s.append(E(300,406,15,13,'#eec39c',rot=24))
    s.append(S('M246 366 C270 384 292 398 300 406','#e2b891',25))
    s.append(S('M300 406 C296 446 290 486 286 514','#dbb08c',21))
    s.append(P('M278 510 C292 516 300 528 296 540 C286 546 274 536 273 522 C273 514 274 511 278 510 Z','#eec39c'))  # foot
    # woman raised arm
    s.append(S('M232 260 C248 238 258 222 263 208 C275 188 288 170 297 156','#f0c49c',24))
    s.append(E(299,148,12,16,'#f2c9a2',rot=15))
    # shadowed veil depth between/behind legs (not a solid egg): dark translucent folds
    s.append(P('M232 392 C252 420 258 470 248 522 C232 500 224 448 232 392 Z','#8a7a68',0.38))
    s.append(P('M258 398 C276 430 280 482 270 528 C258 492 252 442 258 398 Z','#a08a72',0.30))
    # ---- veil (transparent material over torso/legs) ----
    # veil follows torso/leg volumes, thin-veil opacity, legs remain discernible
    s.append(P('M198 294 C236 280 286 292 312 326 C330 352 334 392 328 430 C322 474 308 520 288 544 C268 556 246 548 236 524 C228 492 230 452 224 414 C216 372 204 330 198 294 Z','#e9dcc8',0.34))
    s.append(P('M198 294 C236 280 286 292 312 326 C330 352 334 392 328 430 C322 474 308 520 288 544 C268 556 246 548 236 524 C228 492 230 452 224 414 C216 372 204 330 198 294 Z','url(#veilG)',0.46))
    s.append(P('M224 414 C244 398 286 398 312 420 C300 438 262 442 236 432 Z','#fff6e8',0.45))  # gathered fold over knees
    s.append(P('M238 372 C268 382 298 398 310 420 C296 434 262 428 240 408 C230 394 230 380 238 372 Z','#fffaf0',0.5))  # fold over thighs
    s.append(P('M282 420 C300 452 302 496 292 532 C278 500 274 456 282 420 Z','#f6ecdc',0.45))  # fold along near calf
    s.append(P('M206 300 C232 288 262 300 274 326 C254 340 222 336 208 320 Z','#fffaf0',0.42))  # chest veil fold
    s.append(P('M238 520 C254 548 252 582 232 606 C218 590 214 552 224 528 Z','#efe4d2',0.48))  # veil tail
    # flying veil as narrow trailing ribbons, not a wing
    s.append(P('M224 280 C258 270 296 272 324 286 C296 290 260 289 232 287 Z','#fffaf0',0.6))
    s.append(P('M234 292 C266 292 298 300 318 314 C294 314 264 306 240 299 Z','#f6ecdc',0.45))
    s.append(S('M232 286 C264 282 298 284 320 292','#7a9ab0',1.4,0.55))
    # man near leg: thigh hip->knee, calf knee->ankle, tapered, knee turn explicit
    s.append(SEG(150,394,194,438,38,29,'#dda273'))
    s.append(SEG(194,438,248,550,28,17,'#d69a6d'))
    s.append(E(194,438,16,14,'#e8b48a',rot=28))
    s.append(S('M154 398 C170 414 186 428 194 438','#dda273',31))
    s.append(S('M194 438 C212 476 232 518 246 546','#d69a6d',23))
    s.append(S('M182 452 C202 490 224 526 240 548','#b97a52',5,0.45))
    s.append(P('M242 542 C258 550 280 562 294 574 C288 585 264 584 250 570 C242 560 238 548 242 542 Z','#e8b48a'))  # foot
    # ---- woman embracing arm (front) ----
    s.append(S('M230 282 C200 288 168 288 150 284 C128 272 108 252 94 232','#f2c9a2',25))
    s.append(E(90,228,12,10,'#f2c9a2',rot=20))
    # ---- heads ----
    # man head inside measured envelope x108-191 y155-235; profile face lower-right
    s.append(P('M150 236 C136 232 126 224 128 214 C114 210 108 196 116 186 C108 172 120 158 138 158 C146 148 166 150 176 160 C190 164 194 178 188 190 C196 200 192 214 180 218 C184 230 170 238 158 232 C156 235 153 236 150 236 Z','#2e1c10'))
    s.append(P('M158 206 C172 204 184 212 186 224 C182 236 168 242 158 236 C150 228 150 212 158 206 Z','#c98a5e'))  # man face profile
    # woman face tilted, narrower; hair mass above/right
    s.append(E(203,239,24,29,'url(#skinW)',rot=18))
    s.append(P('M174 230 C178 206 202 196 222 206 C236 214 238 234 230 248 C226 228 210 215 195 218 C185 220 177 226 174 230 Z','#c9a15e'))
    s.append(P('M224 212 C238 224 240 246 231 262 C225 246 223 228 224 212 Z','#b98d4e'))
    # ---- ropes (front) ----
    s.append(S('M92 0 C94 90 96 200 100 300 C103 350 106 380 108 398','#4a3826',9))
    s.append(S('M306 0 C300 90 294 200 290 300 C288 320 287 330 287 338','#55402c',9))
    return s

def tier2_extra():
    s=[]
    # foliage leaf clusters
    for i in range(46):
        x=rr(120,330); y=rr(20,300)
        if 90<x<340 and 150<y<300 and rnd()<0.6: continue
        s.append(E(x,y,rr(3,7),rr(2,4),jitter('#8a9a52',0.15),0.18,rot=rr(-50,50)))
    for i in range(22):
        x=rr(0,110); y=rr(40,420)
        s.append(E(x,y,rr(3,6),rr(2,4),jitter('#4c5a38',0.15),0.18,rot=rr(-50,50)))
    # trunk bark lines
    for i in range(14):
        x=rr(305,372); y=rr(30,430)
        s.append(S(f'M{x:.0f} {y:.0f} C{x+rr(-6,6):.0f} {y+30:.0f} {x+rr(-8,8):.0f} {y+60:.0f} {x+rr(-6,6):.0f} {y+85:.0f}',jitter('#3a2a1c',0.2),rr(1.5,3),0.6))
    # man hair curls
    for i in range(34):
        a=rr(0,6.28); d=rr(6,34); x=150+d*math.cos(a); y=194+d*0.78*math.sin(a)
        if not (112<x<190 and 158<y<232): continue
        s.append(S(f'M{x:.0f} {y:.0f} c{rr(-7,7):.0f} {rr(-6,2):.0f} {rr(-9,9):.0f} {rr(2,9):.0f} {rr(-6,6):.0f} {rr(6,12):.0f}',jitter('#4a2c18',0.22),rr(1.2,2.2),0.55))
    # woman hair strands
    for i in range(12):
        x=rr(182,232); y=rr(205,235)
        s.append(S(f'M{x:.0f} {y:.0f} C{x+8:.0f} {y+10:.0f} {x+4:.0f} {y+22:.0f} {x-2:.0f} {y+30:.0f}',jitter('#d9b878',0.2),2,0.8))
    # faces
    s.append(E(195,237,3.0,1.9,'#ffffff',rot=14)); s.append(C(193.6,236.2,1.45,'#44586a'))  # gaze viewer 10-11 o'clock
    s.append(E(211,240,2.8,1.8,'#ffffff',rot=14)); s.append(C(209.6,239.2,1.35,'#44586a'))
    s.append(S('M191 235 C194 233 198 233 200 235','#7a4a34',1.5))
    s.append(S('M207 238 C210 236 214 236 216 238','#7a4a34',1.5))
    s.append(S('M190 231 C194 229 198 229 201 231','#8a6238',1.6))
    s.append(S('M207 233 C211 231 215 231 218 233','#8a6238',1.6))
    s.append(S('M204 242 C203 248 202 251 200 254','#c98a5e',1.8))  # nose
    s.append(S('M196 260 C201 263 207 263 211 260','#b45a4a',2.4))  # mouth
    s.append(C(180,228,1.6,'#2a1a10'))  # man eye
    s.append(S('M174 222 C178 220 182 220 185 222','#1c120a',2))
    # drape folds
    for d in ['M105 260 C100 310 102 360 112 405','M140 250 C138 300 142 350 152 398','M180 262 C190 305 192 350 184 395','M62 280 C58 315 62 345 74 362']:
        s.append(S(d,'#5e270d',2.5,0.65))
        s.append(S(d.replace('M','M',1),'#d97a3a',1.2,0.5))
    # sash detail
    for i in range(8):
        x=rr(128,200); y=rr(330,372)
        s.append(S(f'M{x:.0f} {y:.0f} l{rr(-8,14):.0f} {rr(8,20):.0f}',jitter('#a02818',0.25),2.5,0.8))
    # veil folds
    for d in ['M225 300 C235 350 232 420 222 490','M262 300 C278 355 280 430 268 505','M300 330 C312 385 308 455 292 520','M240 278 C268 272 296 278 314 290']:
        s.append(S(d,'#ffffff',2,0.65))
        s.append(S(d,'#cbb99e',1,0.45))
    # rope twists
    s.append(S('M92 0 C94 90 96 200 100 300 C103 350 106 380 108 398','#7a5c3a',3,0.8,dash='7 6'))
    s.append(S('M306 0 C300 90 294 200 290 300','#7a5c3a',3,0.8,dash='7 6'))
    # skin shading strokes
    for d in ['M60 220 C70 205 80 185 88 165','M205 450 C220 490 238 525 252 545','M255 240 C268 215 282 188 294 165']:
        s.append(S(d,'#b97a52',3,0.5))
    # ground flowers / plants right
    for i in range(16):
        x=rr(300,375); y=rr(380,600)
        s.append(E(x,y,rr(3,6),rr(2,4),jitter('#5d7038',0.15),0.35,rot=rr(-40,40)))
    for i in range(8):
        s.append(C(rr(150,260),rr(600,640),rr(1.5,2.8),'#f2e4c8',0.9))
    s.append(E(38,462,9,13,'#5a3a4a')); s.append(E(52,478,7,10,'#7a4a3a'))  # iris flowers
    return s

def in_poly(x,y,poly):
    inside=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: inside=not inside
    return inside

def strokes(poly,color,n,angle,spread=0.5,length=(2.5,5.5),width=0.55,alpha=0.16):
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    out=[]; tries=0
    while len(out)<n and tries<n*30:
        tries+=1
        x=rr(min(xs),max(xs)); y=rr(min(ys),max(ys))
        if not in_poly(x,y,poly): continue
        a=angle+rr(-spread,spread); l=rr(*length)
        out.append(f'M{x:.1f} {y:.1f} l{l*math.cos(a):.1f} {l*math.sin(a):.1f}')
    # merge same color-ish into chunks
    res=[]
    for i in range(0,len(out),120):
        res.append(f'<path d="{" ".join(out[i:i+120])}" fill="none" stroke="{jitter(color,0.05)}" stroke-width="{width}" stroke-linecap="round" opacity="{alpha}"/>')
    return res

def tier3_extra():
    s=[]
    s+=strokes([(0,0),(380,0),(380,330),(300,300),(180,260),(60,300),(0,360)],'#7d8a58',1500,0.5,0.7)
    s+=strokes([(120,0),(330,0),(320,220),(210,250),(140,180)],'#b3b878',900,0.7,0.8)
    s+=strokes([(285,0),(380,0),(380,470),(325,420),(305,220)],'#5d4632',800,1.35,0.25)
    s+=strokes([(0,500),(380,520),(380,661),(0,661)],'#5a4630',700,0.15,0.5)
    s+=strokes([(88,230),(210,240),(232,340),(200,440),(105,435),(88,340)],'#a84a1c',800,1.25,0.45)
    s+=strokes([(195,290),(320,320),(335,450),(285,550),(215,520),(200,390)],'#f2e8d8',800,1.2,0.5,alpha=0.22)
    s+=strokes([(40,150),(110,140),(115,260),(60,270),(38,215)],'#d69a6d',220,1.1,0.5)
    s+=strokes([(215,160),(320,150),(300,275),(225,285)],'#eec39c',220,1.0,0.5)
    s+=strokes([(150,400),(235,415),(265,560),(225,575),(180,470)],'#e0aa7c',300,1.15,0.4)
    s+=strokes([(112,160),(188,160),(188,230),(112,230)],'#2e1c10',260,0.6,0.9,width=0.6,alpha=0.18)
    return s

def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}{"".join(body)}</svg>'

def count_subpaths(text):
    import re
    n=0
    for d in re.findall(r'\bd="([^"]*)"',text): n+=d.count('M')
    n+=len(re.findall(r'<(circle|ellipse|rect)[ >]',text))
    return n

def main():
    t1=base_shapes()
    t2=t1+tier2_extra()
    # tier3: base + tier2 details under strokes, faces re-drawn on top via tier2 tail
    t3=t2+tier3_extra()+tier2_extra()[-30:]
    for name,body in [('tier1',t1),('tier2',t2),('tier3',t3)]:
        text=svg(body)
        open(os.path.join(OUT,name+'.svg'),'w').write(text)
        print(name,'subpaths',count_subpaths(text),'bytes',len(text))

if __name__=='__main__':
    main()
