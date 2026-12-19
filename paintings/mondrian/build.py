#!/usr/bin/env python3
# 蒙德里安《紅、藍、黃的構成》1930 三檔重繪產生器（指引 v11）
# 原圖: Wikimedia Commons File:Piet Mondriaan, 1930 - Mondrian Composition II
#       in Red, Blue, and Yellow.jpg (1280px 縮圖), 裁切畫面邊界後量測
# 量測 (畫面比例): 垂直黑線 x .215-.245 (全高), x .887-.916 (下段);
#   水平黑線 y .299-.359 (左段), y .720-.748 (全寬), y .849-.892 (右小段)
#   紅塊 x .245-1, y 0-.720; 藍塊 x 0-.215, y .748-1; 黃塊 x .916-1, y .892-1
import subprocess, os

W, H = 380, 382
WHITE, RED, BLUE, YELLOW, BLACK = '#f0eee8', '#dd261b', '#015b9c', '#f0d83e', '#141414'
# 黑線 (x, y, w, h)
LINES = [
    (81.5, 0, 11.4, H),          # 垂直主線
    (336.9, 275, 11.3, H - 275), # 垂直右下
    (0, 114, 92.9, 23),          # 水平左段 (較粗)
    (0, 275, W, 11),             # 水平全寬
    (336.9, 324, W - 336.9, 17), # 水平右小段
]
PLANES = [  # (x, y, w, h, color)
    (92.9, 0, W - 92.9, 275, RED),
    (0, 286, 81.5, H - 286, BLUE),
    (348.2, 341, W - 348.2, H - 341, YELLOW),
]

def rect(x, y, w, h, fill, op=None):
    o = f' opacity="{op}"' if op else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{o}/>'

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            + rect(0, 0, W, H, WHITE) + body + '</svg>')

def base():
    return ''.join(rect(*p[:4], p[4]) for p in PLANES) + \
           ''.join(rect(*l, BLACK) for l in LINES)

# ---------- 一檔 ----------
tier1 = svg(base())

# ---------- 二檔: 質感 ----------
# 手繪邊緣微晃、色面刷痕、白色區龜裂紋、簽名簡化筆畫
s = 20261219
def rnd():
    global s
    s = (s * 16807) % 2147483647
    return (s - 1) / 2147483646

def wobble_line(x, y, w, h):
    # 黑線改為邊緣微晃的 path
    pts_l, pts_r = [], []
    n = max(4, int(max(w, h) / 28))
    for i in range(n + 1):
        t = i / n
        if h >= w:
            pts_l.append((x + (rnd() - .5) * 1.6, y + h * t))
            pts_r.append((x + w + (rnd() - .5) * 1.6, y + h * t))
        else:
            pts_l.append((x + w * t, y + (rnd() - .5) * 1.6))
            pts_r.append((x + w * t, y + h + (rnd() - .5) * 1.6))
    d = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts_l)
    d += 'L' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in reversed(pts_r)) + 'Z'
    return f'<path d="{d}" fill="{BLACK}"/>'

def brush_streaks(x, y, w, h, color, n, op):
    out = []
    for _ in range(n):
        yy = y + rnd() * h
        x0 = x + rnd() * w * .5
        ln = w * (.12 + rnd() * .25)
        out.append(f'M{x0:.1f} {yy:.1f}L{min(x0+ln, x+w):.1f} {yy+(rnd()-.5)*2:.1f}')
    return (f'<path d="{"".join(out)}" stroke="{color}" stroke-width="2.2" '
            f'fill="none" opacity="{op}" stroke-linecap="round"/>')

def craquelure(x, y, w, h, n):
    out = []
    for _ in range(n):
        cx, cy = x + rnd() * w, y + rnd() * h
        a = rnd() * 6.28
        pts = [(cx, cy)]
        for _ in range(3):
            a += (rnd() - .5) * 1.6
            cx += 7 * __import__('math').cos(a); cy += 7 * __import__('math').sin(a)
            pts.append((cx, cy))
        out.append('M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts))
    return (f'<path d="{"".join(out)}" stroke="#c9c4b6" stroke-width="0.4" '
            f'fill="none" opacity="0.4"/>')

body2 = ''.join(rect(*p[:4], p[4]) for p in PLANES)
body2 += brush_streaks(92.9, 0, W - 92.9, 275, '#c41f14', 26, .18)
body2 += brush_streaks(92.9, 0, W - 92.9, 275, '#ef4a38', 18, .15)
body2 += brush_streaks(0, 286, 81.5, H - 286, '#014a80', 10, .35)
body2 += brush_streaks(348.2, 341, W - 348.2, H - 341, '#d9bc22', 4, .4)
body2 += craquelure(4, 4, 72, 104, 14)
body2 += craquelure(4, 142, 72, 128, 16)
body2 += craquelure(98, 290, 232, 86, 20)
body2 += ''.join(wobble_line(*l) for l in LINES)
# 簽名 P M 30 簡化筆畫 (藍塊底部)
sig = ('M38 372L38 364M38 364L43 364L43 368L38 368'      # P
       'M52 372L52 364L56 370L60 364L60 372'              # M
       'M68 365L73 365L70 368L73 368L73 372L68 372')      # 30 近似
body2 += f'<g transform="translate(14 150) scale(0.62)"><path d="{sig}" stroke="#0a2c47" stroke-width="1.4" fill="none"/></g>'
tier2 = svg(body2)

# ---------- 三檔: 規則筆觸 ----------
# 平塗底層 -> 各區域紙紋/刷痕筆觸 (clip 分區) -> 黑線固定形狀壓上
def shade(hexc, f):
    r, g, b = (int(hexc[i:i+2], 16) for i in (1, 3, 5))
    r, g, b = (max(0, min(255, int(v * f))) for v in (r, g, b))
    return f'#{r:02x}{g:02x}{b:02x}'

REGIONS = [  # (x, y, w, h, base, 筆觸數)
    (92.9, 0, W - 92.9, 275, RED, 2100),
    (0, 0, 81.5, 275, WHITE, 700),
    (0, 286, 81.5, H - 286, BLUE, 260),
    (92.9, 286, 244, H - 286, WHITE, 800),
    (348.2, 286, W - 348.2, 38, WHITE, 40),
    (348.2, 341, W - 348.2, H - 341, YELLOW, 60),
]
defs, groups = '', ''
for i, (x, y, w, h, c, n) in enumerate(REGIONS):
    defs += f'<clipPath id="r{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
    buckets = {}
    for _ in range(n):
        cx, cy = x + rnd() * w, y + rnd() * h
        ln = 5 + rnd() * 9
        dy = (rnd() - .5) * 1.6
        f = 0.97 + rnd() * 0.06          # 明度 ±3%
        col = shade(c, f)
        buckets.setdefault(col, []).append(
            f'M{cx:.1f} {cy:.1f}L{cx+ln:.1f} {cy+dy:.1f}')
    paths = ''.join(
        f'<path d="{"".join(v)}" stroke="{k}" stroke-width="2.4" fill="none" '
        f'stroke-linecap="round" opacity="0.35"/>' for k, v in buckets.items())
    groups += f'<g clip-path="url(#r{i})">{paths}</g>'
body3 = f'<defs>{defs}</defs>' + ''.join(rect(*p[:4], p[4]) for p in PLANES)
body3 += groups
body3 += ''.join(wobble_line(*l) for l in LINES)
body3 += f'<g transform="translate(14 150) scale(0.62)"><path d="{sig}" stroke="#0a2c47" stroke-width="1.4" fill="none"/></g>'
tier3 = svg(body3)

os.makedirs(os.path.expanduser('~/workspace/your_files'), exist_ok=True)
for i, t in enumerate([tier1, tier2, tier3], 1):
    p = os.path.expanduser(f'~/workspace/your_files/mondrian-tier{i}.svg')
    open(p, 'w').write(t)
    sub = t.count('M')
    subprocess.run([os.path.expanduser('~/workspace/tools/resvg-0.51.0/resvg'),
                    '-w', '760', p,
                    os.path.expanduser(f'~/workspace/your_files/mondrian-tier{i}.png')],
                   check=True)
    print(f'tier{i}: subpaths~{sub} bytes={len(t)}')
