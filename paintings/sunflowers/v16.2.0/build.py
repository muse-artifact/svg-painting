#!/usr/bin/env python3
"""《向日葵》重繪產生器，依 painting-to-svg-method.md v16.2.0。
原圖 gallery-split/multifile/assets/sunflowers/original.jpg (1007x1280, 倫敦國家藝廊版)
畫布 380x483。特徵見 features.md。無漸層/半透明/blur；柔和過渡以實色混色與筆觸密度。
透明判定（16.2.0 1.4/5.1）：無透明材質。瓶身釉面反光、花瓣薄塗
皆不屬透明材質，且指不出被遮蔽完整形體，故不用半透明疊加；
形體塑形以實色混色＋筆觸密度（厚塗色面本身），無漸層。
三檔共用座標；固定種子，輸出逐字可重現。"""
import math, os

W, H = 380, 483
TABLE_Y = 394

class Rng:
    def __init__(self, s=20261220): self.s = s
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646
    def range(self, a, b): return a + (b - a) * self()
    def pick(self, seq): return seq[min(len(seq) - 1, int(self() * len(seq)))]

def hx(c): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def jit(r, c, amt):  # 明度抖動
    f = 1 + r.range(-amt, amt)
    return tuple(v * f for v in c)

# 色票：原圖像素取樣（見 features.md），老化偏灰故飽和微上調
BG      = rgb('#dcc475'); BG_L = rgb('#e6d488'); BG_D = rgb('#cbb468')
TABLE   = rgb('#b28f28'); TABLE_L = rgb('#c39e30'); TABLE_D = rgb('#96771f')
DISC    = [rgb('#7a551f'), rgb('#916824'), rgb('#a97e2c'), rgb('#c09638')]  # 暗->亮
PETAL   = [rgb('#99701e'), rgb('#ad8326'), rgb('#bf9730'), rgb('#d2aa40')]
PETAL_PALE = [rgb('#c2a03e'), rgb('#d4b452'), rgb('#e3c86a')]
ORANGE  = [rgb('#7c4214'), rgb('#9a5518'), rgb('#b56f20')]
GREEN   = [rgb('#4a5c2c'), rgb('#5d6e38'), rgb('#758448')]
GREEN_SPOT = rgb('#6d7a35')
VASE_UP = rgb('#b9842c'); VASE_LO = rgb('#c2a259'); VASE_SH = rgb('#b39a55')
BLUE    = rgb('#2e5f8a')
STEM    = rgb('#5d6e30')

# 花頭：x, y, r, 型別 disc/petal/droop/bud, 選項
FLOWERS = [
    # 後 -> 前
    dict(x=208, y=56,  r=41, t='disc',  spot=None),
    dict(x=124, y=96,  r=43, t='disc',  spot=None),
    dict(x=254, y=130, r=37, t='droop', pale=False, sepal=(175, 100, 1.20, 26)),  # 中央垂頭綠萼（左側垂落）
    dict(x=326, y=166, r=32, t='disc',  spot=None),
    dict(x=332, y=210, r=13, t='bud'),
    dict(x=56,  y=162, r=45, t='petal', center='side-dark', sepal=(-10, 135, 1.32, 34)),  # 左花：側面深色花心＋右上綠萼
    dict(x=150, y=152, r=41, t='disc',  spot='faint'),
    dict(x=209, y=189, r=41, t='petal', center='orange', sepal=(95, 125, 1.14, 26)),
    dict(x=106, y=242, r=51, t='droop', pale=False, bias=-0.5, sepal=(-95, 80, 1.14, 24)),  # 垂頭上方綠萼
    dict(x=299, y=246, r=43, t='petal', center='dark', pale=True, sepal=(232, 105, 1.30, 26)),  # 右花綠萼（左上）
    dict(x=243, y=276, r=45, t='disc',  spot=None),
    dict(x=187, y=296, r=55, t='disc',  spot='green'),
    dict(x=176, y=340, r=43, t='disc',  spot='green'),
    dict(x=270, y=356, r=45, t='droop', pale=False, bias=0.4, thin=True, sepal=(205, 85, 1.12, 28), sepal_mass=True),  # 右下垂頭綠萼團
    dict(x=70,  y=350, r=26, t='bud'),
]

class Canvas:
    """收集元素；同色同寬筆觸合併為一條 path 的多個子路徑。"""
    def __init__(self):
        self.parts = []; self.strokes = {}; self.order = []
        self.subpaths = 0
    def raw(self, s, n=1):
        self.flush(); self.parts.append(s); self.subpaths += n
    def stroke(self, pts, color, width):
        key = (hx(color), round(width, 1))
        if key not in self.strokes:
            self.strokes[key] = []; self.order.append(key)
        self.strokes[key].append('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts))
        self.subpaths += 1
    def flush(self):
        for key in self.order:
            color, w = key
            d = ' '.join(self.strokes[key])
            self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
        self.strokes = {}; self.order = []
    def svg(self):
        self.flush()
        body = '\n'.join(self.parts)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
                f'width="{W}" height="{H}">\n{body}\n</svg>\n')

def blob_path(r, cx, cy, rad, squash=0.94, rough=0.11, notches=3):
    """枯萎不規則輪廓：多頻半徑調變 + 窄深缺口（邊緣=破碎）。"""
    p1, p2, p3 = r.range(0, 6.28), r.range(0, 6.28), r.range(0, 6.28)
    notch_at = [r.range(0, 6.28) for _ in range(notches)]
    pts = []
    n = 42
    for i in range(n):
        a = i / n * 2 * math.pi
        f = 1 + rough * math.sin(3 * a + p1) + rough * 0.6 * math.sin(7 * a + p2) \
            + rough * 0.35 * math.sin(13 * a + p3)
        for na in notch_at:
            d = abs((a - na + math.pi) % (2 * math.pi) - math.pi)
            if d < 0.16: f -= 0.16 * (1 - d / 0.16)
        pts.append((cx + rad * f * math.cos(a), cy + rad * squash * f * math.sin(a)))
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'

def petal_shape(cx, cy, ang, length, width, bend=0.0):
    """尖瓣：基部在中心附近，尖端沿 ang，bend 使尖端側彎（枯萎垂落）。"""
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    bx, by = cx + ux * length * 0.12, cy + uy * length * 0.12
    mx, my = cx + ux * length * 0.55 + px * bend * length * 0.3, \
             cy + uy * length * 0.55 + py * bend * length * 0.3
    tx, ty = cx + ux * length + px * bend * length, cy + uy * length + py * bend * length
    l = (mx + px * width, my + py * width); rr = (mx - px * width, my - py * width)
    return (f'M{bx:.1f} {by:.1f} Q{l[0]:.1f} {l[1]:.1f} {tx:.1f} {ty:.1f} '
            f'Q{rr[0]:.1f} {rr[1]:.1f} {bx:.1f} {by:.1f} Z')

def draw_background(c, r, tier):
    c.raw(f'<rect x="0" y="0" width="{W}" height="{TABLE_Y}" fill="{hx(BG)}"/>')
    if tier == 1: return
    n = 90 if tier == 2 else 950
    for _ in range(n):  # 無方向短劃，低對比厚塗織紋
        x, y = r.range(0, W), r.range(0, TABLE_Y)
        a = r.range(0, math.pi); ln = r.range(5, 11)
        base = mix(BG, BG_L if r() < 0.55 else BG_D, r.range(0.08, 0.34))
        c.stroke([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))],
                 jit(r, base, 0.03), r.range(2.6, 3.6))

def draw_table(c, r, tier):
    c.raw(f'<rect x="0" y="{TABLE_Y}" width="{W}" height="{H - TABLE_Y}" fill="{hx(TABLE)}"/>')
    if tier > 1:
        n = 40 if tier == 2 else 380
        for _ in range(n):  # 水平波浪帶狀場
            x, y = r.range(-5, W), r.range(TABLE_Y + 3, H)
            ln = r.range(18, 42)
            t = (y - TABLE_Y) / (H - TABLE_Y)
            base = mix(TABLE_L, TABLE_D, t * 0.55 + r.range(0, 0.25))
            dy = 1.6 * math.sin(x / 55 + y / 9)
            c.stroke([(x, y), (x + ln / 2, y + dy), (x + ln, y + dy * 0.4)],
                     jit(r, base, 0.04), r.range(2.8, 3.8))
    # 藍色分界線（實色，壓在筆觸上）
    pts = [(x, TABLE_Y + 1.2 * math.sin(x / 70)) for x in range(0, W + 1, 19)]
    c.stroke(pts, BLUE, 1.8)

# 瓶身：加高收窄、瓶底收平；上下段分界為下凹弧（藍線沿弧）
VASE = ('M148 336 C134 348 128 368 132 392 C135 416 144 440 156 456 '
        'C163 461 170 463 178 463 L214 463 C224 463 231 460 236 452 '
        'C246 436 252 412 253 388 C254 366 248 350 238 338 '
        'C212 330 176 330 150 338 Z')
VASE_UP_PATH = ('M148 336 C134 348 128 368 132 392 C133 397 135 400 137 403 '
                'Q195 417 250 400 C253 388 254 366 248 350 '
                'C240 342 238 338 238 338 C212 330 176 330 150 338 Z')
def vase_arc_y(x):  # 藍線弧的 y（二次貝茲近似）
    t = max(0.0, min(1.0, (x - 140) / 110))
    return (1 - t) ** 2 * 402 + 2 * (1 - t) * t * 417 + t ** 2 * 400

def draw_vase(c, r, tier):
    c.raw(f'<path d="{VASE}" fill="{hx(VASE_LO)}"/>')
    c.raw(f'<path d="{VASE_UP_PATH}" fill="{hx(VASE_UP)}"/>')
    if tier > 1:
        c.raw(f'<clipPath id="vase"><path d="{VASE}"/></clipPath>')
        n = 40 if tier == 2 else 300
        c.flush()
        inner = Canvas()
        for _ in range(n):  # 近垂直短劃順瓶身
            x, y = r.range(132, 256), r.range(334, 464)
            ln = r.range(5, 11)
            if y < vase_arc_y(x) < y + ln: ln = max(2.0, vase_arc_y(x) - y)
            if y < vase_arc_y(x):
                base = mix(VASE_UP, rgb('#d8a845'), r())
            else:
                base = mix(VASE_LO, VASE_SH, r.range(0.1, 0.9))
                if x < 162: base = mix(base, VASE_SH, 0.45)  # 左側陰影
            inner.stroke([(x, y), (x + r.range(-1.5, 1.5), y + ln)],
                         jit(r, base, 0.04), r.range(2.4, 3.4))
        inner.flush()
        c.parts.append('<g clip-path="url(#vase)">' + '\n'.join(inner.parts) + '</g>')
        c.subpaths += inner.subpaths
        # 反光斑（實色淺赭，非半透明）
        c.raw(f'<path d="{blob_path(r, 206, 390, 3.6, squash=1.6, rough=0.35)}" fill="{hx(rgb("#dbc48a"))}"/>')
    # 藍色瓶身線：沿上下段分界的下凹弧；瓶底線近直微弧
    arc = [(140 + 110 * t / 16, vase_arc_y(140 + 110 * t / 16)) for t in range(17)]
    c.stroke(arc, BLUE, 1.8)
    bot = [(164 + 62 * t / 10, 457.5 + 3.2 * math.sin(math.pi * t / 10)) for t in range(11)]
    c.stroke(bot, mix(BLUE, VASE_SH, 0.35), 1.4)

def draw_stems(c, r, tier):
    stems = [  # 由花頭往瓶口
        [(208, 92), (200, 180), (196, 300), (196, 352)],
        [(150, 188), (158, 260), (172, 352)],
        [(106, 285), (140, 330), (176, 354)],
        [(299, 282), (262, 322), (222, 354)],
        [(326, 196), (300, 250), (248, 330), (224, 354)],
        [(56, 200), (96, 268), (150, 340), (178, 354)],
    ]
    for pts in stems:
        c.stroke(pts, jit(r, mix(STEM, DISC[1], 0.35), 0.08), 3.4 if tier == 1 else 2.8)
        if tier > 1:
            c.stroke([(x + 2, y) for x, y in pts], mix(STEM, BG, 0.35), 1.6)

def sepal_spikes(c, r, f, spec, tier=3):
    """綠色萼片：自花頭邊緣朝 spec 方向扇出的彎曲綠筆觸（非三角形葉片），
    畫在花瓣之後層，尖端伸出瓣緣外露；深綠與亮綠交錯、一致彎向。"""
    center, spread, length_f, n = spec
    if tier == 1: n = max(6, n // 3)  # 一檔只標萼片走向
    for i in range(n):
        a = math.radians(center - spread / 2 + spread * (i + r.range(0.1, 0.9)) / n)
        if r() < 0.08: continue  # 缺口
        bend = r.range(0.25, 0.55)  # 一致旋彎，如原圖捲曲萼片
        r0 = f['r'] * r.range(0.45, 0.65)
        r1 = f['r'] * length_f * r.range(0.82, 1.10)
        pts = []
        for k in range(5):
            t = k / 4
            rr = r0 + (r1 - r0) * t
            aa = a + bend * t * t
            pts.append((f['x'] + rr * math.cos(aa), f['y'] + rr * 0.94 * math.sin(aa)))
        col = rgb('#435c2e') if i % 2 else mix(GREEN[1], GREEN[2], 0.3)
        c.stroke(pts, jit(r, col, 0.07), r.range(3.2, 4.2) if tier == 1 else r.range(2.6, 3.8))

def draw_disc(c, r, f, tier):
    x, y, rad = f['x'], f['y'], f['r']
    # 外緣枯瓣短刺
    parts = []
    n = 20
    for i in range(n):
        a = i / n * 2 * math.pi + r.range(-0.1, 0.1)
        if r() < 0.22: continue
        ln = rad * r.range(0.90, 1.14)
        parts.append(petal_shape(x, y, a, ln, rad * 0.16, r.range(-0.3, 0.3)))
    c.raw(f'<path d="{" ".join(parts)}" fill="{hx(mix(PETAL[1], DISC[2], 0.45))}"/>', n=len(parts))
    c.raw(f'<path d="{blob_path(r, x, y, rad * 0.94)}" fill="{hx(DISC[1])}"/>')
    if f.get('spot'):
        sx, sy = x + r.range(-6, 6), y + r.range(-4, 8)
        sr = rad * (0.24 if f['spot'] == 'green' else 0.18)
        col = mix(GREEN_SPOT, DISC[1], 0.55) if f['spot'] == 'green' else mix(DISC[2], GREEN_SPOT, 0.35)
        c.raw(f'<path d="{blob_path(r, sx, sy, sr, rough=0.18)}" fill="{hx(col)}"/>')
    if tier == 1: return
    # 種子點：同心切線 + 大幅擾動，顏色依半徑分帶（外緣較亮）
    cnt = int(rad * (0.8 if tier == 2 else 6))
    for _ in range(cnt):
        a = r.range(0, 2 * math.pi); d = math.sqrt(r()) * rad * 0.90
        px, py = x + d * math.cos(a), y + d * 0.94 * math.sin(a)
        band = d / rad + r.range(-0.18, 0.18)
        col = DISC[min(3, max(0, int(band * 3.6)))]
        if f.get('spot') == 'green' and d < rad * 0.27 and r() < 0.25:
            col = mix(GREEN_SPOT, DISC[1], r.range(0, 0.6))
        tang = a + math.pi / 2 + r.range(-0.9, 0.9)
        ln = r.range(3, 6.5)
        c.stroke([(px, py), (px + ln * math.cos(tang), py + ln * math.sin(tang))],
                 jit(r, mix(col, DISC[1], 0.25), 0.09), r.range(2.4, 3.4))

def draw_petal_flower(c, r, f, tier):
    x, y, rad = f['x'], f['y'], f['r']
    droop = f['t'] == 'droop'
    if f.get('sepal'): sepal_spikes(c, r, f, f['sepal'], tier)
    palette = PETAL_PALE if f.get('pale') else PETAL
    # 底層實色（瓣間不露背景）
    if droop:
        c.raw(f'<path d="{blob_path(r, x, y - rad * 0.18, rad * 0.62, squash=0.8, rough=0.16)}" '
              f'fill="{hx(mix(palette[0], DISC[1], 0.35))}"/>')
    else:
        c.raw(f'<path d="{blob_path(r, x, y, rad * 0.88, rough=0.13)}" '
              f'fill="{hx(mix(palette[0], DISC[1], 0.30))}"/>')
    # 瓣片：兩層，內層較短較亮
    for layer, (cnt, lf, wf) in enumerate([(13, 1.05, 0.30), (10, 0.78, 0.27)]):
        by_color = {}
        for i in range(cnt):
            a = i / cnt * 2 * math.pi + layer * 0.24 + r.range(-0.10, 0.10)
            if r() < 0.10: continue  # 缺瓣
            if droop:  # 垂頭側面：瓣向下方束狀垂落，角度壓縮到下半平面
                a = math.pi / 2 + math.sin(a - math.pi / 2) * 1.85 + f.get('bias', 0)
            ln = rad * lf * r.range(0.78, 1.18)
            if droop: ln *= 0.72 + 0.5 * max(0.0, math.sin(a))
            bend = r.range(-0.5, 0.5) + (0.25 if droop and math.sin(a) < 0 else 0)
            col = palette[min(len(palette) - 1, layer + (1 if r() < 0.5 else 0))]
            if droop and r() < 0.30: col = mix(col, DISC[1], 0.45)  # 陰影瓣
            by_color.setdefault(hx(jit(r, col, 0.05)), []).append(
                petal_shape(x, y, a, ln, rad * wf * (0.55 if f.get('thin') else 1) * r.range(0.8, 1.25), bend))
        for col, parts in by_color.items():
            c.raw(f'<path d="{" ".join(parts)}" fill="{col}"/>', n=len(parts))
    # 花心
    center = f.get('center', 'dark')
    cr = rad * (0.47 if not droop else 0.36)
    ccol = ORANGE[1] if center == 'orange' else rgb('#5e3d16')
    if droop: ccol = mix(DISC[1], PETAL[0], 0.4)
    cy_off = -rad * 0.22 if droop else 0
    cx_off = 0
    if center == 'side-dark':
        # 左花側面花心：偏左下、傾斜橢圓、赭紅緣包深色種子盤
        cx_off, cy_off = -rad * 0.26, rad * 0.08
        cr = rad * 0.44
        def ell(cx, cy, rx, ry, rot):
            pts = []
            for i in range(28):
                a = i / 28 * 2 * math.pi
                ex, ey = rx * math.cos(a), ry * math.sin(a)
                pts.append((cx + ex * math.cos(rot) - ey * math.sin(rot),
                            cy + ex * math.sin(rot) + ey * math.cos(rot)))
            return 'M' + ' L'.join(f'{px:.1f} {py:.1f}' for px, py in pts) + ' Z'
        c.raw(f'<path d="{ell(x + cx_off, y + cy_off, cr, cr * 0.72, -0.42)}" '
              f'fill="{hx(rgb("#8a4d1c"))}"/>')
        c.raw(f'<path d="{ell(x + cx_off - cr * 0.10, y + cy_off + cr * 0.06, cr * 0.78, cr * 0.54, -0.42)}" '
              f'fill="{hx(rgb("#3d2410"))}"/>')
    else:
        c.raw(f'<path d="{blob_path(r, x, y + cy_off, cr, rough=0.14)}" fill="{hx(ccol)}"/>')
    if center == 'orange':
        ring = [(x + cr * 0.72 * math.cos(a), y + cy_off + cr * 0.72 * math.sin(a))
                for a in [i / 24 * 2 * math.pi for i in range(25)]]
        c.stroke(ring, ORANGE[0], 2.2)
    if f.get('sepal_mass'):  # 右下垂頭左側綠萼團：壓在瓣基上、露於瓶身上方
        mx, my = x - rad * 0.60, y - rad * 0.16
        c.raw(f'<path d="{blob_path(r, mx, my, rad * 0.36, squash=0.82, rough=0.24)}" '
              f'fill="{hx(mix(GREEN[0], DISC[1], 0.28))}"/>')
        if tier > 1:  # 萼團上的捲曲綠筆觸
            for i in range(7 if tier == 2 else 26):
                a = r.range(math.radians(150), math.radians(300))
                d = math.sqrt(r()) * rad * 0.34
                px, py = mx + d * math.cos(a), my + d * 0.82 * math.sin(a)
                ln = r.range(6, 13)
                c.stroke([(px, py), (px + ln * math.cos(a + 0.7), py + ln * math.sin(a + 0.7))],
                         jit(r, mix(GREEN[0], GREEN[1], r()), 0.08), r.range(2.2, 3.2))
    if tier == 1: return
    # 放射厚塗筆觸（瓣面）
    cnt = int(rad * (1.1 if tier == 2 else 8))
    for _ in range(cnt):
        a = r.range(0, 2 * math.pi)
        if droop: a = math.pi / 2 + math.sin(a - math.pi / 2) * 1.85 + f.get('bias', 0)
        d0 = rad * r.range(0.32, 0.78); ln = rad * r.range(0.12, 0.26)
        px, py = x + d0 * math.cos(a), y + d0 * 0.94 * math.sin(a)
        if f.get('sepal_mass') and (px - (x - rad * 0.60)) ** 2 + (py - (y - rad * 0.16)) ** 2 < (rad * 0.42) ** 2:
            continue  # 不蓋住綠萼團
        col = r.pick(palette)
        if droop and r() < 0.32: col = mix(col, DISC[0], 0.5)
        c.stroke([(px, py), (px + ln * math.cos(a + r.range(-0.15, 0.15)),
                             py + ln * math.sin(a + r.range(-0.15, 0.15)))],
                 jit(r, mix(col, palette[1], 0.35), 0.06), r.range(3.0, 4.2))
    # 花心種子點
    cnt = int(cr * (1.6 if tier == 2 else 7) * (0.45 if center == 'side-dark' else 1))
    for _ in range(cnt):
        a = r.range(0, 2 * math.pi); d = math.sqrt(r()) * cr * (0.60 if center == 'side-dark' else 0.9)
        px, py = x + cx_off + d * math.cos(a), y + cy_off + d * 0.85 * math.sin(a)
        col = r.pick(ORANGE) if center == 'orange' else (mix(rgb('#241305'), rgb('#5e3a18'), r()) if center == 'side-dark' else mix(DISC[0], DISC[2], r()))
        ln = r.range(2.5, 5)
        tang = a + math.pi / 2 + r.range(-1, 1)
        c.stroke([(px, py), (px + ln * math.cos(tang), py + ln * math.sin(tang))],
                 jit(r, col, 0.10), r.range(1.9, 2.8))

def draw_bud(c, r, f, tier):
    x, y, rad = f['x'], f['y'], f['r']
    if rad > 20:  # 左下垂芽：短弧莖自上方垂落＋莖頂綠葉（壓在背景上，不連瓶口）
        arc = _smooth([(100, 290), (90, 306), (84, 324), (78, 341)], seg=8)
        c.stroke(arc, mix(STEM, GREEN[1], 0.45), 3.2 if tier == 1 else 2.7)
        c.raw(f'<path d="{petal_shape(102, 288, math.radians(192), 32, 11, 0.30)}" '
              f'fill="{hx(mix(GREEN[1], GREEN[2], 0.45))}"/>')
    parts = []  # 萼片向下垂散，不作放射球
    for i in range(15):
        a = math.pi / 2 + math.sin(i / 15 * 2 * math.pi) * 1.7 + r.range(-0.1, 0.1)
        if r() < 0.15: continue
        ln = rad * r.range(0.85, 1.45) * (0.7 + 0.5 * max(0.0, math.sin(a)))
        parts.append(petal_shape(x, y - rad * 0.2, a, ln, rad * 0.11, r.range(-0.3, 0.3)))
    c.raw(f'<path d="{" ".join(parts)}" fill="{hx(mix(GREEN[1], PETAL[1], 0.25))}"/>', n=len(parts))
    c.raw(f'<path d="{blob_path(r, x, y, rad * 0.66, squash=1.2, rough=0.16)}" fill="{hx(mix(GREEN[1], PETAL[1], 0.4))}"/>')
    if tier == 1: return
    cnt = int(rad * (1 if tier == 2 else 5))
    for _ in range(cnt):
        a = math.pi / 2 + math.sin(r.range(0, 2 * math.pi)) * 1.7
        d = math.sqrt(r()) * rad * 0.8
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        col = mix(r.pick(GREEN), PETAL[2], r.range(0, 0.45))
        ln = r.range(4, 9)
        c.stroke([(px, py), (px + ln * math.cos(a), py + ln * math.sin(a))],
                 jit(r, col, 0.08), r.range(2.0, 3.0))

def _smooth(pts, seg=6):
    """Catmull-Rom 平滑，筆畫成連續曲線而非折線。"""
    if len(pts) < 3: return pts
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(seg):
            t = j / seg; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                             (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                             (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out

def draw_signature(c, tier):
    """Vincent 簽名：可讀 cursive 筆跡（6.2 描形），斜降、整體落在瓶身上段
    橙色帶內、藍線弧之上。一檔依指引 6 只標走向與位置。"""
    if tier == 1:
        c.stroke(_smooth([(143, 374), (158, 383), (176, 390), (192, 396)]), BLUE, 2.0)
        return
    # 字母筆畫（本地座標：基線 y=14，V/t 升部至 y≈0；逐字可辨、基線連筆）
    strokes = [
        [(0, 1), (1.5, 7), (3.5, 13), (5.5, 15), (8, 9), (10.5, 2.5), (12, 1), (12.5, 4)],  # V
        [(12.5, 10), (14, 13), (15.5, 14.5)],                                               # 連筆
        [(16, 8.5), (15.3, 12), (15.8, 14.8), (17.8, 14.2)],                                # i
        [(16.2, 4.6), (16.9, 6.2)],                                                         # i 點
        [(17.8, 14.2), (19.2, 13), (19.6, 9)],                                              # 連筆入 n
        [(19.6, 14.8), (19.8, 9.2), (21.5, 7.8), (23.8, 8.6), (24.3, 11), (24.2, 14.8)],    # n
        [(24.2, 14.8), (26, 13.8), (27.5, 11)],                                             # 連筆
        [(30.5, 9.2), (28.2, 8.2), (26.4, 10.4), (26.8, 13.6), (29.2, 14.8), (31.2, 13.4)],  # c
        [(31.2, 13.4), (32.8, 11.4), (34.6, 9.6), (36.2, 8.8), (36.6, 10.6),
         (34.4, 12.2), (33.4, 14.2), (35.4, 15.2), (37.8, 14.2)],                           # e
        [(37.8, 14.2), (39.4, 13), (39.8, 9.2)],                                            # 連筆入 n
        [(39.8, 14.8), (40, 9.2), (41.7, 7.8), (44, 8.6), (44.5, 11), (44.4, 14.8)],        # n
        [(44.4, 14.8), (46.4, 13.6), (48, 10)],                                             # 連筆入 t
        [(50.6, 1.6), (49.2, 7), (48.4, 12.4), (49.6, 15), (52, 14.2)],                     # t
        [(45.6, 6.8), (49.6, 6), (53.4, 5.4)],                                              # t 橫畫
    ]
    ox, oy, slope, shear = 136, 366, 0.34, 0.16
    for st in strokes:
        pts = [(ox + dx + (14 - dy) * shear, oy + dy + dx * slope) for dx, dy in st]
        c.stroke(_smooth(pts), BLUE, 1.7)

def build(tier):
    r = Rng(20261220 + tier)
    c = Canvas()
    draw_background(c, r, tier)
    draw_table(c, r, tier)
    draw_stems(c, r, tier)
    draw_vase(c, r, tier)
    for f0 in FLOWERS:
        f = dict(f0)
        if f['t'] != 'bud':
            f['r'] = f['r'] * 1.07
            f['x'] = 190 + (f['x'] - 190) * 1.0
            f['y'] = 215 + (f['y'] - 215) * 0.97
        if f['t'] == 'disc': draw_disc(c, r, f, tier)
        elif f['t'] == 'bud': draw_bud(c, r, f, tier)
        else: draw_petal_flower(c, r, f, tier)
    draw_signature(c, tier)
    return c

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    for tier in (1, 2, 3):
        c = build(tier)
        path = os.path.join(here, f'tier{tier}.svg')
        with open(path, 'w') as fh: fh.write(c.svg())
        print(f'tier{tier}: subpaths={c.subpaths} bytes={os.path.getsize(path)}')
