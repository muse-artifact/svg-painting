#!/usr/bin/env python3
"""Munch The Scream redraw, guide 18.0.0. Deterministic, static SVG output."""
import math, os
W,H=380,472
OUT=os.path.dirname(os.path.abspath(__file__))
s=20261222
def r():
    global s; s=(s*16807)%2147483647; return (s-1)/2147483646
def svg(body,defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{defs}{body}</svg>\n'
def wave(y,amp,ph=0):
    pts=[]
    for x in range(0,381,27):
        pts.append((x,y+amp*math.sin(x/47+ph)+amp*0.55*math.sin(x/23+ph*2.7)+amp*0.3*math.sin(x/9+ph)))
    d=f"M{pts[0][0]} {pts[0][1]:.1f}"
    for i in range(1,len(pts)):
        x0,y0=pts[i-1];x1,y1=pts[i]
        d+=f" C{x0+9:.0f} {y0:.1f},{x1-9:.0f} {y1:.1f},{x1} {y1:.1f}"
    return d
def band(y0,y1,color,amp=6,ph=0):
    top=wave(y0,amp,ph); bot=wave(y1,amp,ph+0.4)
    # reverse bottom
    return f'<path d="{top} L380 {y1} L0 {y1} Z" fill="{color}"/>'

# ---------- skeleton (<=10 paths) ----------
sk=[
 ("sky-water-boundary","M0 138 C90 128,180 146,260 132 C310 124,345 128,380 120"),
 ("fjord-curve","M30 168 C110 156,210 172,265 160 C300 152,320 168,300 186 C260 214,120 216,55 200"),
 ("bridge-rail-diagonal","M28 196 L380 372"),
 ("deck-edge","M0 250 C60 300,120 380,168 472"),
 ("figure-envelope","M160 472 C156 400,150 340,162 308 C150 272,158 240,196 236 C234 240,244 274,232 310 C246 350,244 410,238 472"),
 ("head-oval","M196 238 C224 238,236 262,230 288 C224 310,210 322,197 322 C182 322,168 306,164 284 C160 258,172 238,196 238 Z"),
 ("right-frame","M356 0 L356 472"),
 ("distant-figures","M14 178 C14 168,30 168,31 180 L30 238 L38 176 C40 166,56 168,56 182 L54 252"),
 ("right-swirl-boundary","M380 196 C320 210,272 252,258 320 C250 368,262 420,300 472"),
 ("hill-line","M0 150 C70 132,150 138,215 150 C275 160,330 142,380 138"),
]
skeleton=svg('<rect width="380" height="472" fill="#e8e0cc"/>'+"".join(
 f'<path id="{i}" d="{d}" fill="none" stroke="#333" stroke-width="2"/>' for i,d in sk))

# ---------- tier 1 ----------
t1=[]
t1.append('<rect width="380" height="472" fill="#c9a877"/>')
# sky bands
for y0,y1,c,ph in [(0,26,"#7d4034",0),(22,44,"#9a5a3c",1.3),(40,62,"#b07a44",2.6),(58,80,"#8a4630",.6),(76,98,"#a87c46",1.9),(94,116,"#7c3c2c",3.1),(112,134,"#9a6a3e",.9),(130,150,"#6e4a3a",2.2)]:
    t1.append(band(y0,y1,c,5,ph))
# hills + water
t1.append('<path d="M0 150 C70 130,150 136,215 148 C275 158,330 140,380 134 L380 472 L0 472 Z" fill="#33405f"/>')
t1.append('<path d="M0 162 C90 150,200 164,280 152 C330 146,360 156,380 150 L380 210 C300 226,120 224,0 206 Z" fill="#46557a"/>')
# fjord pale: open shoreline bands, left edge open, dark inlets cut through (no closed contour)
t1.append('<path d="M0 170 C70 160,150 172,215 163 C255 158,288 164,306 176 C270 184,215 186,160 190 C100 194,40 192,0 188 Z" fill="#a89468"/>')
t1.append('<path d="M0 192 C80 184,170 194,240 188 C268 186,290 192,300 200 C250 210,150 216,60 212 C36 211,14 206,0 202 Z" fill="#b8a06c"/>')
t1.append('<path d="M0 206 C90 198,180 208,252 202 C215 216,110 222,0 218 Z" fill="#8f7c52"/>')
# dark water inlets breaking the pale mass
t1.append('<path d="M60 178 C110 170,180 180,250 174 C200 186,110 188,66 184 Z" fill="#33405f"/>')
t1.append('<path d="M20 200 C90 192,190 202,270 196 C200 210,80 212,26 206 Z" fill="#33405f"/>')
t1.append('<path d="M0 196 C60 190,140 200,220 194 C160 206,60 208,0 204 Z" fill="#46557a"/>')
t1.append('<path d="M30 182 C110 174,210 184,282 178 C220 190,100 192,38 188 Z" fill="#c2a86e"/>')
t1.append('<path d="M130 200 C190 194,250 200,292 196 C240 208,160 210,138 206 Z" fill="#c2a86e"/>')
# right swirl mass
t1.append('<path d="M380 190 C322 202,276 244,260 314 C250 366,264 422,304 472 L380 472 Z" fill="#24404c"/>')
t1.append('<path d="M380 214 C334 228,298 264,286 322 C278 368,290 420,322 472 L380 472 Z" fill="#2e4c50"/>')
t1.append('<path d="M380 252 C348 266,326 300,320 348 C316 392,330 436,352 472 L380 472 Z" fill="#3c5a58"/>')
# bridge deck
t1.append('<path d="M0 236 L44 210 L196 472 L0 472 Z" fill="#8a7355"/>')
t1.append('<path d="M0 300 L90 472 L0 472 Z" fill="#7a6448"/>')
# railing band (behind figure, over water/deck right)
t1.append('<path d="M30 194 L380 368 L380 472 L300 472 L150 330 L44 238 Z" fill="#4a3423"/>')
t1.append('<path d="M30 194 L380 368 L380 384 L36 212 Z" fill="#c98a3a"/>')
t1.append('<path d="M52 238 L330 420 L330 438 L60 262 Z" fill="#5d4030"/>')
for x,y in [(70,246),(118,278),(300,392)]:
    t1.append(f'<path d="M{x} {y} L{x+4} {y+52}" stroke="#3a281a" stroke-width="7"/>')
# distant figures
t1.append('<path d="M12 186 C12 172,30 170,31 186 L29 240 L16 240 Z" fill="#2e3040"/>')
t1.append('<path d="M37 184 C38 168,57 168,57 186 L54 254 L41 254 Z" fill="#262838"/>')
FIG_START=len(t1)
# main figure robe: narrow torso, sloping shoulders
t1.append('<path d="M166 472 C162 412,158 362,166 330 C172 314,186 322,197 330 C208 322,222 314,228 330 C236 362,232 412,228 472 Z" fill="#2a2a34"/>')
t1.append('<path d="M186 472 C184 414,183 368,189 334 L205 334 C210 372,210 424,208 472 Z" fill="#38384a"/>')
# upper arms (dark sleeves) stay below shoulders, narrow, behind palms
t1.append('<path d="M170 396 C162 372,160 348,166 330 L178 336 C172 356,174 378,180 394 Z" fill="#23232e"/>')
t1.append('<path d="M224 396 C232 372,234 348,228 330 L216 336 C222 356,220 378,214 394 Z" fill="#23232e"/>')
# head: skull dome, concave temples, narrow jaw to pointed chin
t1.append('<path d="M197 234 C213 234,222 244,220 256 C219 264,213 268,212 278 C211 288,214 296,211 307 C207 321,202 334,197 334 C192 334,187 321,183 307 C180 296,183 288,182 278 C181 268,175 264,174 256 C172 244,181 234,197 234 Z" fill="#c2ab7c"/>')
# temple/cheek dark sides inside face edge
t1.append('<path d="M181 246 C176 254,176 264,180 274 C181 288,180 300,184 312 C186 318,189 322,190 318 C187 300,186 272,188 254 C188 247,184 243,181 246 Z" fill="#9a8256"/>')
t1.append('<path d="M213 246 C218 254,218 264,214 274 C213 288,214 300,210 312 C208 318,205 322,204 318 C207 300,208 272,206 254 C206 247,210 243,213 246 Z" fill="#9a8256"/>')
# palms+forearms pale near face tone, pressed over cheeks, tapering to elbows
t1.append('<path d="M178 342 C174 334,172 324,176 314 C172 300,171 282,175 266 C177 257,184 255,186 263 C185 282,186 302,189 316 C188 328,184 340,178 342 Z" fill="#c8b183"/>')
t1.append('<path d="M216 342 C220 334,222 324,218 314 C222 300,223 282,219 266 C217 257,210 255,208 263 C209 282,208 302,205 316 C206 328,210 340,216 342 Z" fill="#c8b183"/>')
# finger grooves on palms
for gx in [178,182]:
    t1.append(f'<path d="M{gx} 264 C{gx-2} 284,{gx-1} 304,{gx+1} 318" fill="none" stroke="#8a744e" stroke-width="1.6"/>')
for gx in [216,212]:
    t1.append(f'<path d="M{gx} 264 C{gx+2} 284,{gx+1} 304,{gx-1} 318" fill="none" stroke="#8a744e" stroke-width="1.6"/>')
# face fixed
FACE=[]
FACE.append('<ellipse cx="187" cy="280" rx="3.4" ry="4.4" fill="#dcc9a0"/><ellipse cx="207" cy="280" rx="3.4" ry="4.4" fill="#dcc9a0"/>')
FACE.append('<circle cx="187" cy="281" r="1.5" fill="#4a3a28"/><circle cx="207" cy="281" r="1.5" fill="#4a3a28"/>')
FACE.append('<path d="M194 294 L200 294 L197 299 Z" fill="#8a744e"/>')
FACE.append('<ellipse cx="197" cy="310" rx="5" ry="9" fill="#5d4a34"/>')
FACE.append('<ellipse cx="197" cy="310" rx="2.8" ry="6" fill="#2e2418"/>')
t1+=FACE
# right frame strip
t1.append('<rect x="356" y="0" width="24" height="472" fill="#9a5548"/>')
t1.append('<rect x="356" y="0" width="5" height="472" fill="#7d4238"/>')
tier1=svg("".join(t1))

# ---------- tier 2: tier1 + detail strokes ----------
t2=list(t1[:FIG_START])
def line(d,c,w=2.2,op=0.75,dash=None):
    da=f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"{da}/>'
# sky streaks
for i,(y,c) in enumerate([(14,"#a85a3a"),(36,"#c49a58"),(56,"#7d4034"),(74,"#c2a05e"),(96,"#8a4630"),(118,"#b08a4c"),(138,"#6e4a3a")]):
    t2.append(line(wave(y,6,i),c,3.2,.8,"46 10"))
# water curves
for i,y in enumerate([226,242,258,276]):
    t2.append(line(f"M60 {y} C110 {y-14},170 {y+4},210 {y-12}","#5a6a96",2.4,.7,"30 8"))
for i in range(5):
    rr=36+i*24
    t2.append(line(f"M{392-rr} {330-rr} C{392-rr*1.25} {330-rr*0.4},{392-rr*1.25} {330+rr*0.5},{392-rr} {330+rr}","#4a6a66" if i%2 else "#7a8a76",2.6,.6,"30 10"))
# deck diagonals
for i in range(6):
    x=8+i*22
    t2.append(line(f"M{x} 300 L{x+70} 472","#6a563e" if i%2 else "#a08660",2.6,.7))
# railing detail
t2.append(line("M44 226 L356 396","#8a5a34",3,.8))
t2.append(line("M60 262 L330 428","#a86a3a",2.4,.7,"40 12"))
# robe folds
for x in [178,190,204,216]:
    t2.append(line(f"M{x} 330 C{x-6} 380,{x+4} 430,{x-2} 470","#1e1e28" if x%2 else "#4a4a5e",3,.8))
# face shading + brows
t2.append(line("M181 271 C184 268,189 268,192 271","#8a744e",2,.8))
t2.append(line("M202 271 C205 268,210 268,213 271","#8a744e",2,.8))
t2.append(line("M176 288 C178 306,185 320,193 326","#a8905e",2.4,.7))
t2.append(line("M218 288 C216 306,209 320,201 326","#a8905e",2.4,.7))
# boats + signature scribble
t2.append(line("M128 182 L146 182 M136 182 L136 174","#5a5a6a",1.8,.8))
t2.append(line("M158 184 L178 184 M168 184 L168 175","#5a5a6a",1.8,.8))
t2.append(line("M14 458 C24 450,34 462,46 454 C54 449,62 458,72 453","#7d3a2c",1.8,.85))
t2+=t1[FIG_START:]
tier2=svg("".join(t2))

# ---------- tier 3: tier2 base + generated strokes ----------
groups={}
def stroke(pts,c,w,fig=False):
    if not fig and any(148<x<250 and y>224 for x,y in pts): return
    pts=[(x+(r()-0.5)*2.4,y+(r()-0.5)*2.4) for x,y in pts]
    d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)
    dash=pick(["7 3","11 4","5 3","14 5","9 6"])
    op=pick([0.35,0.5,0.65,0.8])
    groups.setdefault((c,round(w*(0.7+r()*0.9),1),dash,op),[]).append(d)
def pick(pal): return pal[int(r()*len(pal))%len(pal)]
sky_pal=["#9a5038","#b87a44","#c49a58","#7d4034","#a87c46","#8a4630","#5d3a30"]
for _ in range(1100):  # sky horizontal wavy bands, coarse grain
    y=r()*144; x=r()*370; ln=10+r()*26
    pts=[(x+ln*t/4, y+3*math.sin((x+ln*t/4)/55+y/20)) for t in range(5)]
    stroke(pts,pick(sky_pal),3.2)
wat_pal=["#3a4a72","#55679a","#2c3854","#6a7aa8","#46557a"]
for _ in range(800):  # water flow
    x=40+r()*260; y=196+r()*110; ln=14+r()*30
    pts=[(x+ln*t/4,y-4*t/4+2*math.sin(t+x/30)) for t in range(5)]
    stroke(pts,pick(wat_pal),2.6)
sw_pal=["#3c5a58","#2e4c50","#5a7a70","#24404c","#7a8a76"]
for _ in range(700):  # right swirl arcs
    a=-1.2+r()*2.2; rad=60+r()*130; cx,cy=392,330
    pts=[(cx-rad*math.cos(a+0.06*t),cy+rad*math.sin(a+0.06*t)) for t in range(5)]
    stroke(pts,pick(sw_pal),2.8)
deck_pal=["#8a7355","#6a563e","#a08660","#7a6448"]
for _ in range(600):  # deck diagonal
    x=r()*150; y=260+r()*200; ln=20+r()*36
    pts=[(x+ln*0.45*t/4,y+ln*t/4) for t in range(5)]
    stroke(pts,pick(deck_pal),2.8)
robe_pal=["#2c2c38","#3f3f52","#1e1e28","#4a4258"]
for _ in range(500):  # robe vertical wavy
    x=170+r()*54; y=340+r()*118; ln=16+r()*30
    pts=[(x+3*math.sin(t+y/25),y+ln*t/4) for t in range(5)]
    stroke(pts,pick(robe_pal),2.8,True)
face_pal=["#cdbb8d","#bfa87c","#dccaa0","#b09a68"]
for _ in range(140):  # face ellipse tangent
    a=r()*6.283; d=math.sqrt(r())*0.95
    x=197+20*d*math.cos(a); y=284+38*d*math.sin(a)
    dx,dy=-math.sin(a),math.cos(a); ln=5+r()*7
    stroke([(x,y),(x+dx*ln,y+dy*ln)],pick(face_pal),2.0,True)
rail_pal=["#5d4030","#8a5a34","#3a281a","#a86a3a"]
for _ in range(300):  # railing diagonal
    t=r(); x=40+t*300; y=206+t*180+(r()-0.5)*36; ln=14+r()*24
    stroke([(x,y),(x+ln,y+ln*0.55)],pick(rail_pal),2.6)

defs='<clipPath id="fig"><path d="M150 230 L248 230 L248 472 L150 472 Z"/></clipPath>'
stroke_svg="".join(
 f'<path d="{" ".join(ds)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="{dash}" opacity="{op}"/>'
 for (c,w,dash,op),ds in groups.items())
# fixed face shapes on top
fixed="".join(FACE)
tier3=svg("".join(t2)+stroke_svg+fixed,defs)

for name,content in [("skeleton.svg",skeleton),("tier1.svg",tier1),("tier2.svg",tier2),("tier3.svg",tier3)]:
    open(os.path.join(OUT,name),"w").write(content)
print("strokes",sum(len(v) for v in groups.values()))
