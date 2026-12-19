#!/usr/bin/env python3
"""梵谷《向日葵》1888 倫敦國家藝廊版三檔重繪。依指引 v11。
自創產生器（5.5）：放射厚塗場——方向由花心放射（花瓣）或切線（花盤種子），
區域為花頭橢圓，顏色依半徑分帶（盤心暗→盤緣棕→瓣基橘→瓣尖黃），
筆形短而粗、微彎。背景與桌面用水平厚塗短劃，花瓶用近垂直短劃。"""
import math

W, H = 380, 483
# cx, cy, rx, ry, type: disc=盤面朝前 petal=瓣面朝前 droop=垂頭, tilt deg, palette key
HEADS = [
    (133, 82, 46, 51, 'disc', -8, 'brown'),
    (219, 51, 40, 51, 'disc', 4, 'brown'),
    (160, 140, 42, 43, 'disc', -6, 'brown'),
    (346, 147, 32, 31, 'disc', 0, 'brown'),
    (51, 138, 26, 24, 'petal', 0, 'orange'),   # 左側朝前，瓣幅另計
    (219, 167, 21, 21, 'petal', 0, 'orange'),  # 中央橘盤
    (274, 130, 38, 63, 'droop', -14, 'yellow'),
    (103, 222, 40, 34, 'droop', 18, 'yellow'),
    (152, 213, 34, 30, 'droop', -10, 'yellow'),
    (300, 229, 42, 41, 'petal', 0, 'bright'),
    (205, 258, 65, 56, 'disc', 2, 'gold'),
    (163, 312, 34, 36, 'disc', -4, 'gold'),
    (76, 348, 26, 30, 'droop', 12, 'green'),
    (277, 343, 46, 30, 'droop', -8, 'yellow'),
]
PETAL_EXT = {4: (52, 50), 5: (48, 48), 9: (46, 44)}  # petal 型瓣幅
PAL = {
    'brown':  ('#5e3d14', '#8a5a1e', '#b57e28'),
    'gold':   ('#7a5218', '#a87424', '#cf982e'),
    'orange': ('#4a2c0c', '#c46a12', '#e8a41c'),
    'yellow': ('#8a5c14', '#d99a1a', '#f2c230'),
    'bright': ('#3a2c10', '#e0a81c', '#f7d24a'),
    'green':  ('#3c5c22', '#5c8434', '#8aa848'),
}
BG, BG2, TABLE = '#e6d189', '#efe0a0', '#c39c24'
GREEN, GREEN_D = '#5c8434', '#3c5c22'
VASE_T, VASE_L, BLUE = '#d9a83e', '#e9dcb0', '#2456a8'

def head(i):
    return HEADS[i]

def vase_path():
    return ("M128 338 C122 392 138 442 162 458 C186 466 226 466 244 452 "
            "C260 428 266 382 262 340 C230 326 160 326 128 338 Z")

def signature(tier):
    if tier == 1:  # 只標位置：藍色簡化筆畫
        return '<path d="M136 372 q10 14 20 6 q14 -8 30 -2" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % BLUE
    # 6.2 視覺描形：Vincent 斜體筆畫近似
    return ('<g fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round" transform="translate(48 108) scale(0.72)">'
            '<path d="M134 366 q2 16 8 20 q6 -12 10 -22"/>'
            '<path d="M154 378 q3 -8 7 -4 q-2 8 -6 10 q8 -2 12 -8"/>'
            '<path d="M174 380 q4 -10 9 -6 q0 8 -5 10 q10 -4 14 -10"/>'
            '<path d="M194 382 q6 -14 12 -20"/></g>' % BLUE)

def stems():
    return ('<g fill="none" stroke="%s" stroke-width="5" stroke-linecap="round">'
            '<path d="M219 102 C220 130 219 145 219 150"/>'
            '<path d="M185 200 C186 240 190 280 196 320"/>'
            '<path d="M96 300 C92 330 88 340 80 330"/>'
            '<path d="M240 300 C262 316 272 328 276 338"/></g>' % GREEN)

def base():
    return [f'<rect width="{W}" height="{H}" fill="{BG}"/>',
            f'<rect y="389" width="{W}" height="{H-389}" fill="{TABLE}"/>',
            f'<path d="M0 389 L380 387" stroke="{BLUE}" stroke-width="2.5" fill="none" opacity="0.7"/>']

def vase(tier):
    out = [f'<path d="{vase_path()}" fill="{VASE_T}"/>',
           f'<path d="M132 398 C170 412 228 412 260 396 C256 428 248 446 244 452 C226 466 186 466 162 458 C146 446 136 424 132 398 Z" fill="{VASE_L}"/>',
           f'<path d="M134 400 C172 414 226 414 258 398" fill="none" stroke="{BLUE}" stroke-width="2"/>']
    return out

def tier1():
    out = base() + [stems()] + vase(1)
    for i, (cx, cy, rx, ry, typ, tilt, pal) in enumerate(HEADS):
        dark, mid, lite = PAL[pal]
        if typ == 'petal':
            px, py = PETAL_EXT[i]
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{px}" ry="{py}" fill="{lite}" transform="rotate({tilt} {cx} {cy})"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{mid}"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*0.55:.0f}" ry="{ry*0.55:.0f}" fill="{dark}"/>')
        elif typ == 'droop':
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{mid}" transform="rotate({tilt} {cx} {cy})"/>')
            out.append(f'<ellipse cx="{cx-rx*0.25:.0f}" cy="{cy+ry*0.3:.0f}" rx="{rx*0.45:.0f}" ry="{ry*0.4:.0f}" fill="{dark}" transform="rotate({tilt} {cx} {cy})"/>')
        else:
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{mid}" transform="rotate({tilt} {cx} {cy})"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*0.6:.0f}" ry="{ry*0.6:.0f}" fill="{dark}" opacity="0.55"/>')
    out.append(signature(1))
    return out

def petal_path(cx, cy, ang, r0, r1, wid):
    a = math.radians(ang)
    bx, by = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
    tx, ty = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
    px, py = -math.sin(a) * wid, math.cos(a) * wid
    mx, my = (bx + tx) / 2, (by + ty) / 2
    return (f"M{bx:.0f} {by:.0f} Q{mx+px:.0f} {my+py:.0f} {tx:.0f} {ty:.0f} "
            f"Q{mx-px:.0f} {my-py:.0f} {bx:.0f} {by:.0f} Z")

def tier2():
    out = base()
    # 背景/桌面厚塗虛線
    for j, y in enumerate(range(16, 385, 24)):
        off = (j * 37) % 40
        out.append(f'<path d="M{-off} {y} H{380+off}" stroke="{BG2}" stroke-width="6" stroke-dasharray="23 15" opacity="0.35" fill="none"/>')
    for j, y in enumerate(range(404, 478, 20)):
        off = (j * 29) % 36
        out.append(f'<path d="M{-off} {y} H{380+off}" stroke="#a8841c" stroke-width="7" stroke-dasharray="25 16" opacity="0.35" fill="none"/>')
    out.append(stems())
    out += vase(2)
    for i, (cx, cy, rx, ry, typ, tilt, pal) in enumerate(HEADS):
        dark, mid, lite = PAL[pal]
        if typ == 'petal':
            px, py = PETAL_EXT[i]
            for k in range(16):
                ang = k * 22.5 + (i * 7 % 13)
                r1 = px if abs(math.cos(math.radians(ang))) > 0.5 else py
                out.append(f'<path d="{petal_path(cx, cy, ang, rx*0.7, r1, 7)}" fill="{lite if k%2 else mid}"/>')
            for k in range(8):  # 綠萼
                ang = k * 45 + 20
                out.append(f'<path d="{petal_path(cx, cy, ang, rx*0.8, px*0.92, 4)}" fill="{GREEN}" opacity="0.85"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{mid}"/>')
            for rr in (0.75, 0.5, 0.28):
                out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*rr:.0f}" ry="{ry*rr:.0f}" fill="none" stroke="{dark}" stroke-width="2.5" stroke-dasharray="5 4"/>')
        elif typ == 'droop':
            for k in range(13):
                ang = tilt + 15 + k * 12.5
                out.append(f'<path d="{petal_path(cx, cy, ang, rx*0.35, rx*1.05, 6)}" fill="{lite if k%2 else mid}"/>')
            out.append(f'<ellipse cx="{cx-rx*0.2:.0f}" cy="{cy+ry*0.25:.0f}" rx="{rx*0.5:.0f}" ry="{ry*0.45:.0f}" fill="{dark}" transform="rotate({tilt} {cx} {cy})"/>')
            for k in range(5):
                ang = tilt - 60 + k * 26
                out.append(f'<path d="{petal_path(cx, cy, ang, rx*0.4, rx*0.95, 4)}" fill="{GREEN}"/>')
        else:
            for k in range(14):
                ang = k * (360/14) + tilt
                out.append(f'<path d="{petal_path(cx, cy, ang, rx*0.82, rx*1.08, 5)}" fill="{lite if k%3 else mid}"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{mid}" transform="rotate({tilt} {cx} {cy})"/>')
            for rr in (0.8, 0.58, 0.36):
                out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*rr:.0f}" ry="{ry*rr:.0f}" fill="none" stroke="{dark}" stroke-width="2.4" stroke-dasharray="4 6" opacity="0.45"/>')
            out.append(f'<ellipse cx="{cx+rx*0.2:.0f}" cy="{cy+ry*0.15:.0f}" rx="{rx*0.22:.0f}" ry="{ry*0.2:.0f}" fill="{GREEN_D}" opacity="0.5"/>')
    out.append(signature(2))
    return out

# ---------- 三檔：放射厚塗場 ----------
class RNG:
    def __init__(self, s): self.s = s
    def r(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

def mix(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i]-a[i]) * t) for i in range(3))

def tier3():
    rng = RNG(20261219)
    strokes = {}  # (color,width) -> [subpath]
    vase_strokes = {}
    def stroke(x, y, ang, length, color, width):
        a = math.radians(ang)
        bend = (rng.r() - 0.5) * 0.35
        mx, my = x + length/2*math.cos(a+bend), y + length/2*math.sin(a+bend)
        ex, ey = x + length*math.cos(a), y + length*math.sin(a)
        strokes.setdefault((color, width), []).append(
            f"M{x:.0f} {y:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}")
    # 背景水平厚塗
    for _ in range(520):
        x, y = rng.r()*W, rng.r()*389
        stroke(x, y, (rng.r()-0.5)*14, 10+rng.r()*12,
               mix(BG, BG2, rng.r()), 3.2)
    # 桌面
    for _ in range(260):
        x, y = rng.r()*W, 389+rng.r()*94
        stroke(x, y, (rng.r()-0.5)*10, 12+rng.r()*14,
               mix('#a8841c', '#d9b23a', rng.r()), 3.4)
    out = base() + [stems()] + vase(3)
    # 花瓶近垂直短劃（clip 在瓶身）
    for _ in range(170):
        x = 140 + rng.r()*112; y = 336 + rng.r()*124
        col = mix(VASE_T, '#b57e28', rng.r()) if y < 400 else mix(VASE_L, '#ddcb96', rng.r())
        a = __import__('math').radians(90+(rng.r()-0.5)*36); L = 8+rng.r()*9
        vase_strokes.setdefault((col, 3.0), []).append(
            f"M{x:.0f} {y:.0f} L{x+L*__import__('math').cos(a):.0f} {y+L*__import__('math').sin(a):.0f}")
    # 花頭放射厚塗
    for i, (cx, cy, rx, ry, typ, tilt, pal) in enumerate(HEADS):
        dark, mid, lite = PAL[pal]
        R = max(rx, ry)
        if typ == 'petal':
            px, py = PETAL_EXT[i]; R = max(px, py)
        n = int(R * R / 6.2)
        for _ in range(n):
            ang = rng.r()*360
            d = math.sqrt(rng.r())
            x = cx + rx*d*math.cos(math.radians(ang))*(R/rx if typ=='petal' else 1)
            y = cy + ry*d*math.sin(math.radians(ang))*(R/ry if typ=='petal' else 1)
            if typ == 'petal' and d < 0.42:      # 花盤：切線短劃、暗色
                stroke(x, y, ang+90+(rng.r()-0.5)*30, 5+rng.r()*5,
                       mix(dark, mid, rng.r()), 2.8)
            elif typ == 'droop':                  # 垂頭：方向朝下放射
                stroke(x, y, 90+(ang-90)*0.55+(rng.r()-0.5)*26, 8+rng.r()*9,
                       mix(mid, lite, rng.r()) if rng.r() > 0.22 else GREEN, 3.0)
            else:                                 # 盤面：切線種子紋＋外緣放射瓣
                if d > 0.86:
                    stroke(x, y, ang+(rng.r()-0.5)*18, 7+rng.r()*7,
                           mix(mid, lite, rng.r()), 3.0)
                else:
                    stroke(x, y, ang+90+(rng.r()-0.5)*64, 5+rng.r()*6,
                           mix(dark, mid, d*0.8+rng.r()*0.2), 2.9)
    # 綠葉點綴
    for _ in range(70):
        i = int(rng.r()*len(HEADS)); cx, cy, rx, ry, *_ = HEADS[i]
        ang = rng.r()*360
        x = cx + rx*1.02*math.cos(math.radians(ang)); y = cy + ry*1.02*math.sin(math.radians(ang))
        stroke(x, y, ang+(rng.r()-0.5)*24, 8+rng.r()*8, mix(GREEN_D, GREEN, rng.r()), 2.8)
    for (color, width), subs in strokes.items():
        out.append(f'<path d="{" ".join(subs)}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-linecap="round"/>')
    out.insert(0, f'<defs><clipPath id="vaseclip"><path d="{vase_path()}"/></clipPath></defs>')
    for (color, width), subs in vase_strokes.items():
        out.append(f'<path d="{" ".join(subs)}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-linecap="round" clip-path="url(#vaseclip)"/>')
    # 花瓶輪廓線壓回，界定瓶身
    out.append(f'<path d="{vase_path()}" fill="none" stroke="#a87424" stroke-width="2"/>')
    out.append(signature(2))  # 固定形狀壓在筆觸上
    return out

def wrap(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">' + ''.join(body) + '</svg>')

if __name__ == '__main__':
    import os
    os.makedirs(os.path.expanduser('~/workspace/your_files'), exist_ok=True)
    for tier, fn in ((1, tier1), (2, tier2), (3, tier3)):
        svg = wrap(fn())
        path = os.path.expanduser(f'~/workspace/your_files/sunflowers-tier{tier}.svg')
        open(path, 'w').write(svg)
        subs = svg.count('<ellipse') + svg.count('<rect') + sum(
            d.count('M') for d in __import__('re').findall(r'\bd="([^"]*)"', svg))
        print(tier, len(svg)//1024, 'KB subpaths~', subs)
