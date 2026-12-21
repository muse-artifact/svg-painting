#!/usr/bin/env python3
"""Girl with a Pearl Earring redraw, guide v18.0.0. Fixed-seed generator."""
import math, os
OUT=os.path.dirname(os.path.abspath(__file__))
s=20261221
def r():
    global s; s=(s*16807)%2147483647; return (s-1)/2147483646
def mix(a,b,t):
    A=[int(a[i:i+2],16) for i in (1,3,5)]; B=[int(b[i:i+2],16) for i in (1,3,5)]
    return '#%02x%02x%02x'%tuple(round(A[i]+(B[i]-A[i])*t) for i in range(3))

# --- measured shapes (canvas 380x450), from skeleton + body construction ---
FACE="M124,146 C140,128 170,120 196,132 C218,143 232,166 234,190 C235,210 228,230 214,244 C198,258 172,264 155,260 C140,256 128,242 122,222 C117,196 117,164 124,146 Z"
FACE_SHADOW="M198,146 C218,158 232,180 234,202 C235,224 226,242 210,252 C198,259 184,262 174,260 C190,232 198,190 198,146 Z"
BLUE="M125,130 C134,100 160,80 196,72 C234,64 272,78 292,104 C302,130 296,168 278,192 C264,206 250,214 242,213 C238,192 224,168 202,152 C176,134 148,126 125,130 Z"
BLUE_DARK="M205,92 C240,92 272,112 288,142 C296,168 288,196 264,210 C252,216 244,216 242,213 C240,180 228,140 205,92 Z"
KNOT="M176,84 C205,58 248,48 276,60 C300,70 310,92 306,118 L292,112 C286,88 262,74 232,72 C210,71 190,76 176,84 Z"
TAIL="M290,100 C304,100 314,112 318,132 C330,200 344,280 358,332 C344,342 318,342 304,335 L290,358 C287,270 287,182 290,100 Z"
TAIL_BLUE="M314,300 C330,306 346,318 356,334 C340,342 316,342 304,336 L292,356 C294,336 302,316 314,300 Z"
TAIL_SHADOW="M314,130 C326,196 340,278 356,334 C346,338 336,340 328,339 C322,268 316,196 314,130 Z"
NECK="M168,254 C186,260 206,256 224,246 C234,252 238,262 234,272 C218,284 198,292 184,294 C176,282 170,268 168,254 Z"
COLLAR="M158,306 C196,282 244,262 294,252 L296,264 C248,275 202,294 168,314 C160,314 156,311 158,306 Z"
GARMENT="M158,306 C198,282 246,262 294,254 C308,318 320,388 330,450 L96,450 C112,396 132,348 158,306 Z"
GARMENT_LIGHT="M150,322 C182,298 214,280 244,269 C236,330 234,392 238,450 L96,450 C110,402 128,358 150,322 Z"
GARMENT_SHADOW="M244,269 C262,263 279,258 294,254 C308,318 320,388 330,450 L238,450 C234,392 236,330 244,269 Z"

DEFS=f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#35301f"/><stop offset=".55" stop-color="#211d13"/><stop offset="1" stop-color="#17130c"/></linearGradient>
<linearGradient id="skin" x1="0" y1="0" x2="1" y2=".25"><stop offset="0" stop-color="#f2d7c4"/><stop offset=".55" stop-color="#e3bda0"/><stop offset="1" stop-color="#b98a68"/></linearGradient>
<linearGradient id="blueg" x1="0" y1="0" x2="1" y2=".6"><stop offset="0" stop-color="#9db9d4"/><stop offset=".5" stop-color="#5d84ad"/><stop offset="1" stop-color="#274b74"/></linearGradient>
<linearGradient id="yellowg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e9d3a2"/><stop offset=".6" stop-color="#c8a869"/><stop offset="1" stop-color="#8f713d"/></linearGradient>
<linearGradient id="garmentg" x1="0" y1="0" x2="1" y2=".4"><stop offset="0" stop-color="#c9a45c"/><stop offset=".55" stop-color="#9a7c42"/><stop offset="1" stop-color="#4c4630"/></linearGradient>
<clipPath id="clipFace"><path d="{FACE}"/></clipPath>
<clipPath id="clipBlue"><path d="{BLUE}"/></clipPath>
<clipPath id="clipTail"><path d="{TAIL}"/></clipPath>
<clipPath id="clipGarment"><path d="{GARMENT}"/></clipPath>
</defs>'''

def features(detail):
    e=[]
    # soft tonal modelling first (no outlines)
    e.append('<ellipse cx="150" cy="200" rx="26" ry="38" fill="#f4ddca" opacity=".5"/>')
    e.append('<path d="M196,150 C216,164 230,188 232,210 C232,232 222,248 206,256 C198,232 196,190 196,150 Z" fill="#9a7050" opacity=".28"/>')
    e.append('<path d="M124,222 C132,242 144,254 158,259 C146,262 132,252 126,238 Z" fill="#c79b78" opacity=".5"/>')
    # eyes: small, lids cover top of iris, iris displaced picture-right (gaze ~3 o'clock viewer)
    e.append('<path d="M124,174 C129,169 137,168 142,171 C142,176 138,179 133,179 C128,179 124,177 124,174 Z" fill="#ded2c0"/>')
    e.append('<path d="M162,178 C168,172 178,171 186,175 C186,181 181,184 175,184 C168,184 162,182 162,178 Z" fill="#e6dac6"/>')
    e.append('<circle cx="137" cy="173" r="3.6" fill="#4a3826"/><circle cx="137" cy="173" r="2" fill="#17100b"/><circle cx="135.8" cy="171.6" r="1" fill="#fff" opacity=".9"/>')
    e.append('<circle cx="180" cy="177" r="4" fill="#4a3826"/><circle cx="180" cy="177" r="2.2" fill="#17100b"/><circle cx="178.6" cy="175.4" r="1.1" fill="#fff" opacity=".9"/>')
    # upper lids as soft shadow bands covering iris tops
    e.append('<path d="M122,172 C128,165 138,163 144,169 C138,166 129,166 124,170 Z" fill="#8a6248" opacity=".65"/>')
    e.append('<path d="M160,176 C167,168 180,166 188,173 C180,169 168,170 163,174 Z" fill="#8a6248" opacity=".65"/>')
    e.append('<path d="M124,180 C130,183 138,183 143,180 M163,185 C170,188 180,188 187,184" fill="none" stroke="#b98a68" stroke-width="1.2" opacity=".55"/>')
    if detail:
        e.append('<path d="M123,161 C131,156 140,156 145,160 M161,163 C171,157 183,157 190,162" fill="none" stroke="#7d5a40" stroke-width="2.2" stroke-linecap="round" opacity=".28"/>')
        e.append('<ellipse cx="133" cy="186" rx="10" ry="4" fill="#d9b294" opacity=".4"/><ellipse cx="175" cy="190" rx="12" ry="4.5" fill="#d9b294" opacity=".35"/>')
    # nose: tonal planes, no contour line
    e.append('<path d="M154,184 C150,196 146,206 143,213 C150,218 160,218 166,214 C160,206 156,195 154,184 Z" fill="#e8c4a6" opacity=".55"/>')
    e.append('<path d="M143,213 C149,219 159,220 166,215 C162,222 149,223 144,218 Z" fill="#96684a" opacity=".38"/>')
    e.append('<ellipse cx="148" cy="216" rx="3" ry="1.8" fill="#7d543c" opacity=".5"/><ellipse cx="161" cy="215" rx="2.6" ry="1.6" fill="#7d543c" opacity=".45"/>')
    if detail:
        e.append('<path d="M157,188 C154,198 151,207 148,212" fill="none" stroke="#f8e8d8" stroke-width="1.6" stroke-linecap="round" opacity=".65"/>')
    # mouth: smaller, slightly parted, soft edges
    e.append('<path d="M132,234 C140,230 152,230 159,235 C155,243 146,246 139,243 C134,241 131,238 132,234 Z" fill="#a9503f"/>')
    e.append('<path d="M134,236 C141,233 151,233 157,236 C151,238 140,238 134,236 Z" fill="#54261f"/>')
    e.append('<path d="M137,244 C143,247 152,246 157,241 C154,247 144,249 138,247 Z" fill="#cf7f6a"/>')
    if detail:
        e.append('<ellipse cx="146" cy="245" rx="4" ry="1.4" fill="#f2c4ae" opacity=".8"/>')
        e.append('<path d="M130,240 C128,244 130,248 134,250" fill="none" stroke="#a97a58" stroke-width="1.3" opacity=".5"/>')
    # ear mostly in shadow, pearl overlaps jaw shadow (not hanging outside)
    e.append('<path d="M230,206 C238,203 244,209 243,218 C242,226 236,230 231,227 C228,220 228,212 230,206 Z" fill="#b0825e"/>')
    e.append('<ellipse cx="237" cy="241" rx="7.5" ry="9" fill="#c9c1b4"/>')
    e.append('<ellipse cx="234" cy="236" rx="2.8" ry="4" fill="#ffffff"/>')
    e.append('<path d="M231,247 C235,251 242,251 245,246 C242,253 234,253 231,247 Z" fill="#efe9dc"/>')
    return ''.join(e)

def base(tier):
    p=[f'<rect width="380" height="450" fill="url(#bg)"/>']
    p.append(f'<path d="{GARMENT}" fill="url(#garmentg)"/>')
    p.append(f'<path d="{GARMENT_SHADOW}" fill="#3d3a2a" opacity=".72"/>')
    p.append('<path d="M158,306 C200,280 248,262 294,254 L288,288 C242,300 200,320 168,348 Z" fill="#d8b96e" opacity=".35"/>')
    p.append(f'<path d="{NECK}" fill="#c99f7c"/>')
    p.append('<path d="M184,294 C202,286 220,276 234,264 L238,278 C222,292 202,300 188,302 Z" fill="#8a684c" opacity=".45"/>')
    p.append(f'<path d="{COLLAR}" fill="#f3efe0"/>')
    p.append(f'<path d="{FACE}" fill="url(#skin)"/>')
    p.append(f'<path d="{FACE_SHADOW}" fill="#a87c5c" opacity=".5"/>')
    p.append(f'<path d="{KNOT}" fill="url(#yellowg)"/>')
    p.append(f'<path d="{BLUE}" fill="url(#blueg)"/>')
    p.append(f'<path d="{BLUE_DARK}" fill="#1f4066" opacity=".22"/>')
    p.append(f'<path d="{TAIL}" fill="url(#yellowg)"/>')
    p.append(f'<path d="{TAIL_SHADOW}" fill="#7d6234" opacity=".22"/>')
    p.append(f'<path d="{TAIL_BLUE}" fill="#7fa3c4"/>')
    if tier>=2:
        # folds / details
        p.append('<g fill="none" stroke-linecap="round">'
          '<path d="M150,96 C180,82 220,78 254,90" stroke="#c7d6e6" stroke-width="3" opacity=".6"/>'
          '<path d="M205,120 C225,140 238,168 242,198" stroke="#17365a" stroke-width="4" opacity=".5"/>'
          '<path d="M180,88 C205,96 228,112 244,134" stroke="#2c5a8c" stroke-width="3" opacity=".22"/>'
          '<path d="M300,140 C302,210 304,290 306,350" stroke="#8f713d" stroke-width="3" opacity=".6"/>'
          '<path d="M318,150 C328,220 338,292 348,332" stroke="#e9d3a2" stroke-width="3" opacity=".35"/>'
          '<path d="M200,66 C232,56 264,62 288,82" stroke="#f4e6c2" stroke-width="3.4" opacity=".8"/>'
          '<path d="M172,318 C190,360 196,406 194,450 M214,300 C224,350 228,402 226,450" stroke="#6d5830" stroke-width="4" opacity=".45"/>'
          '<path d="M252,330 C282,340 306,360 320,388 M258,362 C284,372 304,390 316,414" stroke="#2f2c20" stroke-width="3.4" opacity=".5"/>'
          '<path d="M176,306 C210,284 252,266 290,258" stroke="#d8d2bd" stroke-width="2.4" opacity=".8"/>'
          '</g>')
        p.append('<ellipse cx="150" cy="205" rx="17" ry="24" fill="#eec3ac" opacity=".45"/>')
        p.append('<ellipse cx="182" cy="202" rx="20" ry="26" fill="#e9bda2" opacity=".35"/>')
        p.append('<path d="M128,150 C150,134 184,128 210,140 C186,132 154,136 134,152 Z" fill="#f6e2d0" opacity=".5"/>')
        p.append('<path d="M140,96 C176,76 228,70 266,88 C228,80 180,84 148,102 Z" fill="#b9cfe2" opacity=".45"/>')
        p.append('<path d="M296,120 C306,190 316,272 330,330 L318,334 C306,264 298,192 296,120 Z" fill="#f2dfae" opacity=".4"/>')
        p.append('<path d="M158,306 C200,280 248,262 294,254 L290,280 C244,292 202,312 170,338 Z" fill="#e3c078" opacity=".4"/>')
        p.append('<path d="M120,430 C170,410 240,404 322,424 L326,450 L104,450 Z" fill="#7a6538" opacity=".35"/>')
    p.append(features(tier>=2))
    return ''.join(p)

def strokes():
    groups={}
    def add(clip,color,w,pts):
        d='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)
        groups.setdefault((clip,color,w),[]).append(d)
    # background low-contrast field
    for _ in range(1400):
        x=r()*380; y=r()*450
        if 110<x<365 and 45<y<450 and x>105+ (y-45)*0.05: pass
        c=mix('#2b271b','#1d1911',r())
        add('none',c,0.9,[(x,y),(x+5+r()*6,y+(r()-.5)*2)])
    # face ellipse tangent, invisible granularity
    for _ in range(2600):
        a=r()*2*math.pi; d=math.sqrt(r())*0.97
        x=176+54*d*math.cos(a); y=196+66*d*math.sin(a)
        t=max(0,min(1,(x-120)/110))
        c=mix('#eccdB4'.lower(),'#b98a68',t*0.75+r()*0.12)
        ang=a+math.pi/2; L=2+r()*2.5
        add('clipFace',c,0.55,[(x,y),(x+L*math.cos(ang),y+L*math.sin(ang))])
    # blue scarf tangent-ish diagonal
    for _ in range(1900):
        x=125+r()*175; y=62+r()*155
        t=max(0,min(1,(x-125)/175))
        c=mix('#8fb0cc','#2c537e',t*0.85+r()*0.1)
        ang=0.7+(r()-.5)*.5; L=6+r()*7
        add('clipBlue',c,0.85,[(x,y),(x+L*math.cos(ang),y+L*math.sin(ang))])
    # tail vertical drape
    for _ in range(1200):
        x=290+r()*68; y=100+r()*258
        t=max(0,min(1,(x-290)/68))
        c=mix('#ecd6a6','#7d6234',t*.85+r()*.15) if y<300 else mix('#a9c4dc','#5d84ad',r())
        add('clipTail',c,0.85,[(x,y),(x+(r()-.5)*3,y+8+r()*8)])
    # garment
    for _ in range(2200):
        x=112+r()*220; y=252+r()*198
        t=max(0,min(1,(x-115)/215))
        c=mix('#c2a05c','#4c4630',t*.85+r()*.1)
        ang=1.1+(r()-.5)*.6; L=6+r()*8
        add('clipGarment',c,0.9,[(x,y),(x+L*math.cos(ang),y+L*math.sin(ang))])
    out=[]
    for (clip,color,w),ds in groups.items():
        ca=f' clip-path="url(#{clip})"' if clip!='none' else ''
        out.append(f'<path d="{" ".join(ds)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" opacity=".22"{ca}/>')
    return ''.join(out)

def svg(tier):
    body=base(2 if tier==3 else tier)
    if tier==3:
        # fixed shapes redrawn over strokes: features only (base already has them under strokes)
        body=body+strokes()+features(True)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 450" width="380" height="450">{DEFS}{body}</svg>'

for t in (1,2,3):
    open(os.path.join(OUT,f'tier{t}.svg'),'w').write(svg(t))
print('done')
