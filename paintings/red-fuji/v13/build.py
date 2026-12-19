#!/usr/bin/env python3
"""凱風快晴（赤富士）三檔產生器，依指引 v13。特徵表見 features.md。

查表技法落實：
- 雲帶、前景樹林 = 圖案填充（5.4）：雲單位為上下緣 scallop 的小雲條成列鋪排，
  樹單位為小三角樹冠鋪滿森林丘並爬上山腳，密度/色深向右遞減入霧。
- 平塗色面＋筆觸粒度不可見 = 低對比平塗場（三檔）：明度差 ±3% 內、opacity 0.3、
  方向順色面（天空/雲水平、山體近水平離峰軸微外傾）。
- bokashi 漸層色面：天空、山體、森林丘 userSpace 漸層；山腳霧帶＋底部青綠帶。
- 邊緣銳利 = clip 到形狀；雪紋為深色峰面上的鋸齒雪溝條紋（無白色雪帽）。
- 文字分級：一檔欄位色塊；二檔題字字型轉 path（6.1）、落款視覺描形（6.2）；
  三檔沿用二檔文字形狀當固定形狀。
- 固定種子 Park-Miller，同輸入逐字同輸出。
"""
import math, os, re, subprocess, tempfile
from collections import defaultdict

W, H = 380, 262
HERE = os.path.dirname(os.path.abspath(__file__))
USVG = os.path.expanduser('~/workspace/tools/resvg-0.51.0/usvg')
FONT = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'

# ---------------- RNG / color ----------------
class RNG:
    def __init__(self, seed): self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646
    def range(self, a, b): return a + (b - a) * self()
    def pick(self, seq): return seq[min(len(seq) - 1, int(self() * len(seq)))]

def rgb(c): return [int(c[i:i+2], 16) for i in (1, 3, 5)]
def hexc(v): return '#%02x%02x%02x' % tuple(max(0, min(255, round(x))) for x in v)
def mix(c1, c2, t):
    a, b = rgb(c1), rgb(c2)
    return hexc([a[i] + (b[i] - a[i]) * t for i in range(3)])
def shade(c, f): return hexc([x * f for x in rgb(c)])
def grad_at(stops, t):
    if t <= stops[0][0]: return stops[0][1]
    for (o1, c1), (o2, c2) in zip(stops, stops[1:]):
        if t <= o2: return mix(c1, c2, (t - o1) / max(1e-9, o2 - o1))
    return stops[-1][1]

# ---------------- 構圖參數（原圖量測，380x262） ----------------
PRINT = (10, 8, 360, 246)
CARTOUCHE = (23, 26, 14, 59)
# 富士山輪廓：左坡凹曲線、平坦稜線 (280,47)-(303,47)、右坡 (370,118) 出緣
FUJI_PTS = [(82,206),(96,198),(118,184),(140,171),(166,153),(192,133),(218,111),
            (242,87),(263,64),(276,50),(285,44),(296,44),(303,48),
            (315,67),(336,89),(357,108),(370,117)]
FOREST_TOP = [(10,222),(45,216),(76,208),(103,197),(126,189),(152,194),
              (188,205),(228,218),(272,231),(322,242),(370,248)]

SKY_STOPS  = [(0,'#1a4066'),(0.13,'#2a5f83'),(0.30,'#38748f'),(0.52,'#6d9a9c'),
              (0.74,'#adbba6'),(1,'#c9c8ab')]
FUJI_STOPS = [(0,'#33251f'),(0.14,'#5a3830'),(0.30,'#96544a'),(0.50,'#b96a58'),
              (0.75,'#c27a64'),(1,'#cda07e')]
CLOUD_C, SNOW_C = '#eee0c2', '#f2e7d0'

def interp(pts, x):
    if x <= pts[0][0]: return pts[0][1]
    for (x1,y1),(x2,y2) in zip(pts, pts[1:]):
        if x <= x2: return y1 + (y2-y1) * (x-x1) / max(1e-9, x2-x1)
    return pts[-1][1]

def left_slope_x(y):
    return interp([(44,290),(64,263),(87,242),(111,218),(133,192),
                   (153,166),(171,140),(184,118),(192,104)], y)
def right_slope_x(y):
    return interp([(47,303),(68,316),(90,337),(109,358),(118,370)], y)
def forest_top(x): return interp(FOREST_TOP, x)

def poly(pts, close=True):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return d + (' Z' if close else '')

def smooth(pts):
    """Catmull-Rom -> cubic。"""
    if len(pts) < 3: return poly(pts, False)
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    ext = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(ext) - 2):
        p0,p1,p2,p3 = ext[i-1],ext[i],ext[i+1],ext[i+2]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f' C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d

def fuji_d():
    # 左坡平滑、稜線折線（平坦不磨圓）、右坡平滑
    left = smooth(FUJI_PTS[:10])                       # ..(276,50)
    ridge = ' L285 44 L296 44 L303 48'
    right = smooth(FUJI_PTS[12:]).replace('M', 'L', 1) # (315,67)..
    return left + ridge + ' ' + right + ' L370 254 L82 254 Z'

def forest_d(rng, teeth=True):
    """森林丘：上緣樹冠鋸齒，右側漸入霧（靠漸層 alpha）。"""
    pts, x = [], 10.0
    while x < 370:
        pts.append((x, forest_top(x) + rng.range(-0.8, 0.8)))
        step = rng.range(2.4, 4.4)
        if teeth and x + step < 370:
            pts.append((x + step, forest_top(x + step) - rng.range(0.8, 2.6)))
        x += step * (2 if teeth else 1)
    pts.append((370, forest_top(370)))
    return poly(pts, False) + ' L370 254 L10 254 Z'

def stops_svg(stops):
    return ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)

def svg_doc(body, forest_path_d):
    defs = f'''<defs>
<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="8" x2="0" y2="254">{stops_svg(SKY_STOPS)}</linearGradient>
<linearGradient id="fuji" gradientUnits="userSpaceOnUse" x1="0" y1="40" x2="0" y2="254">{stops_svg(FUJI_STOPS)}</linearGradient>
<linearGradient id="forestFade" gradientUnits="userSpaceOnUse" x1="10" y1="0" x2="370" y2="0">
<stop offset="0" stop-color="#2c4d59"/><stop offset="0.34" stop-color="#375c60" stop-opacity="0.92"/>
<stop offset="0.55" stop-color="#4a6f66" stop-opacity="0.38"/>
<stop offset="0.78" stop-color="#74917e" stop-opacity="0.08"/>
<stop offset="1" stop-color="#74917e" stop-opacity="0.03"/></linearGradient>
<linearGradient id="mist" gradientUnits="userSpaceOnUse" x1="0" y1="188" x2="0" y2="254">
<stop offset="0" stop-color="#7a9a8a" stop-opacity="0"/>
<stop offset="0.6" stop-color="#6d9484" stop-opacity="0.30"/>
<stop offset="1" stop-color="#5b8577" stop-opacity="0.58"/></linearGradient>
<clipPath id="clipFuji"><path d="{fuji_d()}"/></clipPath>
<clipPath id="clipForest"><path d="{forest_path_d}"/></clipPath>
<filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="16"/></filter>
<clipPath id="clipPrint"><rect x="{PRINT[0]}" y="{PRINT[1]}" width="{PRINT[2]}" height="{PRINT[3]}"/></clipPath>
</defs>'''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{defs}{body}</g></svg>'

# ---------------- 圖案填充：雲帶單位 ----------------
def cloud_unit(rng, x, cy, length, thick):
    """一個雲單位：上下緣各自 scallop 起伏（小弧連綴）、端部收圓，非透鏡形。"""
    per_t, per_b = rng.range(6.5, 9.5), rng.range(6.5, 9.5)
    ph_t, ph_b = rng.range(0, 6.28), rng.range(0, 6.28)
    amp = rng.range(0.5, 0.9)
    n = max(6, int(length / 2.4))
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        xx = x + length * t
        taper = min(1.0, 0.16 + min(t, 1 - t) * length / 5.0)
        yt = cy - thick * 0.5 * taper - amp * (0.5 + 0.5 * math.sin(ph_t + xx / per_t * 6.28))
        yb = cy + thick * 0.5 * taper + amp * (0.5 + 0.5 * math.sin(ph_b + xx / per_b * 6.28))
        top.append((xx, yt + rng.range(-0.25, 0.25)))
        bot.append((xx, yb + rng.range(-0.25, 0.25)))
    return smooth(top) + ' ' + smooth(bot[::-1]).replace('M', 'L', 1) + ' Z'

def cloud_pattern(rng, sparse=False):
    """成列鋪排雲單位：列距約 5.2，上疏下密，避開山體與題字框，峰右少量短雲。"""
    out = []
    y = 33.0
    while y < 196:
        lower = (y - 33) / 153
        skip = 0.12 if y < 52 else 0.08 if y < 130 else 0.05
        if sparse: skip += 0.22
        x_max = left_slope_x(y) - rng.range(3, 10)
        if y > 186: x_max = min(x_max, 118)   # 左下雲帶延伸至森林上方
        x = 43.0 if y < 92 else rng.range(12, 20)
        while x < x_max - 12:
            r = rng()
            ln = rng.range(15, 30) if r < 0.30 else rng.range(30, 58) if r < 0.78 else rng.range(58, 95)
            ln = min(ln, x_max - x)
            if ln > 12 and rng() > skip:
                thick = min(3.6, rng.range(1.9, 2.6) + lower * rng.range(0.6, 1.5))
                out.append(cloud_unit(rng, x, y + rng.range(-2.1, 2.1), ln, thick))
            x += ln + rng.range(2.0, 11.0) * (1.35 - lower * 0.7)
        if 40 < y < 132 and rng() > (0.45 if sparse else 0.22):   # 峰右短雲
            x0 = right_slope_x(y) + rng.range(4, 13)
            if x0 < 338:
                out.append(cloud_unit(rng, x0, y + rng.range(-1.2, 1.2),
                                      min(rng.range(18, 46), 368 - x0), rng.range(2.2, 3.4)))
        y += rng.range(9.5, 11.5) if sparse else rng.range(4.8, 5.7)
    return out

def clouds_svg(ds):
    return ''.join(f'<path d="{d}" fill="{CLOUD_C}"/>' for d in ds)

# ---------------- 雪溝（深色峰面上的白條紋） ----------------
def snow_streak(rng, x0, y0, length, drift, w0):
    """一條雪溝：上寬下尖、兩緣鋸齒、中心線順坡擺動。"""
    k = max(6, int(length / 5))
    cx, cy, left, right = x0, y0, [], []
    for i in range(k + 1):
        t = i / k
        w = w0 * (1 - t) ** 0.55 + 0.10
        jag = 1.25 if i % 2 == 0 else 0.62
        left.append((cx - w * jag, cy + rng.range(-0.7, 0.7)))
        right.append((cx + w * (1.87 - jag), cy + rng.range(-0.7, 0.7)))
        cx += drift / k + rng.range(-0.4, 0.4)
        cy += length / k
    return f'<path d="{poly(left + right[::-1])}" fill="{SNOW_C}" opacity="0.96"/>'

def snow(rng, detailed):
    out = []
    # 稜線頂緣薄雪斑（貼著平坦稜線，不成帽）
    ridge = poly([(286,45.8),(292,43.8),(298,44.6),(300,46.8),
                   (294,46.2),(288,47.2)])
    out.append(f'<path d="{ridge}" fill="{SNOW_C}" opacity="0.9"/>')
    streaks = [(283,49,33,-16,1.35),(291,47,26,-7,1.15),(296,47,37,0,1.5),
               (301,48,47,6,1.55),(306,51,40,10,1.35),(311,57,53,13,1.45),
               (277,53,26,-19,1.05)]
    if detailed:
        streaks += [(272,59,20,-16,0.85),(318,70,30,12,0.95)]
    if detailed:
        for (px, py, pw, ph) in [(317,92,3.2,9),(325,110,2.6,8),(309,84,2.2,7)]:
            pts = [(px + rng.range(-pw, pw), py + ph * i / 4) for i in range(5)]
            pts += [(px + rng.range(-pw, pw), py + ph * (4 - i) / 4) for i in range(5)]
            out.append(f'<path d="{poly(pts)}" fill="{SNOW_C}" opacity="0.92"/>')
    for (x0, y0, ln, dr, w0) in streaks:
        out.append(snow_streak(rng, x0, y0, ln, dr, w0))
        if detailed and rng() < 0.4:               # 分岔小溝
            out.append(snow_streak(rng, x0 + dr * 0.5, y0 + ln * 0.5,
                                   ln * rng.range(0.3, 0.5), dr * 0.5 + rng.range(-8, 8), w0 * 0.45))
    return out

# ---------------- 圖案填充：前景樹林單位 ----------------
def tree_pattern(rng, n):
    """樹單位（小三角樹冠）鋪排：森林丘內密度高、向右遞減入霧，
    並爬上山腳坡面（x 95–200、丘頂上方一帶）。顏色依位置由深青漸淡。"""
    groups = defaultdict(list)
    placed, tries = 0, 0
    while placed < n and tries < n * 8:
        tries += 1
        if rng() < 0.16:                            # 山腳坡面散樹
            x = rng.range(90, 265)
            band = 16 * math.exp(-((x - 168) / 72) ** 2)
            y = forest_top(x) - rng.range(0, band + 2)
            if y < 158: continue
        else:
            x = rng.range(11, 367)
            top = forest_top(x)
            y = rng.range(top - 1.5, 253)
            # 向右遞減：越右、越靠近丘頂越稀
            fade = math.exp(-max(0.0, x - 145) / 98)
            near_top = 1 - max(0.0, 1 - (y - top) / 26) * max(0.0, (x - 130)) / 240
            if rng() > fade * near_top + 0.04: continue
        t = max(0.0, min(1.0, (x - 20) / 320))
        base = mix('#213f4c', '#557a6e', round(t * 10) / 10)
        c = shade(base, rng.pick([0.94, 1.0, 1.06]))
        s = rng.range(0.42, 0.85)
        groups[c].append(f'M{x:.1f} {y:.1f} l{1.55*s:.1f} {3.3*s:.1f} l{-3.1*s:.1f} 0 Z')
        placed += 1
    return ''.join(f'<path d="{" ".join(ds)}" fill="{c}" opacity="0.92"/>'
                   for c, ds in groups.items())

# ---------------- 文字（分級） ----------------
def cartouche_base():
    x, y, w, h = CARTOUCHE
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#efe3c8" stroke="#2c3e50" stroke-width="0.8"/>'
            f'<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="{h-3}" fill="none" stroke="#2c3e50" stroke-width="0.4"/>')

def signature():
    """落款草書：內容依 6.2 視覺描形，兩行細筆近似。"""
    return ('<path d="M47 50 q3 2 0 5 q-2.5 2.5 0.5 5 q2.5 2 0 5 q-2 3 1 5.5 q2.5 2.5 0 6 q-2 3 1 6 q2 3 -0.5 6" '
            'fill="none" stroke="#2a4258" stroke-width="0.8" stroke-linecap="round" opacity="0.62"/>'
            '<path d="M44.5 56 q3.5 -1.5 4.5 1.5 M44.5 69 q3.5 0 4.5 3 M45 82 q3 0 4 3 M45.5 93 q3 1 3.5 4" '
            'fill="none" stroke="#2a4258" stroke-width="0.8" stroke-linecap="round" opacity="0.62"/>'
            '<path d="M51.5 52 q2 3 -0.5 6 q-2 3 0.5 6 q2 3 -0.5 6.5" '
            'fill="none" stroke="#2a4258" stroke-width="0.8" stroke-linecap="round" opacity="0.7"/>')

def seals():
    """淡色圓印：題字框左下與左下角（6.2 描形）。"""
    return ('<circle cx="17" cy="92" r="3.4" fill="none" stroke="#8a7a5c" stroke-width="0.7" opacity="0.55"/>'
            '<circle cx="20" cy="209" r="4.2" fill="none" stroke="#8a7a5c" stroke-width="0.7" opacity="0.45"/>')

def title_blocks():
    """一檔：題字只標欄位色塊，不轉字形。"""
    x, y, w, h = CARTOUCHE
    out = [cartouche_base()]
    for i in range(6):
        out.append(f'<rect x="{x+8.4}" y="{y+4+i*6.6:.1f}" width="3.6" height="3.6" fill="#46586a"/>')
    for i in range(4):
        out.append(f'<rect x="{x+2.0}" y="{y+31+i*6.6:.1f}" width="3.6" height="3.6" fill="#46586a"/>')
    out.append(signature())
    return ''.join(out)

_text_paths = None
def title_text_paths():
    """二檔起：內容已知，字型轉 path。來源明寫 font-family，只轉文字段再併回。"""
    global _text_paths
    if _text_paths is not None:
        return _text_paths
    x, y, w, h = CARTOUCHE
    texts = []
    for i, ch in enumerate('冨嶽三十六景'):
        texts.append(f'<text x="{x+10.6}" y="{y+9.4+i*6.6:.1f}" font-family="Noto Serif CJK JP" '
                     f'font-size="6.0" fill="#22364a" text-anchor="middle">{ch}</text>')
    for i, ch in enumerate('凱風快晴'):
        texts.append(f'<text x="{x+4.1}" y="{y+36.4+i*6.6:.1f}" font-family="Noto Serif CJK JP" '
                     f'font-size="6.0" fill="#22364a" text-anchor="middle">{ch}</text>')
    src = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">' + ''.join(texts) + '</svg>'
    with tempfile.TemporaryDirectory() as td:
        sp, op = os.path.join(td, 'src-text.svg'), os.path.join(td, 'out.svg')
        open(sp, 'w').write(src)
        subprocess.run([USVG, '--use-font-file', FONT, '--skip-system-fonts', sp, op], check=True)
        converted = open(op).read()
    inner = re.search(r'<svg[^>]*>(.*)</svg>', converted, re.S).group(1)
    _text_paths = cartouche_base() + inner + signature()
    return _text_paths

# ---------------- 共用圖層 ----------------
def base_open():
    return ['<rect width="380" height="262" fill="#e8e0cc"/>',
            '<g clip-path="url(#clipPrint)">',
            f'<rect x="{PRINT[0]}" y="{PRINT[1]}" width="{PRINT[2]}" height="{PRINT[3]}" fill="url(#sky)"/>']

def fuji_shape():
    return f'<path d="{fuji_d()}" fill="url(#fuji)"/>'

def fuji_bokashi():
    return ('<g clip-path="url(#clipFuji)">'
            '<ellipse cx="215" cy="150" rx="105" ry="78" fill="#eda987" opacity="0.13" '
            'filter="url(#soft)"/>'
            '<ellipse cx="335" cy="150" rx="70" ry="95" fill="#5d342c" opacity="0.13" '
            'filter="url(#soft)"/></g>')

def mist_band():
    return f'<rect x="{PRINT[0]}" y="188" width="{PRINT[2]}" height="66" fill="url(#mist)"/>'

# ---------------- 一檔 ----------------
def tier1():
    rng = RNG(20261225)
    fd = forest_d(rng, teeth=False)
    out = base_open()
    out.append(clouds_svg(cloud_pattern(rng, sparse=True)))
    out.append(fuji_shape())
    out += snow(rng, detailed=False)
    out.append(mist_band())
    out.append(f'<path d="{fd}" fill="url(#forestFade)"/>')
    out.append(title_blocks())
    return svg_doc(''.join(out), fd)

# ---------------- 二檔 ----------------
def tier2():
    rng = RNG(20261226)
    fd = forest_d(rng)
    out = base_open()
    out.append(clouds_svg(cloud_pattern(rng)))
    out.append(fuji_shape())
    out.append(fuji_bokashi())
    out += snow(rng, detailed=True)
    out.append(mist_band())
    out.append(f'<path d="{fd}" fill="url(#forestFade)"/>')
    out.append(tree_pattern(rng, 400))
    out.append(seals())
    out.append(title_text_paths())
    return svg_doc(''.join(out), fd)

# ---------------- 三檔：圖案填充密排＋低對比平塗場 ----------------
def flat_field(items, width=1.7):
    """items: (d, color) 同色合併，opacity 0.3（低對比平塗場）。"""
    groups = defaultdict(list)
    for d, c in items:
        groups[c].append(d)
    return ''.join(f'<path d="{" ".join(ds)}" stroke="{c}" stroke-width="{width}" '
                   f'stroke-linecap="round" fill="none" opacity="0.35"/>'
                   for c, ds in groups.items())

def tier3():
    rng = RNG(20261227)
    fd = forest_d(rng)
    out = base_open()

    # 天空平塗場：水平微波，色=該 y 底色 ±2.5%
    sky = []
    for _ in range(1050):
        x, y = rng.range(11, 362), rng.range(9, 248)
        c = shade(grad_at(SKY_STOPS, (y - 8) / 246), rng.range(0.975, 1.025))
        sky.append((f'M{x:.0f} {y:.0f} l{rng.range(8, 15):.0f} {math.sin(x/52 + y/26) * 1.0:.1f}', c))
    out.append(flat_field(sky))

    # 雲帶圖案填充（同二檔單位與鋪排）＋雲內平塗場（clip 在雲形內）
    cloud_ds = cloud_pattern(rng)
    out.append(clouds_svg(cloud_ds))
    cloud_strokes = []
    for _ in range(520):
        y = rng.range(36, 184)
        x_max = left_slope_x(y) - 4
        x = rng.range(14, max(20, x_max))
        c = shade(CLOUD_C, rng.range(0.97, 1.02))
        cloud_strokes.append((f'M{x:.0f} {y:.0f} l{rng.range(6, 11):.0f} {rng.range(-0.5, 0.5):.1f}', c))
    clip = ''.join(f'<path d="{d}"/>' for d in cloud_ds)
    out.append(f'<clipPath id="clipClouds">{clip}</clipPath>'
               f'<g clip-path="url(#clipClouds)">{flat_field(cloud_strokes, 1.5)}</g>')

    # 山體底形＋平塗場：近水平、離峰軸微外傾，色=該 y 底色 ±2.5%，clip 山體
    out.append(fuji_shape())
    out.append(fuji_bokashi())
    fuji = []
    for _ in range(1450):
        x, y = rng.range(98, 368), rng.range(44, 252)
        c = shade(grad_at(FUJI_STOPS, (y - 40) / 214), rng.range(0.975, 1.025))
        ang = 0.15 * math.tanh((x - 291) / 55) * max(0.0, 1 - (y - 44) / 150)
        ln = rng.range(7, 13)
        fuji.append((f'M{x:.0f} {y:.0f} l{ln * math.cos(ang):.1f} {ln * math.sin(ang):.1f}', c))
    out.append(f'<g clip-path="url(#clipFuji)">{flat_field(fuji)}</g>')

    # 固定形狀壓在平塗場上：雪溝、森林丘、霧帶、樹林圖案填充、題字
    out += snow(rng, detailed=True)
    out.append(mist_band())
    out.append(f'<path d="{fd}" fill="url(#forestFade)"/>')
    out.append(tree_pattern(rng, 3900))
    out.append(seals())
    out.append(title_text_paths())
    return svg_doc(''.join(out), fd)

def count_subpaths(svg):
    return sum(d.count('M') + d.count('m') for d in re.findall(r'\bd="([^"]*)"', svg))

if __name__ == '__main__':
    for n, fn in [(1, tier1), (2, tier2), (3, tier3)]:
        svg = fn()
        p = os.path.join(HERE, f'tier{n}.svg')
        open(p, 'w').write(svg)
        assert '<text' not in svg and '<script' not in svg
        print(f'tier{n}: subpaths={count_subpaths(svg)} bytes={len(svg)} -> {p}')
