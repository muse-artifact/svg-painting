#!/usr/bin/env python3
"""梵谷《向日葵》1888 倫敦國家藝廊版三檔重繪。依指引 v14（特徵表見 features.md）。

放射厚塗場（5.4）：花瓣筆觸由花心放射，長度與寬度依距中心距離縮放
（內短窄、外長寬），花瓣外緣以缺口函式留不規則缺口；花盤筆觸沿同心圓
切線但加大幅隨機擾動（部分筆觸方向完全隨機）去螺旋感，顏色依半徑
分帶、分帶邊界逐筆擾動，避免同心環紋。花頭輪廓一律用枯萎不規則
輪廓（多頻半徑調變 + 窄深缺口），不用正橢圓。
簽名依 6.2 視覺描形：一檔只標位置，二、三檔描 Vincent 筆畫。
全圖不用漸層與半透明疊加：柔和過渡以實色混色（向底色混）與筆觸
密度承載；背景無方向短劃壓到低對比，桌面水平帶，瓣面先鋪實色
底層再上放射筆觸，避免瓣間露出背景。
原畫依據：gallery-split/multifile/assets/sunflowers/original.jpg（1007x1280）。
"""
import math
import os
import re

W, H = 380, 483
HORIZON = 389

# cx, cy, rx, ry, type: disc=盤面朝前 petal=瓣面朝前 droop=垂頭,
# tilt 度, palette key, seed, notches[(角度, 深度, 寬度rad)], green_spot(dx,dy,r)|None
# 依遮擋由後往前排列。petal 型的 rx,ry 為花盤，瓣幅見 PETAL_EXT。
HEADS = [
    (220,  50, 38, 48, 'disc',   3, 'brown',  11, [(300, .20, .16), (40, .16, .13), (170, .14, .12)], None),
    (131,  83, 45, 48, 'disc',  -7, 'brown',  23, [(215, .22, .15), (330, .15, .12), (95, .13, .14)], (-8, -4, 9)),
    (276, 130, 36, 62, 'droop', -13, 'yellow', 37, [(255, .24, .18), (80, .18, .15), (150, .15, .12)], None),
    (346, 147, 32, 30, 'disc',   0, 'brown',  41, [(20, .20, .16), (190, .17, .14), (285, .14, .12)], None),
    ( 53, 137, 25, 23, 'petal',  0, 'orange', 53, [(140, .26, .16), (320, .20, .14), (60, .16, .12)], None),
    (161, 139, 42, 42, 'disc',  -5, 'brown',  67, [(250, .18, .15), (30, .15, .12), (130, .13, .13)], (-4, 2, 10)),
    (220, 167, 22, 21, 'petal',  0, 'orange', 71, [(200, .22, .15), (90, .18, .14), (340, .15, .12)], None),
    ( 98, 217, 52, 40, 'droop',  9, 'yellow', 83, [(180, .20, .16), (300, .17, .13), (60, .15, .12)], None),
    (148, 213, 36, 35, 'droop', -11, 'yellow', 97, [(230, .22, .15), (20, .16, .13)], None),
    (301, 229, 20, 19, 'petal',  0, 'bright', 103, [(160, .24, .15), (300, .18, .13), (45, .15, .12)], None),
    (240, 257, 44, 48, 'disc',   5, 'gold',  113, [(320, .18, .14), (110, .16, .13), (200, .13, .12)], (2, -8, 9)),
    (195, 264, 55, 54, 'disc',  -3, 'gold',  127, [(260, .17, .14), (35, .15, .12), (150, .12, .12)], (-6, 6, 12)),
    (176, 316, 38, 36, 'disc',  -6, 'gold',  131, [(210, .20, .15), (80, .15, .12)], None),
    ( 76, 350, 21, 26, 'droop', 14, 'green', 139, [(140, .24, .16), (300, .18, .13)], None),
    (262, 340, 52, 37, 'droop', -7, 'yellow', 149, [(30, .20, .15), (200, .16, .13), (110, .14, .12)], None),
]
PETAL_EXT = {4: (50, 49), 6: (47, 45), 9: (47, 45)}
PETAL_COLS = ['#8a5c12', '#a97a18', '#c19322', '#d9ae3c']  # 瓣面黃，與橘色花盤分開  # petal 型瓣幅 (rx, ry)

# 色票由暗到亮；disc 用前段依半徑分帶，petal/droop 用後段
PAL = {
    'brown':  ['#543812', '#77521a', '#966a20', '#b0822a', '#c69c38'],
    'gold':   ['#634514', '#86601a', '#a67a22', '#c09630', '#d4aa42'],
    'orange': ['#3f240a', '#7a3f0e', '#b25c10', '#d67f18', '#eda42a'],
    'yellow': ['#7d5210', '#9c6a14', '#bd8418', '#d29c22', '#e8bc44'],
    'bright': ['#4a340e', '#9c6a14', '#c98f1a', '#e2ac26', '#f0cc52'],
    'green':  ['#33491f', '#47602c', '#5f7a38', '#7d9450', '#a3b95e'],
}
BG, BG2, TABLE, TABLE_D = '#e4d28e', '#ead99c', '#b79527', '#a88920'
GREEN, GREEN_D = '#578034', '#33531f'
VASE_T, VASE_L, BLUE = '#c99630', '#c9b183', '#1e5a9c'


class RNG:
    """Park-Miller 固定種子亂數（指引 5.2）。"""
    def __init__(self, s):
        self.s = s % 2147483647 or 1

    def r(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

    def rr(self, a, b):
        return a + (b - a) * self.r()


def mix(c1, c2, t):
    t = round(max(0.0, min(1.0, t)) * 8) / 8  # 量化以利同色合併
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def band_color(pal, d, rng):
    """顏色依半徑分帶；帶界逐筆擾動，避免同心環紋。d: 0 中心 -> 1 外緣。"""
    dd = max(0.0, min(0.999, d + (rng.r() - 0.5) * 0.22))
    pos = dd * (len(pal) - 1)
    i = int(pos)
    return mix(pal[i], pal[i + 1], pos - i + (rng.r() - 0.5) * 0.3)


def outline_factor(head, theta):
    """枯萎輪廓半徑倍率：多頻調變 + 窄深缺口，不要偏圓。"""
    seed, notches = head[7], head[8]
    f = (1 + 0.045 * math.sin(3 * theta + seed)
         + 0.038 * math.sin(7 * theta + seed * 1.7)
         + 0.024 * math.sin(13 * theta + seed * 0.6))
    for ang, depth, wid in notches:
        da = (theta - math.radians(ang) + math.pi) % (2 * math.pi) - math.pi
        f -= depth * math.exp(-(da * da) / (2 * wid * wid))
    return f


def head_point(head, theta, d, ext=None):
    cx, cy, rx, ry, tilt = head[0], head[1], head[2], head[3], head[5]
    if ext:
        rx, ry = ext
    f = outline_factor(head, theta) * d
    x, y = rx * f * math.cos(theta), ry * f * math.sin(theta)
    a = math.radians(tilt)
    return (cx + x * math.cos(a) - y * math.sin(a),
            cy + x * math.sin(a) + y * math.cos(a))


def blob_path(head, scale=1.0, dx=0.0, dy=0.0, ext=None, n=36):
    """不規則枯萎輪廓封閉路徑（直線段保留缺口，不平滑掉）。"""
    pts = []
    for i in range(n):
        th = i / n * 2 * math.pi
        x, y = head_point(head, th, scale, ext)
        pts.append((x + dx, y + dy))
    return 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts) + ' Z'


def petal_path(cx, cy, ang_deg, r0, r1, wid, bend=0.0, notch=0.35):
    """單片花瓣：尖端帶缺口（分岔），側邊微彎。"""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    bx, by = cx + r0 * ux, cy + r0 * uy
    tipx, tipy = cx + r1 * ux + bend * px, cy + r1 * uy + bend * py
    mx, my = (bx + tipx) / 2, (by + tipy) / 2
    # 缺口：兩尖點之間內凹
    nx, ny = cx + (r1 - notch * (r1 - r0)) * ux + bend * px, \
             cy + (r1 - notch * (r1 - r0)) * uy + bend * py
    t1 = (tipx + px * wid * 0.38, tipy + py * wid * 0.38)
    t2 = (tipx - px * wid * 0.38, tipy - py * wid * 0.38)
    return (f'M{bx + px * wid * 0.5:.0f} {by + py * wid * 0.5:.0f} '
            f'Q{mx + px * wid:.0f} {my + py * wid:.0f} {t1[0]:.0f} {t1[1]:.0f} '
            f'L{nx:.0f} {ny:.0f} L{t2[0]:.0f} {t2[1]:.0f} '
            f'Q{mx - px * wid:.0f} {my - py * wid:.0f} '
            f'{bx - px * wid * 0.5:.0f} {by - py * wid * 0.5:.0f} Z')


def vase_path():
    return ("M132 336 C128 366 133 400 146 430 C154 449 163 459 177 462 "
            "C199 465 221 462 233 450 C245 431 254 400 257 368 "
            "C257 350 253 338 246 332 C212 322 164 324 132 336 Z")


def signature(tier):
    if tier == 1:  # 一檔只標位置與走向（指引第 6 節）
        return (f'<path d="M131 367 q2 14 7 16 q3 -9 7 -11 q2 8 6 10 q8 6 18 8" '
                f'fill="none" stroke="{BLUE}" stroke-width="2.6" stroke-linecap="round"/>')
    # 6.2 視覺描形：Vincent，沿瓶身斜降，V 與 t 有高筆畫
    return (
        f'<g fill="none" stroke="{BLUE}" stroke-linecap="round" stroke-linejoin="round" '
        f'transform="translate(131 367) rotate(15) skewX(-12) scale(0.86)">'
        # V：左筆下行微彎、底部轉折、右筆上揚收尖
        '<path d="M2.6 0.8 C0.9 0.2 0 2 1.2 3.8 C2.5 7.2 4.7 11.2 6.5 13.6 '
        'C8 11 10.3 5.8 11.9 2.1 C12.4 4.6 12.6 8 13.4 11" stroke-width="2.4"/>'
        # i
        '<path d="M14.5 7.5 C14 10 13.8 12 14.2 13.5" stroke-width="1.9"/>'
        '<path d="M15 4.2 l0.6 0.4" stroke-width="2.2"/>'
        # n
        '<path d="M17.5 13.5 C17.8 10.5 18.6 8 20 7.6 C21.8 7.2 22.4 10 22.2 13.5" stroke-width="1.9"/>'
        # c
        '<path d="M27.5 8.6 C25.8 7.2 23.8 8.4 23.9 11 C24 13.4 26.2 14.2 28 12.8" stroke-width="1.9"/>'
        # e
        '<path d="M29.6 10.8 C31.4 10.4 33.4 10 33.2 8.6 C33 7.2 30.6 7.4 29.8 9.6 '
        'C29 12 30.4 14 32.6 13.6" stroke-width="1.9"/>'
        # n
        '<path d="M35.4 13.5 C35.7 10.5 36.5 8 37.9 7.6 C39.7 7.2 40.3 10 40.1 13.5" stroke-width="1.9"/>'
        # t：高筆畫 + 橫劃
        '<path d="M44.5 1.5 C44 6 43.6 10.5 44.4 13.8 C44.8 15 46.4 14.6 47.4 13.4" stroke-width="2.1"/>'
        '<path d="M41.6 8.4 C44 7.4 46.4 6.8 48.4 6.8" stroke-width="1.7"/>'
        # 連筆：字母間以細線相連，不逐字獨立
        '<path d="M13.4 11.5 C14 12.6 14.6 13.2 15.6 13.4 M22.2 12.8 C22.8 13.4 23.4 13.6 24.2 13.4 '
        'M32.6 13.4 C33.6 13.6 34.6 13.6 35.6 13.2 M40.1 12.8 C41.4 13.2 42.8 13.4 44.2 13.6" '
        'stroke-width="1.3" stroke="#4a74a0"/>'
        '</g>')


def stems():
    return (f'<g fill="none" stroke="{GREEN}" stroke-width="5" stroke-linecap="round">'
            '<path d="M220 98 C221 122 220 140 220 148"/>'
            '<path d="M182 182 C184 226 188 272 194 318"/>'
            '<path d="M172 196 C174 240 178 286 184 326"/>'
            '<path d="M306 182 C296 196 288 206 282 214"/></g>'
            f'<path d="M100 288 C96 312 90 330 82 324" fill="none" '
            f'stroke="{GREEN}" stroke-width="3.5" stroke-linecap="round"/>')


def leaves():
    """花間綠葉（固定形狀，二、三檔共用）。"""
    out = []
    specs = [  # cx, cy, ang, len, wid
        (100, 288, -18, 22, 5), (252, 176, 18, 32, 5.5), (262, 196, 52, 26, 5),
        (118, 176, -96, 22, 4.5), (140, 330, 128, 26, 5.5), (238, 306, -18, 30, 5),
        (232, 338, -72, 30, 6), (244, 342, -48, 32, 6), (224, 344, -96, 24, 5),
    ]
    for cx, cy, ang, ln, wid in specs:
        out.append(f'<path d="{petal_path(cx, cy, ang, 0, ln, wid, bend=4, notch=0.12)}" '
                   f'fill="{mix(GREEN_D, GREEN, (cx + cy) % 3 / 2)}"/>')
    return out


def base():
    return [f'<rect width="{W}" height="{H}" fill="{BG}"/>',
            f'<rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="{TABLE}"/>']


def horizon_line():
    # 桌面分界藍線：實色（向牆面色混一階），壓在背景筆觸之上
    return (f'<path d="M0 {HORIZON} L380 {HORIZON - 2}" stroke="#2f6da3" '
            f'stroke-width="2.2" fill="none"/>')


def vase():
    return [f'<path d="{vase_path()}" fill="{VASE_T}"/>',
            '<path d="M132 392 C168 406 224 408 256 394 C253 420 245 438 233 450 '
            'C221 462 199 465 177 462 C163 459 154 449 146 430 '
            'C138 416 133 404 132 392 Z" fill="%s"/>' % VASE_L,
            f'<path d="M132 393 C170 407 224 409 255 395" fill="none" '
            f'stroke="{BLUE}" stroke-width="2"/>',
            f'<path d="M162 459 C188 465 218 462 234 452" fill="none" '
            f'stroke="#3a6d9e" stroke-width="1.8"/>']


def vase_highlight():
    # 瓶身反光：實色淺赭短劃簇，不用半透明白斑
    return ('<path d="M202 367 q5 0 6 5 q1 6 -3 9 q-5 2 -6 -4 q-1 -7 3 -10 Z" fill="#dcc99c"/>')


# ---------------- 一檔：構圖骨架 ----------------
def tier1():
    out = base() + [horizon_line(), stems()] + vase()
    for i, head in enumerate(HEADS):
        cx, cy, rx, ry, typ, tilt, pal = head[:7]
        cols = PAL[pal]
        if typ == 'petal':
            out.append(f'<path d="{blob_path(head, ext=PETAL_EXT[i])}" fill="{PETAL_COLS[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.92)}" fill="{cols[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.52, dx=-rx * 0.12, dy=ry * 0.1)}" '
                       f'fill="{mix(cols[0], cols[2], 0.25)}"/>')
        elif typ == 'droop':
            out.append(f'<path d="{blob_path(head)}" fill="{cols[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.5, dx=-rx * 0.3, dy=ry * 0.32)}" '
                       f'fill="{mix(cols[0], cols[2], 0.4)}"/>')
        else:
            out.append(f'<path d="{blob_path(head)}" fill="{cols[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.55, dx=rx * 0.08, dy=ry * 0.06)}" '
                       f'fill="{mix(cols[1], cols[2], 0.35)}"/>')
        if head[9]:
            dx, dy, r = head[9]
            out.append(f'<ellipse cx="{cx + dx}" cy="{cy + dy}" rx="{r}" ry="{r * 0.8:.0f}" '
                       f'fill="{mix('#66702c', cols[2], 0.45)}"/>')
    out.append(signature(1))
    return out


# ---------------- 二檔：質感與細節 ----------------
def head_petals(i, head, rng):
    """二檔花瓣片：長寬逐片變化、尖端缺口、偶有短瓣留空缺。"""
    cx, cy, rx, ry, typ, tilt, pal = head[:7]
    cols = PAL[pal]
    out = []
    if typ == 'petal':
        px, py = PETAL_EXT[i]
        for k in range(6):  # 綠萼先畫，瓣片壓在其上、只露瓣間
            ang = -160 + k * 58 + rng.rr(-10, 10)
            out.append(f'<path d="{petal_path(cx, cy, ang, rx * 0.6, px * rng.rr(0.62, 0.8), 3.0, bend=rng.rr(-4, 4), notch=0.15)}" fill="{GREEN_D}"/>')
        for k in range(15):
            ang = k * 24 + rng.rr(-7, 7)
            a = math.radians(ang)
            r1 = (px * py) / math.hypot(py * math.cos(a), px * math.sin(a))
            r1 *= outline_factor(head, a) * rng.rr(0.68, 0.9)
            if rng.r() < 0.15:
                r1 *= 0.6  # 枯落短瓣，留缺口
            out.append(f'<path d="{petal_path(cx, cy, ang, rx * 0.5, r1, rng.rr(7.5, 10.5), bend=rng.rr(-5, 5), notch=rng.rr(0.22, 0.45))}" '
                       f'fill="{PETAL_COLS[2] if k % 2 else PETAL_COLS[3]}"/>')
    elif typ == 'droop':
        for k in range(13):
            # 垂頭：瓣向下方扇形展開
            ang = 90 + tilt + (k - 6) * 16 + rng.rr(-5, 5)
            a = math.radians(ang)
            r1 = max(rx, ry) * outline_factor(head, a) * rng.rr(0.8, 1.02)
            if rng.r() < 0.15:
                r1 *= 0.6
            col = cols[3] if k % 2 else cols[4]
            if pal == 'green':
                col = cols[2] if k % 2 else cols[3]
            out.append(f'<path d="{petal_path(cx, cy, ang, max(rx, ry) * 0.18, r1, rng.rr(7.0, 10.0), bend=rng.rr(-6, 6), notch=rng.rr(0.2, 0.42))}" fill="{col}"/>')
        for k in range(4):  # 上方綠萼
            ang = tilt - 90 + (k - 1.5) * 34 + rng.rr(-8, 8)
            out.append(f'<path d="{petal_path(cx, cy, ang, rx * 0.3, rx * rng.rr(0.35, 0.5), 2.8, bend=rng.rr(-4, 4), notch=0.15)}" fill="{GREEN_D if pal == "yellow" else cols[1]}"/>')
    else:  # disc 外緣短瓣
        for k in range(12):
            ang = k * 30 + tilt + rng.rr(-8, 8)
            a = math.radians(ang)
            r_edge = (rx * ry) / math.hypot(ry * math.cos(a), rx * math.sin(a))
            r_edge *= outline_factor(head, a)
            r1 = r_edge * rng.rr(1.03, 1.17)
            if rng.r() < 0.2:
                r1 = r_edge * 0.98  # 缺瓣
            out.append(f'<path d="{petal_path(cx, cy, ang, r_edge * 0.78, r1, rng.rr(6.0, 8.5), bend=rng.rr(-3, 3), notch=rng.rr(0.25, 0.45))}" '
                       f'fill="{cols[4] if k % 3 else cols[3]}"/>')
    return out


def disc_dabs(head, rng, n=9):
    """花盤種子點：短劃方向隨機擾動，不排同心環。"""
    cx, cy, rx, ry, pal = head[0], head[1], head[2], head[3], head[6]
    cols = PAL[pal]
    out = []
    for _ in range(n):
        th = rng.r() * 2 * math.pi
        d = math.sqrt(rng.r()) * 0.88
        x, y = head_point(head, th, d)
        ang = math.degrees(th) + 90 + rng.rr(-55, 55)  # 切線加擾動
        ln = rng.rr(4, 7)
        a = math.radians(ang)
        out.append(f'<path d="M{x:.0f} {y:.0f} L{x + ln * math.cos(a):.0f} {y + ln * math.sin(a):.0f}" '
                   f'stroke="{band_color(cols, d, rng)}" stroke-width="2.8" '
                   f'stroke-linecap="round" fill="none"/>')
    return out


def tier2():
    rng = RNG(20261220)
    out = base()
    for _ in range(140):  # 背景牆：無方向短劃、實色低對比
        x, y = rng.r() * W, rng.r() * (HORIZON - 6)
        a = math.radians(rng.r() * 180)
        ln = rng.rr(4, 8)
        out.append(f'<path d="M{x:.0f} {y:.0f} L{x + ln * math.cos(a):.0f} {y + ln * math.sin(a):.0f}" '
                   f'stroke="{mix("#e0cd88", "#e9d79a", rng.r())}" stroke-width="3.0" '
                   f'stroke-linecap="round" fill="none"/>')
    for _ in range(30):  # 桌面：水平帶
        x, y = rng.r() * W, HORIZON + 6 + rng.r() * (H - HORIZON - 12)
        ln = rng.rr(16, 34)
        out.append(f'<path d="M{x:.0f} {y:.0f} L{x + ln:.0f} {y + rng.rr(-1.5, 1.5):.0f}" '
                   f'stroke="{mix("#ad8c22", "#c09c2a", rng.r())}" stroke-width="3.6" '
                   f'stroke-linecap="round" fill="none"/>')
    out.append(horizon_line())
    out.append(stems())
    out += leaves()
    out += vase()
    for i, head in enumerate(HEADS):
        cx, cy, rx, ry, typ, tilt, pal = head[:7]
        cols = PAL[pal]
        hrng = RNG(head[7] * 7919)
        if typ == 'petal':  # 瓣面實色底層，瓣間不露背景
            out.append(f'<path d="{blob_path(head, scale=0.92, ext=PETAL_EXT[i])}" fill="{PETAL_COLS[1]}"/>')
        elif typ == 'droop':
            out.append(f'<path d="{blob_path(head, scale=0.9)}" fill="{cols[2]}"/>')
        out += head_petals(i, head, hrng)
        if typ == 'petal':
            out.append(f'<path d="{blob_path(head, scale=0.95)}" fill="{cols[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.5, dx=-rx * 0.14, dy=ry * 0.08)}" '
                       f'fill="{mix(cols[0], cols[2], 0.2)}"/>')
            out += disc_dabs(head, hrng, 16)
        elif typ == 'droop':
            out.append(f'<path d="{blob_path(head, scale=0.44, dx=-rx * 0.3, dy=ry * 0.3)}" '
                       f'fill="{mix(cols[0], cols[2], 0.4)}"/>')
            out += disc_dabs(head, hrng, 12)
        else:
            out.append(f'<path d="{blob_path(head)}" fill="{cols[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.7, dx=rx * 0.06, dy=ry * 0.05)}" '
                       f'fill="{mix(cols[1], cols[2], 0.55)}"/>')
            out += disc_dabs(head, hrng, 30)
        if head[9]:
            dx, dy, r = head[9]
            out.append(f'<ellipse cx="{cx + dx}" cy="{cy + dy}" rx="{r}" ry="{r * 0.8:.0f}" '
                       f'fill="{mix('#66702c', cols[2], 0.45)}"/>')
    out.append(vase_highlight())
    out.append(signature(2))
    return out


# ---------------- 三檔：放射厚塗場 ----------------
def tier3():
    rng = RNG(20261220)
    out = base()

    def stroke_group(strokes, clip=None):
        parts = []
        for (color, width), subs in sorted(strokes.items()):
            c = f' clip-path="url(#{clip})"' if clip else ''
            parts.append(f'<path d="{" ".join(subs)}" fill="none" stroke="{color}" '
                         f'stroke-width="{width}" stroke-linecap="round"{c}/>')
        return parts

    def add(strokes, x, y, ang_deg, length, color, width):
        a = math.radians(ang_deg)
        bend = (rng.r() - 0.5) * 0.3
        mx = x + length / 2 * math.cos(a + bend)
        my = y + length / 2 * math.sin(a + bend)
        ex, ey = x + length * math.cos(a), y + length * math.sin(a)
        strokes.setdefault((color, round(width * 2) / 2), []).append(
            f'M{x:.0f} {y:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}')

    # 背景 / 桌面水平厚塗
    bg_strokes = {}
    for _ in range(2200):  # 背景牆：無方向短劃、實色極低對比（特徵表）
        add(bg_strokes, rng.r() * W, rng.r() * (HORIZON - 4),
            rng.r() * 180, rng.rr(4, 7), mix('#e0cd88', '#e9d79a', rng.r()), 2.9)
    for _ in range(900):  # 背景暗 fleck，與亮劃交織成厚塗織紋
        add(bg_strokes, rng.r() * W, rng.r() * (HORIZON - 4),
            rng.r() * 180, rng.rr(3.5, 6), mix('#d8c37e', '#e2d08e', rng.r()), 2.6)
    for _ in range(620):  # 桌面：水平帶
        add(bg_strokes, rng.r() * W, HORIZON + 3 + rng.r() * (H - HORIZON - 6),
            rng.rr(-3, 3), rng.rr(16, 32), mix('#ad8c22', '#c09c2a', rng.r()), 3.2)
    out += stroke_group(bg_strokes)
    out.append(horizon_line())
    out.append(stems())
    out += leaves()
    out += vase()

    # 花瓶近垂直短劃，clip 在瓶身
    defs = [f'<clipPath id="vaseclip"><path d="{vase_path()}"/></clipPath>']
    vase_strokes = {}
    for _ in range(340):
        x, y = rng.rr(130, 256), rng.rr(328, 462)
        if 388 < y < 402:
            continue  # 藍色帶線處不落筆，避免筆觸垂過帶線
        col = (mix('#c08a2c', '#d8a845', rng.r()) if y < 396
               else mix(VASE_L, '#bfa06c', rng.r()))
        add(vase_strokes, x, y, 90 + rng.rr(-18, 18), rng.rr(5, 10), col, 3.4)
    out += stroke_group(vase_strokes, clip='vaseclip')

    # 花頭：平塗底層 -> 放射/切線筆觸（clip 在枯萎輪廓內）-> 固定細節
    for i, head in enumerate(HEADS):
        cx, cy, rx, ry, typ, tilt, pal = head[:7]
        cols = PAL[pal]
        hrng = RNG(head[7] * 104729)
        ext = PETAL_EXT.get(i)
        clip_id = f'head{i}'
        defs.append(f'<clipPath id="{clip_id}">'
                    f'<path d="{blob_path(head, scale=1.04, ext=ext)}"/></clipPath>')
        # 底層：瓣面先鋪實色（瓣間不露背景），再疊花瓣片（外緣缺口）
        if typ == 'petal':
            out.append(f'<path d="{blob_path(head, scale=0.88, ext=ext)}" fill="{PETAL_COLS[1]}"/>')
        elif typ == 'droop':
            uc = mix(cols[2], '#c9b84a', 0.5) if pal == 'green' else cols[2]
            out.append(f'<path d="{blob_path(head, scale=0.9)}" fill="{uc}"/>')
        out += head_petals(i, head, RNG(head[7] * 7919))
        if typ == 'petal':
            out.append(f'<path d="{blob_path(head, scale=0.95)}" fill="{cols[2]}"/>')
        elif typ == 'disc':
            out.append(f'<path d="{blob_path(head)}" fill="{cols[2]}"/>')
        else:
            out.append(f'<path d="{blob_path(head, scale=0.8)}" fill="{cols[2]}"/>')
            out.append(f'<path d="{blob_path(head, scale=0.52, dx=-rx * 0.3, dy=ry * 0.3)}" '
                       f'fill="{cols[1]}"/>')

        strokes = {}
        erx, ery = ext if ext else (rx, ry)
        n = int(erx * ery / 4.8)
        for _ in range(n):
            th = hrng.r() * 2 * math.pi
            # petal 型分開取點：花盤筆觸落在盤面內，花瓣筆觸偏外圈，
            # 避免整朵填成實心圓盤
            disc_mode = typ == 'disc' or (typ == 'petal' and hrng.r() < 0.45)
            if typ == 'petal' and disc_mode:
                d = math.sqrt(hrng.r()) * 0.95
                x, y = head_point(head, th, d)
            elif typ == 'petal':
                d = 0.42 + 0.58 * math.sqrt(hrng.r())
                if d > outline_factor(head, th):
                    continue  # 缺口處不落筆，輪廓留空缺
                x, y = head_point(head, th, d * 0.97, ext)
            else:
                d = math.sqrt(hrng.r())  # 0 中心 -> 1 外緣
                if d > outline_factor(head, th):
                    continue
                x, y = head_point(head, th, d * 0.97, ext)
            radial = math.degrees(th) + tilt
            if disc_mode:
                # 花盤：切線 + 大擾動去螺旋；1/4 筆觸方向完全隨機；
                # 顏色依半徑分帶
                dd = d
                if hrng.r() < 0.25:
                    ang = hrng.r() * 360
                else:
                    ang = radial + 90 + hrng.rr(-58, 58)
                if hrng.r() < 0.18:  # 種子點
                    add(strokes, x, y, ang, hrng.rr(2, 3.5),
                        mix(cols[0], cols[1], hrng.r()), 2.1)
                else:
                    add(strokes, x, y, ang, hrng.rr(2.8, 5.2),
                        band_color(cols, dd, hrng), hrng.rr(1.9, 2.5))
            else:
                # 花瓣放射場：長寬依距中心距離縮放，內短窄、外長寬
                ang = radial + hrng.rr(-18, 18)
                if typ in ('droop', 'petal'):  # 垂落束狀：方向向量與向下混合
                    ar = math.radians(ang)
                    k = 0.6 if typ == 'droop' else 0.25
                    ang = math.degrees(math.atan2(math.sin(ar) + k, math.cos(ar)))
                length = (3.5 + 7.5 * d) * hrng.rr(0.55, 1.1)
                width = 2.6 + 2.4 * d
                u = hrng.r()
                if u < 0.07 and d > 0.72:  # 綠萼只在外圈混入
                    col = mix(GREEN_D, GREEN, hrng.r())
                elif typ == 'droop' and u < 0.46:  # 垂頭陰影筆觸
                    col = mix(cols[0], cols[1], hrng.r())
                elif typ == 'petal' and u < 0.24:  # 瓣面陰影（較淺，避免深斑）
                    col = mix(cols[1], cols[2], hrng.r())
                elif pal == 'green' and u < 0.75:  # 左下綠頭混黃瓣
                    col = mix('#a8a03a', '#c9b84a', hrng.r())
                elif typ == 'petal':
                    col = band_color(PETAL_COLS, max(0.0, (d - 0.42) / 0.58), hrng)
                else:
                    col = band_color(cols, 0.25 + 0.75 * d, hrng)
                add(strokes, x, y, ang, length, col, width)
        # 綠色盤心斑：實色混盤色底＋短劃簇（不用半透明）
        if head[9]:
            dx, dy, r = head[9]
            out.append(f'<ellipse cx="{cx + dx}" cy="{cy + dy}" rx="{r}" '
                       f'ry="{r * 0.8:.0f}" fill="{mix(chr(35) + "66702c", cols[2], 0.65)}"/>')
            for _ in range(36):
                th = hrng.r() * 2 * math.pi
                d = math.sqrt(hrng.r())
                add(strokes, cx + dx + r * d * math.cos(th),
                    cy + dy + r * 0.8 * d * math.sin(th),
                    hrng.r() * 360, hrng.rr(2.5, 4.5),
                    mix('#5f6636', '#707640', hrng.r()), 2.4)
        out += stroke_group(strokes, clip=clip_id)
        if typ == 'petal':  # 盤心暗斑壓在筆觸上
            out.append(f'<path d="{blob_path(head, scale=0.42, dx=-rx * 0.14, dy=ry * 0.08)}" '
                       f'fill="{mix(cols[0], cols[2], 0.3)}"/>')

    out.insert(0, '<defs>' + ''.join(defs) + '</defs>')
    out.append(vase_highlight())
    out.append(signature(2))  # 固定形狀壓在筆觸上
    return out


def wrap(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}">' + ''.join(body) + '</svg>')


def subpaths(svg):
    n = sum(svg.count(f'<{t}') for t in ('ellipse', 'rect', 'circle'))
    n += sum(d.count('M') for d in re.findall(r'\bd="([^"]*)"', svg))
    return n


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    for tier, fn in ((1, tier1), (2, tier2), (3, tier3)):
        svg = wrap(fn())
        path = os.path.join(here, f'tier{tier}.svg')
        with open(path, 'w') as f:
            f.write(svg)
        print(f'tier{tier}: {len(svg) // 1024} KB, subpaths={subpaths(svg)}')
