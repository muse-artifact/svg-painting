#!/usr/bin/env python3
"""Cot The Storm (1880) v15 generator. No gradients/opacity/blur."""
import math, os
W,H=380,575
s=20261219
def rnd():
    global s; s=(s*16807)%2147483647; return (s-1)/2147483646
def mix(a,b,t):
    a=[int(a[i:i+2],16) for i in (1,3,5)]; b=[int(b[i:i+2],16) for i in (1,3,5)]
    return '#%02x%02x%02x'%tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
def path(pts):
    return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+' Z'
# regions: name, polygon, base, light, dark, stroke angle, count
R=[
('bg',[(0,0),(380,0),(380,575),(0,575)],'#16211d','#1c2a24','#0a100e',0.1,500),
('ground',[(0,430),(120,405),(300,420),(380,400),(380,575),(0,575)],'#8a7350','#c9b183','#4c3d28',0.05,700),
('path',[(60,575),(130,470),(210,440),(300,470),(380,540),(380,575)],'#b39a6d','#e0cda0','#6e5838',0.1,500),
('foliage',[(0,300),(70,285),(115,330),(105,430),(60,500),(0,510)],'#24351f','#4a6136','#101a0e',0.6,600),
('drape',[(30,135),(55,95),(105,78),(150,60),(205,72),(255,105),(275,160),(260,235),(235,275),(220,215),(200,165),(165,140),(110,138),(60,150)],'#a87c34','#e3bc72','#5f421a',0.5,1100),
('drape2',[(120,60),(155,38),(185,48),(175,78),(140,85)],'#c49a4e','#eed094','#7a5a24',0.4,200),
('manleg',[(150,350),(185,345),(195,430),(185,505),(165,510),(155,440),(140,390)],'#c99a76','#ecc39e','#7d5638',1.4,350),
('manleg2',[(185,350),(215,365),(225,440),(210,500),(192,495),(190,420)],'#b98a66','#dfb28c','#6e4c30',1.4,300),
('mantorso',[(105,235),(145,225),(165,270),(160,345),(125,355),(100,300)],'#d3a67f','#f2cfa8','#8a6242',1.2,400),
('manarm',[(58,250),(62,150),(78,105),(95,108),(88,175),(95,240),(80,258)],'#d3a67f','#f2cfa8','#8a6242',1.5,250),
('dress',[(172,248),(218,238),(242,285),(238,350),(262,395),(278,445),(245,478),(218,462),(208,505),(192,458),(182,360),(168,300)],'#ddd6c8','#ffffff','#9a9182',1.1,1100),
('dressflow',[(235,375),(305,388),(340,402),(332,428),(275,438),(240,415)],'#e6dfd2','#ffffff','#a39a8a',0.2,350),
('womanleg2',[(285,398),(340,392),(358,402),(355,418),(300,420),(285,412)],'#e3b48e','#f6d3ae','#9a6c48',0.1,120),
('womanleg',[(235,475),(255,475),(250,515),(235,518)],'#e3b48e','#f6d3ae','#9a6c48',1.5,120),
('womanarm',[(205,250),(215,180),(200,140),(185,145),(198,195),(195,245)],'#e8bc96','#f8dcba','#a57652',1.4,220),
('manface',[(100,175),(128,168),(140,195),(132,225),(108,228),(96,205)],'#dcae86','#f4d2aa','#96684a',0.8,200),
('womanface',[(155,185),(185,180),(198,205),(190,235),(163,238),(150,212)],'#eec39c','#fde3c2','#a87a56',0.8,220),
('manhair',[(92,178),(105,152),(140,150),(148,180),(130,172),(105,175)],'#1c1712','#3a2e22','#0c0906',0.5,250),
('womanhair',[(145,200),(150,168),(185,162),(205,185),(198,220),(188,195),(165,188),(152,215)],'#7a4e28','#b98a4e','#453014',1.0,350),
('sash',[(130,330),(185,325),(195,350),(140,360)],'#1f4a4e','#35707a','#102c30',0.2,150),
('fur',[(125,345),(190,340),(205,385),(170,400),(135,385)],'#4a3520','#7a5a34','#281a0e',1.0,250),
]
def inside(x,y,poly):
    c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def strokes(reg,count,scale=1.0):
    name,poly,base,light,dark,ang,_=reg
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    out=[]; tries=0
    while len(out)<count and tries<count*30:
        tries+=1
        x=min(xs)+rnd()*(max(xs)-min(xs)); y=min(ys)+rnd()*(max(ys)-min(ys))
        if not inside(x,y,poly): continue
        t=rnd(); col=mix(base,light,rnd()*0.7) if rnd()<0.75 else mix(base,dark,rnd()*0.6)
        a=ang+(rnd()-0.5)*0.7; L=(3.5+rnd()*6)*scale
        out.append(f'M{x:.1f} {y:.1f} L{x+math.cos(a)*L:.1f} {y+math.sin(a)*L:.1f}')
    return out
def faces(tier):
    if tier==1: return ''
    # woman gaze up-left, man gaze right toward woman; mouths measured small
    return '''<g stroke-linecap="round">
<circle cx="166" cy="205" r="1.7" fill="#2a1c12"/><circle cx="184" cy="203" r="1.7" fill="#2a1c12"/>
<path d="M160 200 Q166 197 172 200 M178 198 Q184 195 190 198" fill="none" stroke="#6e4c30" stroke-width="1.2"/>
<path d="M175 206 L172 216 Q176 218 179 216" fill="none" stroke="#b98a66" stroke-width="1.2"/>
<path d="M166 226 Q175 230 184 225" fill="none" stroke="#a85a4e" stroke-width="2"/>
<circle cx="116" cy="196" r="1.6" fill="#1c120c"/><circle cx="131" cy="194" r="1.6" fill="#1c120c"/>
<path d="M110 191 Q116 188 122 191 M126 189 Q131 186 137 189" fill="none" stroke="#3a2a1c" stroke-width="1.2"/>
<path d="M112 214 Q122 220 133 213" fill="none" stroke="#9a5a48" stroke-width="1.8"/>
</g>'''
def details(tier):
    if tier==1: return ''
    folds=''.join(f'<path d="M{x} {y} Q{x+dx} {y+60} {x+dx//2} {y+120}" fill="none" stroke="{c}" stroke-width="1.6"/>' for x,y,dx,c in [(200,260,25,'#b8b0a0'),(225,255,30,'#c4bcae'),(245,300,20,'#aaa292'),(120,110,60,'#7a5a24'),(170,95,55,'#8a682c'),(90,130,45,'#6e5020')])
    leaves=''.join(f'<circle cx="{10+rnd()*95:.0f}" cy="{300+rnd()*180:.0f}" r="{2+rnd()*3:.1f}" fill="{mix("#2c4424","#6a8a4a",rnd())}"/>' for _ in range(60))
    return folds+leaves
def build(tier):
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 {H}" width="380" height="{H}">']
    for reg in R:
        parts.append(f'<path d="{path(reg[1])}" fill="{reg[2]}"/>')
    if tier>=2:
        for reg in R:
            st=strokes(reg,int(reg[6]*2.2) if tier==3 else int(reg[6]*0.05))
            # group by chunk color approx: single path per region with mid color + varied via multiple groups
            for i in range(4):
                chunk=st[i::4]; col=[reg[4],reg[2],mix(reg[2],reg[3],0.5),reg[3]][i]
                parts.append(f'<path d="{" ".join(chunk)}" fill="none" stroke="{col}" stroke-width="1.15" stroke-linecap="round"/>')
    parts.append(details(tier)); parts.append(faces(tier)); parts.append('</svg>')
    return '\n'.join(parts)
if __name__=='__main__':
    d=os.path.dirname(os.path.abspath(__file__))
    for t in (1,2,3):
        open(os.path.join(d,f'tier{t}.svg'),'w').write(build(t))
    print('done')
