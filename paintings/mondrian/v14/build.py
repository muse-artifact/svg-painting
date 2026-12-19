#!/usr/bin/env python3
# 蒙德里安《紅、藍、黃的構成》(Composition II in Red, Blue, and Yellow, 1930)
# 三檔重繪產生器（指引 v14，技法依 1.4 特徵查表，見 features.md）
# 原圖: ~/workspace/gallery-split/multifile/assets/mondrian/original.jpg
#   (Wikimedia Commons 1280px 版, 含畫框邊; 量測以畫面邊界為準, 沿用舊版座標表)
# 量測 (畫面比例): 垂直黑線 x .215-.245 (全高), x .887-.916 (下段);
#   水平黑線 y .299-.359 (左段, 較粗), y .720-.748 (全寬), y .849-.892 (右小段)
#   紅塊 x .245-1, y 0-.720; 藍塊 x 0-.215, y .748-1; 黃塊 x .916-1, y .892-1
# 像素取樣: 白 ~#e6e6e4, 紅 #de261c, 藍 #015b9e, 黃 #eedb6c
# v14 (相對 v13, 參數級, 特徵識別不變; 無漸層/半透明疊加, 平塗場 opacity 0.35 為指引參數):
#   白 #e7e5de 偏暖偏黃 -> #e6e5e1 中性微暖 (分區取樣 #e3e1dd-#e7e7e5);
#   紅 #de2820/黃 #eedb6e 取樣中位數, 黑 #121211;
#   簽名依原圖縮小右移貼下緣 (P 約 x50, 30 貼黑線), 筆畫 0.7;
#   龜裂紋改長直折線 (轉角小、步長大), 底部白區權重再降, 近原圖網絡感;
#   平塗場明度差壓至 +-2.0% 內、筆觸縮短變細, 減少紅面橫向條紋感。
import colorsys, math, os

W, H = 380, 382
WHITE, RED, BLUE, YELLOW, BLACK = '#e6e5e1', '#de2820', '#015c9e', '#eedb6e', '#121211'
CRACK = '#b0a898'  # 暖灰龜裂紋
LINES = [  # 黑線 (x, y, w, h)
    (81.5, 0, 11.4, H),           # 垂直主線
    (336.9, 275, 11.3, H - 275),  # 垂直右下
    (0, 114, 92.9, 23),           # 水平左段 (較粗)
    (0, 275, W, 11),              # 水平全寬
    (336.9, 324, W - 336.9, 17),  # 水平右小段
]
PLANES = [  # 色塊 (x, y, w, h, color)
    (92.9, 0, W - 92.9, 275, RED),
    (0, 286, 81.5, H - 286, BLUE),
    (348.2, 341, W - 348.2, H - 341, YELLOW),
]
WHITE_REGIONS = [  # 白色區 (x, y, w, h)
    (0, 0, 81.5, 114),
    (0, 137, 81.5, 138),
    (92.9, 286, 244, H - 286),
    (348.2, 286, W - 348.2, 38),
]
# 低對比平塗場區域: (x, y, w, h, 底色, 三檔筆觸數)
FIELD_REGIONS = [
    (92.9, 0, W - 92.9, 275, RED, 2350),
    (0, 0, 81.5, 275, WHITE, 620),        # 含左段黑線帶, 由黑線壓上遮住
    (0, 286, 81.5, H - 286, BLUE, 240),
    (92.9, 286, 244, H - 286, WHITE, 820),
    (348.2, 286, W - 348.2, 38, WHITE, 45),
    (348.2, 341, W - 348.2, H - 341, YELLOW, 65),
]

s = 20261219
def rnd():  # Park-Miller, 固定種子
    global s
    s = (s * 16807) % 2147483647
    return (s - 1) / 2147483646

def rect(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            + rect(0, 0, W, H, WHITE) + body + '</svg>')

def planes():
    return ''.join(rect(*p[:4], p[4]) for p in PLANES)

def shift_lightness(hexc, dl):
    """HSL 明度平移 dl (絕對值 <=0.03, 即 +-3%)。"""
    r, g, b = (int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l + dl)), sat)
    return '#%02x%02x%02x' % tuple(round(v * 255) for v in (r, g, b))

def flat_field(x, y, w, h, base, n, length, width):
    """低對比平塗場: 近水平短筆觸, 明度差 +-3% 內, opacity 0.35, 同色合併。"""
    buckets = {}
    for _ in range(n):
        cx, cy = x + rnd() * w, y + rnd() * h
        ln = length[0] + rnd() * (length[1] - length[0])
        dy = (rnd() - .5) * 1.2
        dl = round((rnd() * 2 - 1) * 10) / 500  # 量化至 21 級, |dl| <= 0.020
        col = shift_lightness(base, dl)
        buckets.setdefault(col, []).append(
            f'M{cx:.1f} {cy:.1f}L{cx + ln:.1f} {cy + dy:.1f}')
    return ''.join(
        f'<path d="{"".join(v)}" stroke="{k}" stroke-width="{width}" fill="none" '
        f'stroke-linecap="round" opacity="0.35"/>' for k, v in buckets.items())

CRACK_WEIGHTS = [3.6, 1.0, 0.35, 0.2]  # 依原圖: 左上白區最密, 底部稀疏
def craquelure(regions, total, step, width, opacity):
    """細密龜裂紋: 短步隨機折線, 依原圖分布加權分配, clip 在白色區內。"""
    areas = [r[2] * r[3] * CRACK_WEIGHTS[i] for i, r in enumerate(regions)]
    defs = ''.join(
        f'<clipPath id="cw{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
        for i, (x, y, w, h) in enumerate(regions))
    groups = ''
    for i, (x, y, w, h) in enumerate(regions):
        n = round(total * areas[i] / sum(areas))
        out = []
        for _ in range(n):
            cx, cy = x + rnd() * w, y + rnd() * h
            a = rnd() * 2 * math.pi
            pts = [(cx, cy)]
            for _ in range(6 + int(rnd() * 5)):
                a += (rnd() - .5) * 0.55  # 轉角小: 長直折線網絡, 不捲曲
                d = step * (0.7 + rnd() * 0.6)
                cx += d * math.cos(a); cy += d * math.sin(a)
                pts.append((cx, cy))
            out.append('M' + 'L'.join(f'{p:.1f} {q:.1f}' for p, q in pts))
        groups += (f'<g clip-path="url(#cw{i})"><path d="{"".join(out)}" '
                   f'stroke="{CRACK}" stroke-width="{width}" fill="none" '
                   f'opacity="{opacity}"/></g>')
    return f'<defs>{defs}</defs>' + groups

def wobble_line(x, y, w, h):
    """黑線: 邊緣微晃 path, 振幅 0.7 (舊版 1.6), 節點間距約 18。"""
    pts_l, pts_r = [], []
    n = max(4, int(max(w, h) / 18))
    for i in range(n + 1):
        t = i / n
        if h >= w:
            pts_l.append((x + (rnd() - .5) * 0.7, y + h * t))
            pts_r.append((x + w + (rnd() - .5) * 0.7, y + h * t))
        else:
            pts_l.append((x + w * t, y + (rnd() - .5) * 0.7))
            pts_r.append((x + w * t, y + h + (rnd() - .5) * 0.7))
    d = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts_l)
    d += 'L' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in reversed(pts_r)) + 'Z'
    return f'<path d="{d}" fill="{BLACK}"/>'

def black_lines():
    return ''.join(wobble_line(*l) for l in LINES)

# 簽名 P M 30 (藍塊左下): 內容已知但為手寫簽名, 依指引 6.2 視覺描形近似。
# 原圖字距寬、筆畫細、貼近下緣; 座標直接以畫布單位寫, 三檔作固定形狀。
SIG = ('M50.5 379.2L50.5 375.4M50.5 375.4L53.6 375.4L53.6 377.4L50.5 377.4'  # P
       'M60.5 379.2L60.5 375.4L63.2 378.2L65.9 375.4L65.9 379.2'              # M
       'M71.5 376.2L74.3 376.2L72.6 378L74.5 378L74.5 379.4L71.5 379.4'       # 3 (較小)
       'M76.4 376.4L79 376.4L79 379.4L76.4 379.4Z')                           # 0 近似
SIGNATURE = (f'<path d="{SIG}" stroke="#06283f" stroke-width="0.7" fill="none" '
             f'opacity="0.8" stroke-linecap="round"/>')
# 一檔文字分級: 只以簡化筆畫標出簽名欄位與位置 (指引第 6 節)
SIG_MARK = ('<path d="M50.5 379.2L50.5 375.4M60.5 379.2L60.5 375.4M72 379.4L72 376.2" '
            'stroke="#06283f" stroke-width="0.8" fill="none" opacity="0.7"/>')

# ---------- 一檔: 構圖骨架 (低細節題材, 子路徑可少) ----------
tier1 = svg(planes() + ''.join(rect(*l, BLACK) for l in LINES) + SIG_MARK)

# ---------- 二檔: 質感與細節 ----------
# 低對比平塗場 (筆觸較長較寬、數量少) + 細密龜裂 + 微晃黑線 + 簽名
defs2, groups2 = '', ''
for i, (x, y, w, h, c, _) in enumerate(FIELD_REGIONS):
    defs2 += f'<clipPath id="f{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
    n = max(5, round(w * h / 1150))
    groups2 += (f'<g clip-path="url(#f{i})">'
                + flat_field(x, y, w, h, c, n, (16, 44), 2.6) + '</g>')
body2 = f'<defs>{defs2}</defs>' + planes() + groups2
body2 += craquelure(WHITE_REGIONS, 95, 6.0, 0.28, 0.3)
body2 += black_lines() + SIGNATURE
tier2 = svg(body2)

# ---------- 三檔: 規則產生筆觸 ----------
# 平塗底層 -> 低對比平塗場 (clip 分區) -> 細密龜裂 -> 黑線/簽名固定形狀壓上
defs, groups = '', ''
for i, (x, y, w, h, c, n) in enumerate(FIELD_REGIONS):
    defs += f'<clipPath id="r{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
    groups += (f'<g clip-path="url(#r{i})">'
               + flat_field(x, y, w, h, c, n, (5, 11), 1.7) + '</g>')
body3 = f'<defs>{defs}</defs>' + planes() + groups
body3 += craquelure(WHITE_REGIONS, 320, 5.4, 0.22, 0.2)
body3 += black_lines() + SIGNATURE
tier3 = svg(body3)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    for i, t in enumerate([tier1, tier2, tier3], 1):
        p = os.path.join(here, f'tier{i}.svg')
        with open(p, 'w') as f:
            f.write(t)
        sub = t.count('M') + t.count('<rect') + t.count('<circle')
        print(f'tier{i}: subpaths~{sub} bytes={len(t)} -> {p}')
