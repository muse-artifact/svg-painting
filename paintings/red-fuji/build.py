#!/usr/bin/env python3
"""凱風快晴（赤富士）三檔產生器。依指引 v11：文字分級、子路徑規模、固定種子。"""
import math, os, re, subprocess, sys

W, H = 380, 262
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/workspace/your_files')
USVG = os.path.expanduser('~/workspace/tools/resvg-0.51.0/usvg')
FONT = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'

# ---- Park-Miller RNG ----
class RNG:
    def __init__(self, seed): self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646
    def range(self, a, b): return a + (b - a) * self()

def mix(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i]-a[i])*t) for i in range(3))

# ---- 構圖參數（格線量測，380x262）----
# 富士山輪廓：峰頂平台 x274-302 y55，左坡至 (62,188)，右坡至右緣 (372,120)
FUJI = [(68,198),(92,174),(148,141),(202,106),(242,76),(266,58),(281,51),(297,53),(315,69),(340,95),(372,122),(372,254),(68,254)]
# 森林丘陵上緣
FOREST_TOP = [(8,226),(66,210),(128,198),(185,206),(242,220),(310,238),(372,247)]
CARTOUCHE = (23, 28, 16, 56)  # x,y,w,h

def path_from(pts, close=False):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return d + (' Z' if close else '')

def smooth(pts):
    """Catmull-Rom -> cubic bezier path d"""
    if len(pts) < 3: return path_from(pts)
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    ext = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(ext)-2):
        p0,p1,p2,p3 = ext[i-1],ext[i],ext[i+1],ext[i+2]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f' C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d

DEFS = '''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#1d3f60"/><stop offset="0.35" stop-color="#3f708c"/>
<stop offset="0.7" stop-color="#7d9a9c"/><stop offset="1" stop-color="#c2c2a8"/></linearGradient>
<linearGradient id="fuji" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#6e5648"/><stop offset="0.3" stop-color="#a96a58"/>
<stop offset="0.65" stop-color="#c47a64"/><stop offset="1" stop-color="#c99a7e"/></linearGradient>
<linearGradient id="forest" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#4d6a72"/><stop offset="1" stop-color="#33505c"/></linearGradient>
<clipPath id="clipFuji"><path d="{fuji_d}"/></clipPath>
<clipPath id="clipForest"><path d="{forest_d}"/></clipPath>
<clipPath id="clipPrint"><rect x="8" y="7" width="364" height="247"/></clipPath>
</defs>'''

def fuji_d(): return smooth(FUJI[:-2]) + f' L372 254 L62 254 Z'
def forest_d():
    return smooth(FOREST_TOP) + ' L372 254 L8 254 Z'

def cloud_streak(rng, x, y, length, thick, color, opacity=1):
    """水平波浪雲帶：上下緣正弦起伏的封閉形"""
    n = max(4, int(length/14)); top, bot = [], []
    ph = rng.range(0, 6.28)
    for i in range(n+1):
        t = i/n; xx = x + length*t
        taper = math.sin(math.pi*min(1, max(0.02, t)))**0.5
        top.append((xx, y - thick*taper*(0.55+0.45*math.sin(ph+t*13))))
        bot.append((xx, y + thick*taper*(0.55+0.45*math.cos(ph+t*11))))
    d = smooth(top) + ' ' + smooth(bot[::-1]).replace('M', 'L', 1) + ' Z'
    return f'<path d="{d}" fill="{color}" opacity="{opacity}"/>'

def snow_streaks(n, rng, width=2.2):
    """峰頂雪紋：沿坡面向下的白色短弧"""
    out = []
    for i in range(n):
        t = i/max(1, n-1)
        x = 264 + t*48 + rng.range(-3, 3); y = 52 + abs(t-0.45)*20
        ln = rng.range(9, 34) * (1.25-abs(t-0.45))
        dx = (x-288)*0.10
        pts = [(x, y), (x+dx*0.4+rng.range(-1.5,1.5), y+ln*0.55), (x+dx, y+ln)]
        out.append(f'<path d="{smooth(pts)}" fill="none" stroke="#f3ead8" stroke-width="{width*rng.range(0.6,1.3):.1f}" stroke-linecap="round"/>')
    return ''.join(out)

def cartouche_base():
    x, y, w, h = CARTOUCHE
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#efe3c8" stroke="#2c3e50" stroke-width="0.8"/>'
            f'<rect x="{x+1.6}" y="{y+1.6}" width="{w-3.2}" height="{h-3.2}" fill="none" stroke="#2c3e50" stroke-width="0.4"/>')

def title_blocks():
    """一檔：題字只標欄位——兩欄深色小塊示意字位，不轉字形"""
    x, y, w, h = CARTOUCHE; out = [cartouche_base()]
    for i in range(6):  # 右欄 冨嶽三十六景
        out.append(f'<rect x="{x+9}" y="{y+4+i*6.4:.1f}" width="4.6" height="4.6" fill="#2c3e50"/>')
    for i in range(4):  # 左欄下段 凱風快晴
        out.append(f'<rect x="{x+2.4}" y="{y+30+i*6.4:.1f}" width="4.6" height="4.6" fill="#2c3e50"/>')
    # 落款簡化筆畫
    out.append('<path d="M47 62 q3 6 -1 12 q4 4 1 10 q3 8 -2 14" fill="none" stroke="#22364a" stroke-width="1.6" stroke-linecap="round"/>')
    return ''.join(out)

_text_paths = None
def title_text_paths():
    """二檔起：內容已知，字型轉 path。只轉文字段再併回（附錄建議）。"""
    global _text_paths
    if _text_paths is not None: return _text_paths
    x, y, w, h = CARTOUCHE
    texts = []
    for i, ch in enumerate('冨嶽三十六景'):
        texts.append(f'<text x="{x+11.4}" y="{y+9.5+i*6.4:.1f}" font-family="Noto Serif CJK JP" font-size="6.2" fill="#22364a" text-anchor="middle">{ch}</text>')
    for i, ch in enumerate('凱風快晴'):
        texts.append(f'<text x="{x+4.7}" y="{y+35.5+i*6.4:.1f}" font-family="Noto Serif CJK JP" font-size="6.2" fill="#22364a" text-anchor="middle">{ch}</text>')
    src = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">' + ''.join(texts) + '</svg>'
    sp = os.path.join(HERE, 'src-text.svg'); op = os.path.join(HERE, 'src-text-out.svg')
    open(sp, 'w').write(src)
    subprocess.run([USVG, '--use-font-file', FONT, '--skip-system-fonts', sp, op], check=True)
    converted = open(op).read()
    inner = re.search(r'<svg[^>]*>(.*)</svg>', converted, re.S).group(1)
    # 落款內容為草書，依 6.2 視覺描形
    sig = ('<path d="M47 58 q4 3 1 8 q-3 4 1 7 q4 2 2 8 q-2 5 2 8 q3 6 -1 12" fill="none" stroke="#22364a" stroke-width="1.25" stroke-linecap="round"/>'
           '<path d="M44 66 q6 -2 7 3 M45 84 q5 1 6 5" fill="none" stroke="#22364a" stroke-width="1.3" stroke-linecap="round"/>')
    _text_paths = cartouche_base() + inner + sig
    return _text_paths

def base_layers(cloud_n, rng):
    out = ['<rect width="380" height="262" fill="#e8e0cc"/>',
           '<g clip-path="url(#clipPrint)">',
           '<rect x="8" y="7" width="364" height="247" fill="url(#sky)"/>']
    # 雲帶：由上而下數列，避開富士山體（x 上限隨 y 內縮）
    rows = [(42, 60, 310), (53, 40, 285), (64, 95, 260), (75, 25, 240), (86, 55, 220),
            (97, 15, 205), (108, 45, 190), (119, 12, 175), (130, 35, 160), (141, 10, 145),
            (152, 28, 132), (163, 10, 118), (174, 22, 105), (185, 12, 92)]
    for (yy, x0, x1) in rows:
        x = x0
        while x < x1:
            ln = rng.range(42, 96)
            if cloud_n == 'few' and rng() < 0.45:
                x += ln + rng.range(14, 30); continue
            out.append(cloud_streak(rng, x, yy+rng.range(-2.5, 2.5), min(ln, x1-x+20),
                                    rng.range(1.5, 2.5), '#f0dcba', 0.95))
            x += ln + rng.range(6, 16)
    # 右側雲帶（峰右）
    for (yy, x0) in [(62, 318), (78, 326), (94, 334), (110, 344)]:
        out.append(cloud_streak(rng, x0, yy, rng.range(30, 48), 2.6, '#f0dcba', 0.95))
    out.append(f'<path d="{fuji_d()}" fill="url(#fuji)"/>')
    return out

def forest_shape():
    return f'<path d="{forest_d()}" fill="url(#forest)"/>'

def svg_doc(body):
    defs = DEFS.format(fuji_d=fuji_d(), forest_d=forest_d())
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{defs}{body}</g></svg>'

# ---------- 一檔 ----------
def tier1():
    rng = RNG(20261219)
    out = base_layers('few', rng)
    out.append(snow_streaks(7, rng, 2.6))
    out.append(forest_shape())
    out.append(title_blocks())
    return svg_doc(''.join(out))

# ---------- 二檔 ----------
def tier2():
    rng = RNG(20261220)
    out = base_layers('many', rng)
    # 山體明暗：左坡受光面、右坡暗面半透明層
    out.append(f'<g clip-path="url(#clipFuji)"><path d="M258 68 L288 55 L300 254 L120 254 Z" fill="#e8a583" opacity="0.16"/>'
               f'<path d="M302 55 L372 120 L372 254 L318 254 Z" fill="#7a4a3c" opacity="0.13"/></g>')
    out.append(snow_streaks(18, rng, 1.45))
    out.append(forest_shape())
    # 森林質感：短直筆簇
    strokes = []
    for _ in range(150):
        x = rng.range(10, 300); top = 214 - 22*math.exp(-((x-115)/90)**2) + (x-115)*0.06
        y = rng.range(top+2, 252)
        if y < top: continue
        strokes.append(f'M{x:.0f} {y:.0f} l{rng.range(-1,1):.1f} {-rng.range(2.5,4.5):.1f}')
    out.append(f'<g clip-path="url(#clipForest)"><path d="{" ".join(strokes)}" stroke="#223f4a" stroke-width="1.1" stroke-linecap="round" fill="none"/></g>')
    # 山坡散樹點
    dots = []
    for _ in range(60):
        x = rng.range(70, 210); y = 196 - (x-70)*0.12 + rng.range(-6, 14)
        dots.append(f'M{x:.0f} {y:.0f} l0.6 -2.6')
    out.append(f'<path d="{" ".join(dots)}" stroke="#3d5a60" stroke-width="1.1" stroke-linecap="round" fill="none"/>')
    out.append(title_text_paths())
    return svg_doc(''.join(out))

# ---------- 三檔 ----------
def strokes_group(items):
    """items: (d, color, width) 同色同寬合併子路徑"""
    from collections import defaultdict
    groups = defaultdict(list)
    for d, c, w in items: groups[(c, w)].append(d)
    return ''.join(f'<path d="{" ".join(ds)}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
                   for (c, w), ds in groups.items())

def tier3():
    rng = RNG(20261221)
    out = ['<rect width="380" height="262" fill="#e8e0cc"/>', '<g clip-path="url(#clipPrint)">',
           '<rect x="8" y="7" width="364" height="247" fill="url(#sky)"/>']
    # 天空：水平波浪帶狀場筆觸（富士山之後覆蓋山體範圍）
    sky = []
    for _ in range(1500):
        x = rng.range(8, 366); y = rng.range(8, 205)
        t = y/254
        base = mix('#1d3f60', '#c2c2a8', min(1, t*1.15))
        c = mix(base, '#ffffff' if rng() < 0.5 else '#10283e', rng.range(0.02, 0.09))
        ln = rng.range(7, 15); dy = math.sin(x/46 + y/22) * 1.6
        sky.append((f'M{x:.0f} {y:.0f} l{ln:.0f} {dy:.1f}', c, 1.7))
    out.append(strokes_group(sky))
    # 雲帶筆觸：奶油色水平短劃，成列
    clouds = []
    rows = [(42, 60, 310), (53, 40, 285), (64, 95, 260), (75, 25, 240), (86, 55, 220),
            (97, 15, 205), (108, 45, 190), (119, 12, 175), (130, 35, 160), (141, 10, 145),
            (152, 28, 132), (163, 10, 118), (174, 22, 105), (185, 12, 92),
            (62, 318, 368), (78, 326, 368), (94, 334, 368)]
    for (yy, x0, x1) in rows:
        for _ in range(62):
            x = rng.range(x0, x1); y = yy + rng.range(-3.4, 3.4)
            c = mix('#f0dcba', '#cbb489', rng.range(0, 0.5))
            clouds.append((f'M{x:.0f} {y:.0f} l{rng.range(6,13):.0f} {rng.range(-0.8,0.8):.1f}', c, 2.0))
    out.append(strokes_group(clouds))
    # 富士山底形 + 沿坡筆觸
    out.append(f'<path d="{fuji_d()}" fill="url(#fuji)"/>')
    fuji = []
    for _ in range(2100):
        # 在山體包圍盒取點，clip 裁切
        x = rng.range(62, 372); y = rng.range(55, 254)
        t = (y-55)/199
        base = mix('#6e5648', '#c99a7e', min(1, t*1.25))
        warm = '#e8a583' if x < 288 else '#7a4a3c'
        c = mix(base, warm, rng.range(0.05, 0.3))
        # 方向：沿坡面等高線近水平，近峰陡
        ang = math.atan2(0.32 if x < 288 else -0.32, 1) * max(0, 1-t*1.6)
        ln = rng.range(6, 12)
        fuji.append((f'M{x:.0f} {y:.0f} l{ln*math.cos(ang):.1f} {ln*math.sin(ang):.1f}', c, 1.8))
    out.append(f'<g clip-path="url(#clipFuji)">{strokes_group(fuji)}</g>')
    # 森林底形 + 直立短筆
    out.append(forest_shape())
    forest = []
    for _ in range(1300):
        x = rng.range(8, 372); y = rng.range(188, 254)
        c = mix('#4d6a72', '#1f3844', rng.range(0, 0.8))
        forest.append((f'M{x:.0f} {y:.0f} l{rng.range(-0.8,0.8):.1f} {-rng.range(2.5,4.5):.1f}', c, 1.2))
    out.append(f'<g clip-path="url(#clipForest)">{strokes_group(forest)}</g>')
    # 固定形狀壓筆觸上：雪紋、題字（沿用二檔文字形狀）
    out.append(snow_streaks(18, rng, 1.45))
    out.append(title_text_paths())
    return svg_doc(''.join(out))

def count_subpaths(svg):
    return sum(d.count('M') + d.count('m') for d in re.findall(r'\bd="([^"]*)"', svg))

if __name__ == '__main__':
    for n, fn in [(1, tier1), (2, tier2), (3, tier3)]:
        svg = fn()
        p = os.path.join(OUT, f'red-fuji-tier{n}.svg')
        open(p, 'w').write(svg)
        print(f'tier{n}: subpaths={count_subpaths(svg)} bytes={len(svg)}')
