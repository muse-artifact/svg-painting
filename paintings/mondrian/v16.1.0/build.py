#!/usr/bin/env python3
# 蒙德里安《紅、藍、黃的構成》(Composition II in Red, Blue, and Yellow, 1930)
# 三檔重繪產生器（指引 16.1.0，技法依 1.4 特徵查表，見 features.md）
# 原圖: ~/workspace/gallery-split/multifile/assets/mondrian/original.jpg
#   (1262x1280, 含畫框邊; 畫面邊界約 x28-1243, y28-1250, 像素掃描量測)
# 量測換算 (380x382 畫布): 垂直黑線 x81.3-92.9 全高, x337.2-349.7 下段;
#   水平黑線 y113.2-136.3 左段(粗), y275.8-285.8 全寬,
#   y324.6-341.1 右小段且右端止於 x374.5 (不到邊);
#   簽名 P x43.2-46.3, M x56.3-61.9, 30 x71.3-77.3, y374.4-379.6
# 像素取樣中位數: 紅 #dd271f, 藍 #015c9e, 黃 #efdb6e, 黑 #0d1210,
#   白分區 #e4e3df/#e7e7e5/#e7e6e8/#eeedee
# 16.1.0 落實: 粒度不可見級距 (三檔筆寬 1.0, 高覆蓋約 7300 筆, 色階拉密 41 級);
#   無漸層/無半透明疊加/無 blur -- 全檔不用 gradient 與 opacity,
#   低對比平塗場以不透明筆觸 + 明度差 +-1.1% 達成 (指引 opacity 0.35 的等效對比);
#   龜裂紋與簽名亦不透明, 以顏色貼近底色控制對比。
import colorsys, math, os

W, H = 380, 382
RED, BLUE, YELLOW, BLACK = '#dd271f', '#015c9e', '#efdb6e', '#101312'
WHITES = ['#e4e3df', '#e7e7e5', '#e7e6e8', '#eeedee']  # 左上/左中/底部/右小
BASE = '#e7e6e3'
LINES = [  # 黑線 (x, y, w, h)
    (81.3, 0, 11.6, H),              # 垂直主線
    (337.2, 275.8, 12.5, H - 275.8),  # 垂直右下
    (0, 113.2, 92.9, 23.1),          # 水平左段 (較粗)
    (0, 275.8, W, 10.0),             # 水平全寬
    (337.2, 324.6, 37.3, 16.5),      # 水平右小段 (右端不到邊)
]
WHITE_REGIONS = [  # (x, y, w, h, color)
    (0, 0, 81.3, 113.2, WHITES[0]),
    (0, 136.3, 81.3, 139.5, WHITES[1]),
    (92.9, 285.8, 244.3, H - 285.8, WHITES[2]),
    (349.7, 285.8, W - 349.7, 38.8, WHITES[3]),
]
PLANES = [  # 色塊 (x, y, w, h, color)
    (92.9, 0, W - 92.9, 275.8, RED),
    (0, 285.8, 81.3, H - 285.8, BLUE),
    (349.7, 341.1, W - 349.7, H - 341.1, YELLOW),
]
# 低對比平塗場區域: (x, y, w, h, 底色); 筆觸數依面積密度算 (高覆蓋)
FIELD_REGIONS = [(x, y, w, h, c) for x, y, w, h, c in WHITE_REGIONS + PLANES]
# 黑線質感區 (內縮 1, 避免溢出微晃邊): 筆觸壓在黑線之上
BLACK_FIELD = [(x + 1, y + 1, w - 2, h - 2, BLACK) for x, y, w, h in LINES]

s = 20261220
def rnd():  # Park-Miller, 固定種子
    global s
    s = (s * 16807) % 2147483647
    return (s - 1) / 2147483646

def rect(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            + rect(0, 0, W, H, BASE) + body + '</svg>')

def base_planes():
    return ''.join(rect(*p[:4], p[4]) for p in WHITE_REGIONS + PLANES)

def shift_lightness(hexc, dl):
    r, g, b = (int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l + dl)), sat)
    return '#%02x%02x%02x' % tuple(round(v * 255) for v in (r, g, b))

def flat_field(x, y, w, h, base, n, length, width, dl_max):
    """低對比平塗場: 近水平短筆觸, 不透明, 明度差 dl_max 內, 41 級量化, 同色合併。"""
    buckets = {}
    for _ in range(n):
        cx, cy = x + rnd() * w, y + rnd() * h
        ln = length[0] + rnd() * (length[1] - length[0])
        dy = (rnd() - .5) * 0.9
        dl = round((rnd() * 2 - 1) * 20) / 20 * dl_max
        col = shift_lightness(base, dl)
        buckets.setdefault(col, []).append(
            f'M{cx:.1f} {cy:.1f}L{cx + ln:.1f} {cy + dy:.1f}')
    return ''.join(
        f'<path d="{"".join(v)}" stroke="{k}" stroke-width="{width}" fill="none" '
        f'stroke-linecap="round"/>' for k, v in buckets.items())

def field_layer(regions, density, length, width, dl_max, prefix):
    """density: 每單位面積筆觸數。回傳 (defs, groups), 每區 clip。"""
    defs, groups = '', ''
    for i, (x, y, w, h, c) in enumerate(regions):
        defs += f'<clipPath id="{prefix}{i}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/></clipPath>'
        n = max(4, round(w * h * density))
        groups += (f'<g clip-path="url(#{prefix}{i})">'
                   + flat_field(x, y, w, h, c, n, length, width, dl_max) + '</g>')
    return defs, groups

CRACK = '#dbd4c6'
CRACK_COUNTS = [130, 30, 18, 3]  # 左上最密, 左中/底部稀疏, 右小幾乎無
def craquelure(scale, step, width):
    """龜裂紋: 長直折線網絡, 不透明, 顏色貼近白底控制對比, clip 在白區內。"""
    defs, groups = '', ''
    for i, (x, y, w, h, _c) in enumerate(WHITE_REGIONS):
        defs += f'<clipPath id="cw{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
        out = []
        for _ in range(round(CRACK_COUNTS[i] * scale)):
            cx, cy = x + rnd() * w, y + rnd() * h
            a = rnd() * 2 * math.pi
            pts = [(cx, cy)]
            for _ in range(8 + int(rnd() * 6)):
                a += (rnd() - .5) * 0.7
                d = step * (0.7 + rnd() * 0.6)
                cx += d * math.cos(a); cy += d * math.sin(a)
                pts.append((cx, cy))
            out.append('M' + 'L'.join(f'{p:.1f} {q:.1f}' for p, q in pts))
        groups += (f'<g clip-path="url(#cw{i})"><path d="{"".join(out)}" '
                   f'stroke="{CRACK}" stroke-width="{width}" fill="none"/></g>')
    return defs, groups

def wobble_line(x, y, w, h):
    """黑線: 邊緣微晃 path, 振幅 0.6, 節點間距約 18。"""
    pts_l, pts_r = [], []
    n = max(4, int(max(w, h) / 18))
    for i in range(n + 1):
        t = i / n
        if h >= w:
            pts_l.append((x + (rnd() - .5) * 0.6, y + h * t))
            pts_r.append((x + w + (rnd() - .5) * 0.6, y + h * t))
        else:
            pts_l.append((x + w * t, y + (rnd() - .5) * 0.6))
            pts_r.append((x + w * t, y + h + (rnd() - .5) * 0.6))
    d = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts_l)
    d += 'L' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in reversed(pts_r)) + 'Z'
    return f'<path d="{d}" fill="{BLACK}"/>'

def black_lines():
    return ''.join(wobble_line(*l) for l in LINES)

# 簽名 P M 30: 手寫簽名依指引 6.2 視覺描形; 座標照量測, 三檔作固定形狀。
# P 碗圓弧, M 中谷淺, 30 較小且略低。
SIG = ('M43.4 379.6L43.4 374.8M43.4 374.8L45.2 374.8Q46.4 375.0 46.3 376.1'
       'Q46.2 377.2 45.0 377.3L43.4 377.3'                                # P
       'M56.5 379.6L56.7 374.6L59.1 377.6L61.6 374.6L61.8 379.6'          # M
       'M71.4 375.9L73.9 375.8L72.5 377.5L74.0 377.6L73.9 379.3L71.4 379.3'  # 3
       'M75.9 376.1Q77.3 376.1 77.3 377.7Q77.3 379.3 75.9 379.3'
       'Q74.7 379.3 74.7 377.7Q74.7 376.1 75.9 376.1Z')                    # 0
SIGNATURE = (f'<path d="{SIG}" stroke="#062a44" stroke-width="0.65" fill="none" '
             f'stroke-linecap="round" stroke-linejoin="round"/>')
# 一檔文字分級: 簡化筆畫標簽名欄位與位置 (指引第 6 節)
SIG_MARK = ('<path d="M43.4 379.6L43.4 374.8M56.5 379.6L56.7 374.6M71.5 379.3L71.5 375.9" '
            'stroke="#062a44" stroke-width="0.8" fill="none"/>')

# ---------- 一檔: 構圖骨架 ----------
tier1 = svg(base_planes() + ''.join(rect(*l, BLACK) for l in LINES) + SIG_MARK)

# ---------- 二檔: 質感與細節 ----------
# 低對比平塗場 (筆觸較長較寬、數量少, 仍不透明低對比) + 龜裂 + 微晃黑線 + 簽名
d2, g2 = field_layer(FIELD_REGIONS, 1/650, (14, 36), 1.7, 0.009, 'f')
dc2, gc2 = craquelure(0.3, 4.5, 0.25)
tier2 = svg(f'<defs>{d2}{dc2}</defs>' + base_planes() + g2 + gc2
            + black_lines() + SIGNATURE)

# ---------- 三檔: 規則產生筆觸 ----------
# 粒度不可見: 筆寬 1.0, 高覆蓋 (密度 1/20, 約 7300 筆), 色階拉密
# 平塗底層 -> 低對比平塗場 -> 龜裂 -> 黑線 -> 黑線質感 -> 簽名固定形狀
d3, g3 = field_layer(FIELD_REGIONS, 1/20, (6, 12), 1.0, 0.011, 'r')
dc3, gc3 = craquelure(1.0, 3.4, 0.22)
db3, gb3 = field_layer(BLACK_FIELD, 1/26, (5, 10), 1.0, 0.02, 'b')
tier3 = svg(f'<defs>{d3}{dc3}{db3}</defs>' + base_planes() + g3 + gc3
            + black_lines() + gb3 + SIGNATURE)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    for i, t in enumerate([tier1, tier2, tier3], 1):
        p = os.path.join(here, f'tier{i}.svg')
        with open(p, 'w') as f:
            f.write(t)
        sub = t.count('M') + t.count('<rect') + t.count('<circle')
        print(f'tier{i}: subpaths~{sub} bytes={len(t)} -> {p}')
