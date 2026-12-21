#!/usr/bin/env python3
"""Giorgione The Tempest, guide 18.0.0 tiers, review-fix revision.
Skeleton positions unchanged; tier1 forms rebuilt, tier3 strokes clipped per region.
Fixed seed, static SVG out."""
import math, os
OUT=os.path.expanduser('~/workspace/the-tempest-v18-tiers')
W,H=380,425
_s=20261222
def r():
    global _s; _s=(_s*16807)%2147483647; return (_s-1)/2147483646
def P(d,fill,op=None,extra=''):
    o=f' opacity="{op}"' if op else ''
    return f'<path d="{d}" fill="{fill}"{o}{extra}/>'
def L(d,stroke,w=1.5,op=None):
    o=f' opacity="{op}"' if op else ''
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{o}/>'
def E(cx,cy,rx,ry,fill,op=None,rot=0):
    o=f' opacity="{op}"' if op else ''
    t=f' transform="rotate({rot} {cx} {cy})"' if rot else ''
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{o}{t}/>'
def R(x,y,w,h,fill,op=None):
    o=f' opacity="{op}"' if op else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{o}/>'

# region paths reused for tier3 clipping
SKY='M0 0 L380 0 L380 184 L0 184Z'
RIVER='M158 188 L236 188 L250 204 L238 224 L206 248 L150 256 L116 240 L128 210Z'
GRASS='M0 184 L380 184 L380 425 L0 425Z'
ROCK='M98 400 C96 362 118 332 158 320 C196 310 244 314 282 330 C310 342 326 364 320 386 C314 402 292 408 258 410 L126 410 C108 408 99 406 98 400Z'
FOLIAGE_L='M8 150 C-2 96 8 40 34 22 C44 6 70 2 92 10 C118 2 142 20 140 44 C156 62 148 92 128 102 C140 126 118 148 94 140 C84 158 58 158 48 142 C30 154 12 156 8 150Z'
FOLIAGE_R='M238 96 C232 52 258 18 292 8 C306 -4 340 -2 356 12 C382 18 392 48 378 68 C392 92 376 118 352 120 C356 144 332 158 314 144 C298 160 272 150 270 130 C250 128 240 114 238 96Z'
BUSH_R='M282 320 C272 262 292 208 330 192 C360 192 380 222 380 268 L380 352 L306 352 C290 344 284 334 282 320Z'
BUSH_M='M198 326 C198 292 222 264 254 262 C282 264 296 288 288 312 C274 334 214 340 198 326Z'
SOLDIER='M12 214 C24 206 42 210 48 224 L54 250 C64 262 66 284 58 300 L50 306 L52 344 L48 408 L36 408 L34 350 L28 318 L22 352 L24 408 L12 408 L12 344 L8 300 C2 268 4 232 12 214Z'
WOMAN='M282 218 C298 212 312 224 314 240 L330 258 C340 282 336 308 322 322 L330 354 L318 358 L302 326 L268 334 L232 336 L230 326 L262 306 L262 282 C264 254 270 228 282 218Z'

DEFS=f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#2b574b"/><stop offset=".55" stop-color="#5d8d84"/><stop offset="1" stop-color="#9db8a8"/></linearGradient>
<linearGradient id="grass" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#8a8a4c"/><stop offset="1" stop-color="#56562e"/></linearGradient>
<linearGradient id="skin" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#eec9a8"/><stop offset="1" stop-color="#b98a64"/></linearGradient>
<linearGradient id="skin2" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#d9ae84"/><stop offset="1" stop-color="#9c7250"/></linearGradient>
<linearGradient id="rock" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#8a6c48"/><stop offset=".6" stop-color="#5c4630"/><stop offset="1" stop-color="#33281e"/></linearGradient>
<linearGradient id="cloth" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#f2ecdd"/><stop offset="1" stop-color="#c9bda6"/></linearGradient>
<clipPath id="c-sky"><path d="{SKY}"/></clipPath>
<clipPath id="c-river"><path d="{RIVER}"/></clipPath>
<clipPath id="c-grass"><path d="{GRASS}"/></clipPath>
<clipPath id="c-rock"><path d="{ROCK}"/></clipPath>
<clipPath id="c-fol-l"><path d="{FOLIAGE_L}"/></clipPath>
<clipPath id="c-fol-r"><path d="{FOLIAGE_R}"/></clipPath>
<clipPath id="c-bush-r"><path d="{BUSH_R}"/></clipPath>
<clipPath id="c-bush-m"><path d="{BUSH_M}"/></clipPath>
<clipPath id="c-soldier"><path d="{SOLDIER}"/></clipPath>
<clipPath id="c-woman"><path d="{WOMAN}"/></clipPath>
</defs>'''

def canopy(cx,cy,rx,ry,base,hi,seed_n=14):
    """Irregular scalloped canopy outline (single path) + inner shade mass."""
    def blob(scale,fill,op):
        pts=[]
        n=18
        for i in range(n):
            a=2*math.pi*i/n
            jitter=0.72+r()*0.42
            pts.append((cx+rx*scale*jitter*math.cos(a),cy+ry*scale*jitter*math.sin(a)))
        d=f'M{pts[0][0]:.0f} {pts[0][1]:.0f} '
        for i in range(n):
            p=pts[i]; q=pts[(i+1)%n]
            mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2
            # bulge outward for scalloped leaf edge
            bx=cx+(mx-cx)*1.12; by=cy+(my-cy)*1.12
            d+=f'Q{bx:.0f} {by:.0f} {q[0]:.0f} {q[1]:.0f} '
        return P(d+'Z',fill,op)
    return [blob(1.0,base,0.96),blob(0.72,hi,0.55),blob(0.45,base,0.5)]

def base(detail=1):
    s=[DEFS, R(0,0,W,H,'url(#sky)')]
    # ---- storm cloud mass; lightning issues from its underside ----
    s.append(P('M132 100 C138 60 170 34 204 38 C220 24 250 28 264 46 C290 52 300 80 286 102 C274 124 240 132 216 120 C194 136 156 128 144 112 C134 108 130 106 132 100Z','#335e4f',.95))
    s.append(P('M158 94 C172 62 204 48 230 56 C254 52 274 72 264 94 C250 114 214 116 196 105 C174 110 156 104 158 94Z','#274c40',.9))
    s.append(P('M156 112 C184 100 222 100 244 110 C226 122 186 124 166 118Z','#4c7a6a',.55))
    s.append(L('M240 84 L228 102 L235 103 L222 124 L214 136','#f6efce',1.7))  # lightning from cloud
    s.append(L('M240 84 L228 102 L235 103 L222 124 L214 136','#fffbe8',0.7))
    # distant city
    s.append(P('M104 178 L104 164 L118 164 L118 156 Q126 146 134 156 L134 166 L150 160 L150 178Z','#cfc0a8'))
    s.append(R(152,150,26,30,'#d8c8ae')); s.append(R(186,140,24,42,'#cbb894'))
    s.append(R(128,152,7,26,'#c4b498'))
    s.append(P('M150 178 L186 166 L186 178Z','#bfb096'))
    # left building with arches
    s.append(P('M0 118 L66 118 L66 216 L0 216Z','#a8906e'))
    s.append(P('M0 118 L66 118 L66 130 L0 130Z','#c0aa84'))
    for ax in (4,36):
        s.append(P(f'M{ax} 216 L{ax} 158 Q{ax+14} 140 {ax+28} 158 L{ax+28} 216 L{ax+21} 216 L{ax+21} 162 Q{ax+14} 150 {ax+7} 162 L{ax+7} 216Z','#8a7454'))
        s.append(E(ax+14,156,6,6,'#cbb894',.7))
    # right tower + far building
    s.append(P('M242 200 L242 128 L252 116 L282 116 L282 200Z','#b0946e'))
    s.append(P('M238 128 L256 108 L286 112 L282 122 L248 122Z','#6c5638'))
    s.append(P('M242 200 L242 150 L258 150 L258 200Z','#cdb894'))
    s.append(P('M356 66 L380 66 L380 168 L356 168Z','#b0946e'))
    # mid trees behind bridge (irregular)
    s+=canopy(208,166,36,20,'#5c6634','#7d8a4c',26)
    s+=canopy(130,158,20,30,'#6c7a42','#93a05c',22)
    # ground / meadow
    s.append(P(GRASS,'url(#grass)'))
    s.append(P('M66 182 L150 182 L136 218 L68 224Z','#c8a050'))
    s.append(P('M150 236 C190 228 240 230 272 222 L286 252 C240 266 180 262 152 250Z','#7d8446',.8))
    # ---- river: longitudinal channel receding under bridge, near end wider ----
    s.append(P(RIVER,'#16303a'))
    s.append(P('M164 195 L228 194 L240 206 L230 222 L202 242 L156 248 L128 234 L138 210Z','#26505c',.7))
    s.append(P('M132 228 L214 226 L198 244 L152 250 L124 238Z','#0e242e',.75))
    s.append(L('M170 204 L224 202','#3d6a74',1.2,.6))
    s.append(L('M152 218 L222 215','#3d6a74',1.2,.5))
    # grassy banks overlapping channel edges: left bank recedes, right bank diagonal to foreground
    s.append(P('M102 194 C124 188 144 194 150 206 L128 214 L118 242 L100 248 L92 220Z','#6c7038'))
    s.append(P('M238 190 C260 194 274 208 276 226 L238 252 L206 256 L236 226 L248 206Z','#6c7038'))
    s.append(P('M104 244 C140 258 190 260 226 248 L240 262 C196 276 138 272 108 258Z','#757c3e'))
    # bridge over river; piers stand in water
    s.append(R(122,180,168,5,'#8a6c42'))
    for bx in (146,172,204,228):
        s.append(R(bx,185,9,34,'#4c3a26'))
        s.append(P(f'M{bx} 219 L{bx+9} 219 L{bx+7} 236 L{bx+2} 236Z','#0e242c',.85))
    # ---- left tall trees: slender trunks, branching, broken canopy ----
    s.append(P('M60 224 C58 176 58 128 64 84 L70 84 C70 132 70 180 72 224Z','#4c4030'))
    s.append(P('M84 228 C84 182 86 136 90 96 L95 96 C94 142 94 186 96 228Z','#55462e'))
    s.append(L('M66 110 C54 92 44 78 34 66','#4c4030',2.4))
    s.append(L('M90 104 C102 84 114 68 128 56','#55462e',2.2))
    s.append(L('M64 84 C60 62 58 44 60 28','#4c4030',2))
    s+=canopy(88,66,56,62,'#3f4e2a','#66763e',46)
    s+=canopy(34,84,28,54,'#374626','#55663a',30)
    # ---- right big tree: cropped canopy, forked trunk ----
    s.append(P('M304 218 C300 168 300 120 308 76 L320 76 C322 124 324 172 326 218Z','#453a28'))
    s.append(L('M312 96 C296 76 282 60 266 48','#453a28',3))
    s.append(L('M318 88 C334 66 350 50 366 40','#453a28',2.6))
    s.append(L('M310 130 C298 116 288 104 278 96','#453a28',2))
    s+=canopy(312,62,74,64,'#3a4828','#5f6f3c',52)
    # bushes
    s.append(P(BUSH_R,'#42502e'))
    s+=canopy(338,258,44,62,'#3c4c2a','#5c6c3a',36)
    s.append(P(BUSH_M,'#4c5c34'))
    s+=canopy(242,298,44,34,'#46562e','#66763e',30)
    s.append(P('M0 300 L0 196 C22 188 44 202 50 226 C70 232 76 262 62 282 C66 306 40 322 18 314 L0 320Z','#46522e'))
    s+=canopy(30,258,34,58,'#3e4e2a','#5c6c3a',30)
    # pedestal + broken columns
    s.append(P('M70 254 L156 254 L156 306 L70 306Z','#a07a5e'))
    s.append(P('M66 246 L160 246 L160 256 L66 256Z','#d8ccb8'))
    s.append(P('M100 246 L100 204 Q107 198 114 204 L114 246Z','#cfc4b0'))
    s.append(P('M114 246 L114 210 Q119 206 122 210 L122 246Z','#b8a98e'))
    s.append(P('M148 306 L176 306 L176 320 L148 320Z','#96755a'))
    # foreground rock + dirt
    s.append(P(ROCK,'url(#rock)'))
    s.append(P('M196 408 C192 366 210 336 240 330 C268 336 278 372 270 408Z','#7d5f3c',.8))
    s.append(P('M0 425 L0 404 C90 396 200 402 300 398 C340 396 366 390 380 386 L380 425Z','#c09a68'))
    s.append(P('M70 425 C76 402 120 394 168 398 C200 402 214 414 210 425Z','#2c2620',.85))
    s+=soldier()
    s+=woman()
    if detail>=2:
        s+=details()
    return s

def soldier():
    """Side-turned, looking right toward woman; staff in left hand, right hand on hip."""
    s=[]
    s.append(L('M13 202 L5 416','#a87c4c',2.4))                      # staff
    # legs: near leg lit, far leg in shadow, knees + calves
    s.append(P('M17 318 C16 346 16 374 17 400 L29 400 C29 372 30 344 31 320Z','url(#skin)'))
    s.append(P('M35 320 C35 348 36 374 38 400 L50 400 C50 372 49 344 47 318Z','url(#skin2)'))
    s.append(P('M14 400 L30 400 L34 409 L12 409Z','#2c2018'))
    s.append(P('M36 400 L52 400 L56 409 L34 409Z','#2c2018'))
    # patterned shorts to mid-thigh
    s.append(P('M15 292 L50 290 L52 322 L38 324 L33 304 L27 324 L14 320Z','#8a5c50'))
    # torso turned: white shirt front, red jacket over shoulders
    s.append(P('M18 248 C28 242 42 243 48 252 L50 294 L18 296 C15 278 15 260 18 248Z','#e8e0d0'))
    s.append(P('M18 248 C10 254 5 272 6 292 L15 292 C15 274 16 258 20 250Z','#7d2e3a'))   # jacket left flap
    # right arm akimbo: sleeve out to elbow, forearm back to hip
    s.append(P('M44 248 C58 252 68 264 68 278 C68 292 58 300 46 301 L43 288 C51 286 56 282 55 273 C54 263 49 255 42 252Z','#8a3440'))
    s.append(P('M46 288 C42 294 40 298 41 302 L50 300 C49 295 48 291 46 288Z','url(#skin)'))  # hand on hip
    # left arm down to staff
    s.append(P('M10 268 L18 266 L16 300 L8 302Z','#ddd2c2'))
    s.append(E(11,308,4.5,7,'url(#skin)'))
    # head in profile looking right: hair mass behind, face plane + nose to right
    s.append(P('M30 246 L40 246 L41 256 L29 256Z','url(#skin2)'))       # neck
    s.append(P('M24 218 C34 212 44 218 45 230 L49 236 L44 239 C45 246 40 252 33 252 C25 251 20 244 20 234 C20 226 21 221 24 218Z','url(#skin)'))
    s.append(P('M19 236 C15 222 22 210 34 208 C44 208 50 216 48 226 C44 218 36 215 29 218 C23 221 21 228 22 240 C20 240 19 238 19 236Z','#2e2118'))  # hair
    s.append(P('M19 236 C18 246 20 254 25 258 L28 246 C24 243 21 240 19 236Z','#2e2118'))  # hair fall behind
    return s

def woman():
    """Seated, cradling nursing baby; white cloth over shoulder draping to ground right."""
    s=[]
    # white cloth behind, draping down right side to ground folds
    s.append(P('M304 240 C320 246 330 262 331 284 C340 298 354 304 364 300 C368 312 360 326 348 328 L352 340 C340 341 330 334 326 324 C318 328 308 324 305 314 C309 290 308 264 304 240Z','url(#cloth)'))
    s.append(P('M322 322 C336 314 354 316 364 326 C356 338 338 340 326 332Z','#d8cdb6'))
    # seated weight: buttock grounded at y~314 on bank edge
    s.append(P('M288 282 C306 276 326 286 330 302 C331 314 320 320 304 319 C290 317 282 300 288 282Z','url(#skin)'))
    # far leg: thigh to knee (320,318), shin down to ankle (328,348), foot flat
    s.append(P('M306 298 C316 304 322 310 324 318 L312 324 C306 316 302 306 306 298Z','url(#skin2)'))
    s.append(P('M314 320 C320 330 324 340 326 348 L316 350 C312 340 310 329 314 320Z','url(#skin2)'))
    s.append(P('M314 348 L330 347 L333 355 L316 356Z','url(#skin)'))
    # near leg segmented: hip(312,296) -> knee(274,300) thigh, knee -> ankle(246,330) shin
    s.append(P('M318 286 C304 282 286 286 276 294 C270 300 272 308 282 310 C298 312 314 306 320 296Z','url(#skin)'))
    s.append(E(274,301,8,7,'url(#skin)'))                              # knee
    s.append(P('M270 296 C262 306 254 318 248 328 L258 334 C264 324 270 312 276 304Z','url(#skin)'))
    s.append(P('M248 326 L232 334 L234 341 L252 336Z','url(#skin)'))   # foot
    s.append(L('M282 308 C296 312 310 308 318 300','#a87c58',1.3,.6))  # thigh underside
    # hip + torso nude, leaning slightly
    s.append(P('M292 262 C308 258 324 268 328 284 C330 300 320 312 304 312 C290 310 282 296 284 280 C285 271 287 265 292 262Z','url(#skin)'))
    s.append(P('M284 238 C296 232 310 238 314 252 C316 266 308 278 296 278 C286 276 279 264 280 252 C281 245 282 241 284 238Z','url(#skin)'))
    s.append(E(300,262,7,8,'url(#skin)'))                              # breast
    # cloth over left shoulder, hanging front edge
    s.append(P('M294 234 C310 234 324 246 328 264 L312 272 C306 254 298 242 288 238Z','url(#cloth)'))
    s.append(P('M312 272 L328 264 C330 278 328 292 322 302 L312 296 C314 288 314 280 312 272Z','#e2d8c4'))
    # encircling arm under baby: shoulder down, forearm supports baby from below
    s.append(P('M312 248 C316 262 314 276 306 286 C296 294 282 296 272 292 L276 283 C288 286 298 282 303 272 C306 263 306 254 304 246Z','url(#skin)'))
    s.append(E(270,290,6,4,'url(#skin)',None,-15))                     # supporting hand
    # baby across lap: body mass left, head distinct and pressed to breast at (300,262)
    s.append(P('M264 288 C266 276 278 269 290 272 C296 280 292 290 282 292 C272 293 263 293 264 288Z','#f0cdaa'))
    s.append(P('M270 290 C278 296 292 296 300 290 L296 298 C286 302 274 299 270 294Z','#e2b98e'))  # baby legs on thigh
    s.append(E(297,264,8.5,8.5,'#f2cfa8'))                             # baby head at breast
    s.append(P('M289 259 C294 253 302 254 305 260 C299 257 293 257 289 261Z','#8a6844'))  # baby hair
    s.append(L('M288 258 C284 264 284 271 288 276','#8a5c3c',1.6,.9))  # head/body boundary
    s.append(L('M266 292 C280 298 298 297 308 289','#8a5c3c',1.8,.9))  # baby/thigh boundary
    s.append(L('M272 278 C280 272 290 271 296 275','#a87c58',1.2,.7))  # baby back line
    # head tilted down-left, hair with cloth band
    s.append(P('M288 244 L298 242 L300 252 L289 254Z','url(#skin2)'))
    s.append(P('M280 224 C288 214 302 214 307 224 C311 234 306 246 297 248 C288 249 281 241 280 232Z','url(#skin)'))
    s.append(P('M279 228 C279 216 289 209 299 212 C307 215 310 224 308 232 C304 222 296 218 289 220 C283 222 281 226 282 234Z','#7d5c3a'))
    s.append(P('M282 216 C292 210 304 213 308 222 L304 226 C297 219 289 218 284 221Z','#e8e0cc'))  # head cloth
    return s

def details():
    s=[]
    for (x,y) in [(250,140),(266,146),(352,92),(366,92),(250,176)]:
        s.append(R(x,y,6,10,'#4c3c2a'))
    s.append(L('M242 150 L282 150','#7d6444',2)); s.append(L('M0 132 L66 132','#7d6444',2))
    for x in range(126,288,12): s.append(L(f'M{x} 180 L{x} 185','#6c5232',1))
    s.append(L('M146 230 q46 6 100 0','#3d6a74',1.4,.6))
    # foliage dabs, sparse
    cols=['#6c7a40','#87914c','#3a4826','#a8a45c']
    for (cx,cy,rx,ry,n) in [(88,66,52,58,30),(312,62,68,58,36),(338,258,40,56,22),(242,298,40,30,16),(30,258,30,52,16),(208,166,32,18,10)]:
        for _ in range(n):
            a=r()*6.283; d=math.sqrt(r())
            x=cx+rx*d*math.cos(a); y=cy+ry*d*math.sin(a)
            if 218<x<372 and 202<y<366: continue   # keep dabs off woman/cloth
            if x<74 and y>196: continue
            s.append(E(round(x,1),round(y,1),round(2+r()*3.6,1),round(1.4+r()*2.6,1),cols[int(r()*4)],.3))
    for _ in range(30):
        x=80+r()*130; y=258+r()*140
        s.append(L(f'M{x:.0f} {y:.0f} q2 -7 5 -9','#6c7038',1,.6))
    for y in range(262,304,8): s.append(L(f'M72 {y} L154 {y}','#84644c',.8,.55))
    s.append(L('M108 206 L108 244','#a89a80',3))
    s.append(L('M150 340 q30 -12 62 -6','#a8845c',2,.65))
    s.append(L('M226 352 q14 10 10 30','#3a2c1e',1.6,.75))
    s.append(L('M238 330 q10 -14 24 -16','#2e2418',1.2,.75))
    # soldier: profile eye hint, shirt folds, shorts pattern, jacket shade
    s.append(E(40,231,1.3,1.6,'#4c3424')); s.append(L('M40 243 q3 1 5 0','#8a5c44',1))
    s.append(L('M27 254 q2 20 0 38','#b8ac96',1.3)); s.append(L('M41 254 q-2 20 0 36','#b8ac96',1.3))
    for _ in range(8):
        x=17+r()*32; y=295+r()*24; s.append(E(round(x,1),round(y,1),1.7,1.3,'#c8a078',.4))
    # woman: face hint only (below portrait threshold), cloth folds, thigh shade
    s.append(E(289,233,1.2,1.6,'#4c3424')); s.append(E(297,233,1.2,1.6,'#4c3424'))
    s.append(L('M290 243 q3 2 6 0','#9c5c4c',1.1))
    s.append(L('M306 248 q10 10 12 26','#c9bda6',1.5))
    s.append(L('M330 292 q14 12 26 12','#c9bda6',1.4))
    s.append(L('M336 314 q10 8 22 8','#b8a98e',1.3))
    s.append(L('M282 300 q20 8 40 2','#a87c58',1.3,.65))
    s.append(E(300,267,1.1,1.4,'#4c3424'))
    # foreground plant stems beside (not over) woman's legs
    for bx in (224,344):
        s.append(L(f'M{bx} 362 q-4 -30 4 -54','#3c4626',1.1,.75))
        for _ in range(6):
            y=314+r()*44; x=bx-6+r()*12
            s.append(E(round(x,1),round(y,1),2.2,1.4,'#46522c',.75))
    for _ in range(36):
        s.append(E(round(220+r()*155,1),round(398+r()*24,1),1.6,1,'#9c7648',.65))
    return s

def strokes():
    """Tier3 invisible granularity: low contrast, direction follows form, clipped per region."""
    groups={}
    def add(clip,d,color,w,op):
        groups.setdefault((clip,color,w,op),[]).append(d)
    # sky horizontal wavy, very low contrast
    for _ in range(1300):
        x=r()*380; y=r()*182; ln=9+r()*14
        c=['#356354','#4c7d70','#6d9a8e','#87aca0'][min(3,int(y/48))]
        add('c-sky',f'M{x:.0f} {y:.0f} q{ln/2:.0f} {r()*2.4-1.2:.1f} {ln:.0f} 0',c,.8,.13)
    # foliage short diagonal dabs inside canopies/bushes
    for clip,(cx,cy,rx,ry,n) in [('c-fol-l',(88,66,56,62,650)),('c-fol-r',(312,62,74,64,750)),
                                 ('c-bush-r',(338,258,46,62,450)),('c-bush-m',(242,298,46,34,320))]:
        for _ in range(n):
            a=r()*6.283; d=math.sqrt(r()); x=cx+rx*d*math.cos(a); y=cy+ry*d*math.sin(a)
            if 218<x<372 and 202<y<366: continue
            if x<74 and y>196: continue
            c=['#4c5c30','#64743e','#7d8a4a','#39482a'][int(r()*4)]
            add(clip,f'M{x:.0f} {y:.0f} l{2.5+r()*4:.0f} {r()*3-1.5:.0f}',c,.85,.2)
    # grass short verticals following ground; keep off figure areas
    placed=0
    while placed<1100:
        x=r()*380; y=188+r()*214
        if x<74 and y>196: continue            # soldier zone
        if 218<x<372 and 202<y<366: continue   # woman+baby zone
        c=['#7d7d42','#94904e','#5f6334','#a8a05c'][int(r()*4)]
        add('c-grass',f'M{x:.0f} {y:.0f} q.8 -4 2.4 -6',c,.75,.13)
        placed+=1
    # river horizontal
    for _ in range(240):
        x=130+r()*138; y=196+r()*36; ln=8+r()*15
        add('c-river',f'M{x:.0f} {y:.0f} l{ln:.0f} 0',['#1d3d48','#2c545e','#12262e'][int(r()*3)],.9,.3)
    # rock contour-following arcs
    for _ in range(460):
        x=104+r()*212; y=320+r()*86
        add('c-rock',f'M{x:.0f} {y:.0f} q{4+r()*6:.0f} {-2-r()*2:.0f} {8+r()*10:.0f} {-1:.0f}',['#6c5236','#86664a','#4c3a28'][int(r()*3)],.9,.24)
    # figures: no stroke overlay (invisible granularity; spots read as dirt on skin/cloth)
    s=[]; total=0
    for (clip,color,w,op),ds in groups.items():
        total+=len(ds)
        s.append(f'<path d="{" ".join(ds)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" clip-path="url(#{clip})"/>')
    return s,total

def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'+"\n".join(body)+"\n</svg>\n"

def skeleton():
    lines=[
      ('left-trees-building','M0 216 L0 118 L66 118 C52 70 70 12 104 4 C140 12 148 76 122 118 L94 226'),
      ('right-tree','M238 108 C232 40 290 0 344 2 C384 14 386 92 352 122 C338 160 322 190 318 214'),
      ('city-bridge-horizon','M104 182 L288 182'),
      ('river','M128 196 L262 192 C272 220 240 244 188 244 C146 242 122 218 128 196Z'),
      ('right-tower','M242 200 L242 122 L282 116 L282 200'),
      ('pedestal-columns','M100 204 L114 204 L114 246 L160 246 L160 306 L70 306 L70 246 L100 246Z'),
      ('soldier-envelope','M14 202 L8 414 M20 214 C44 208 62 240 62 300 L52 364 L14 364 C2 300 4 244 20 214Z'),
      ('woman-envelope','M282 216 C312 214 336 244 334 282 C352 296 368 306 368 318 C350 338 322 330 326 356 L314 356 C300 330 262 332 226 332 L240 318 C266 306 268 262 282 216Z'),
      ('rock','M96 398 C100 344 150 316 214 316 C278 318 324 344 322 378 C318 402 292 410 240 410 L120 410Z'),
      ('foreground-dirt','M0 404 C110 394 280 400 380 386'),
    ]
    s=[R(0,0,W,H,'#e8e4da')]
    for name,d in lines:
        s.append(f'<path id="{name}" d="{d}" fill="none" stroke="#20406c" stroke-width="2"/>')
    body=[
      ('soldier-dynamic','M33 218 L34 300 L32 362'),
      ('soldier-head','M22 232 a11 14 0 1 0 22 0 a11 14 0 1 0 -22 0'),
      ('soldier-torso','M16 244 L50 244 L52 298 L16 298Z'),
      ('soldier-arm-staff','M16 252 L8 310'),
      ('soldier-arm-hip','M50 252 L60 296'),
      ('soldier-legs','M22 300 L20 358 M44 300 L44 358'),
      ('woman-dynamic','M292 218 C296 252 300 286 306 320'),
      ('woman-head','M282 232 a10 13 0 1 0 20 0 a10 13 0 1 0 -20 0'),
      ('woman-torso','M284 240 L316 244 L318 284 L282 284Z'),
      ('woman-hips-thigh','M272 284 C296 272 326 282 330 302 C320 322 284 322 272 304Z'),
      ('woman-arm','M306 258 C296 274 282 282 270 280'),
      ('woman-leg-extended','M288 308 L238 326'),
      ('woman-leg-down','M306 310 L320 350'),
      ('baby-mass','M273 266 a11 10 0 1 0 22 0 a11 10 0 1 0 -22 0'),
    ]
    for name,d in body:
        s.append(f'<path id="{name}" d="{d}" fill="none" stroke="#a03a2c" stroke-width="1.6" opacity="0.85"/>')
    return svg(s)

def main():
    t1=base(1); t2=base(2)
    st,n=strokes()
    t3=base(2)+st
    # fixed shapes back on top: lightning + face hints
    t3+=[L('M240 84 L228 102 L235 103 L222 124 L214 136','#f6efce',1.7),
         E(289,233,1.2,1.6,'#4c3424'),E(297,233,1.2,1.6,'#4c3424'),
         E(40,231,1.3,1.6,'#4c3424')]
    for name,body in [('skeleton',None),('tier1',t1),('tier2',t2),('tier3',t3)]:
        txt=skeleton() if name=='skeleton' else svg(body)
        open(os.path.join(OUT,name+'.svg'),'w').write(txt)
        sub=txt.count('<path')+txt.count('<ellipse')+txt.count('<rect')
        print(name,'elements',sub,'bytes',len(txt))
    print('tier3 stroke subpaths',n)
if __name__=='__main__': main()
