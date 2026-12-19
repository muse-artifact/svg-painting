#!/usr/bin/env python3
"""凱風快晴（赤富士）三檔產生器，依指引 v12。

v12 重點：
- 三檔色面用「低對比平塗場」：筆觸色與底色明度差 ±3% 內、opacity 約 0.35、
  方向順色面（天空/雲帶水平、山體順坡面等高走向、森林順樹木直立方向）。
- 文字分級：一檔欄位色塊；二檔字型轉 path（明寫 font-family，只轉文字段再併回）；
  三檔沿用二檔文字形狀當固定形狀。
- 固定種子 Park-Miller，同輸入逐字同輸出。

本版形狀修正（對照原畫）：
- 峰頂改平坦稜線（火口緣近水平、小起伏），不用平滑曲線把峰頂磨圓。
- 雪紋改鋸齒狀雪溝：雪帽下緣成齒、雪溝兩緣交替鋸齒並分岔，不再是平滑冰柱。
- 雲帶多樣化：上下緣獨立起伏、厚度峰偏一側、長短與端形（鈍/尖/缺口）混排，
  不再是左右對稱的透鏡形。
- 森林丘輪廓加不規則：上緣鋸齒樹冠、右側漸淡入霧、坡面散樹密度遞減。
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
def shade(c, f):
    """明度乘數 f（低對比平塗場用 0.97–1.03，即明度差 ±3% 內）。"""
    return hexc([x * f for x in rgb(c)])
def grad_at(stops, t):
    """stops: [(offset, color), ...]，回傳 t 處內插色（供平塗場取底色）。"""
    if t <= stops[0][0]: return stops[0][1]
    for (o1, c1), (o2, c2) in zip(stops, stops[1:]):
        if t <= o2: return mix(c1, c2, (t - o1) / max(1e-9, o2 - o1))
    return stops[-1][1]

# ---------------- 構圖參數（原畫量測，380x262） ----------------
# 富士山輪廓：左坡凹曲線、峰頂平坦稜線 (276,55)-(306,57)、右坡至右緣 (370,124)
FUJI_PTS = [(58,232),(84,208),(112,184),(142,160),(170,136),(198,113),(224,92),
            (248,73),(264,61),(276,55),(288,52.5),(299,53),(306,57),(313,66),
            (326,82),(342,100),(358,114),(370,124)]
# 森林丘上緣基準線（左高右低、右側散入霧）
FOREST_TOP = [(10,226),(50,216),(90,202),(125,190),(160,197),(205,211),
              (255,228),(310,242),(370,250)]
CARTOUCHE = (22, 26, 15, 59)          # 題字框 x,y,w,h
PRINT = (10, 8, 360, 246)             # 版面範圍

SKY_STOPS  = [(0,'#173756'),(0.32,'#33617f'),(0.62,'#5d8a93'),(0.85,'#9db0a0'),(1,'#c9c8ab')]
FUJI_STOPS = [(0,'#40302c'),(0.16,'#6e463e'),(0.38,'#a55f4f'),(0.72,'#b96f5c'),(1,'#c08268')]
CLOUD_C, SNOW_C = '#ecdcbc', '#f3ead6'

def interp(pts, x):
    if x <= pts[0][0]: return pts[0][1]
    for (x1,y1),(x2,y2) in zip(pts, pts[1:]):
        if x <= x2: return y1 + (y2-y1) * (x-x1) / max(1e-9, x2-x1)
    return pts[-1][1]

def left_slope_x(y):   # 左坡 x(y)，供雲帶避開山體
    return interp([(52,282),(61,264),(73,248),(92,224),(113,198),(136,170),
                   (160,142),(184,112),(208,84),(232,58)], y)
def right_slope_x(y):
    return interp([(53,302),(66,313),(82,326),(100,342),(114,358),(124,370)], y)

def poly(pts, close=True):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return d + (' Z' if close else '')

def smooth(pts):
    """Catmull-Rom -> cubic（只用於雲緣等需要平滑處，不用於峰頂）。"""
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
    return poly(FUJI_PTS, False) + ' L370 254 L58 254 Z'

def forest_d(rng):
    """森林丘：上緣鋸齒樹冠（逐點尖峰+隨機），不再是平滑圓丘。"""
    pts, x = [], 10.0
    while x < 370:
        base = interp(FOREST_TOP, x)
        pts.append((x, base + rng.range(-1.2, 1.2)))
        x += rng.range(2.2, 4.2)
        if x < 370:  # 樹冠尖峰
            pts.append((x, interp(FOREST_TOP, x) - rng.range(1.2, 3.4)))
            x += rng.range(2.2, 4.2)
    pts.append((370, interp(FOREST_TOP, 370)))
    return poly(pts, False) + ' L370 254 L10 254 Z'

DEFS = '''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{sky_stops}</linearGradient>
<linearGradient id="fuji" x1="0" y1="0" x2="0" y2="1">{fuji_stops}</linearGradient>
<linearGradient id="forestFade" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#2f4e5a"/><stop offset="0.42" stop-color="#3a5c64"/>
<stop offset="0.68" stop-color="#4a6d66" stop-opacity="0.45"/>
<stop offset="1" stop-color="#74917e" stop-opacity="0.12"/></linearGradient>
<clipPath id="clipFuji"><path d="{fuji_d}"/></clipPath>
<clipPath id="clipForest"><path d="{forest_d}"/></clipPath>
<clipPath id="clipPrint"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>
</defs>'''

def stops_svg(stops):
    return ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)

def svg_doc(body, forest_path_d):
    defs = DEFS.format(sky_stops=stops_svg(SKY_STOPS), fuji_stops=stops_svg(FUJI_STOPS),
                       fuji_d=fuji_d(), forest_d=forest_path_d,
                       px=PRINT[0], py=PRINT[1], pw=PRINT[2], ph=PRINT[3])
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{defs}{body}</g></svg>'

# ---------------- 雲帶（多樣化，非透鏡） ----------------
def cloud_shape(rng, x, cy, length, thick):
    """一朵雲帶：上下緣獨立起伏、厚度峰偏側、端形隨機（鈍/尖）、偶有缺口。"""
    n = max(6, int(length / 9))
    skew = rng.range(0.55, 1.6)                    # 厚度峰偏左/偏右
    blunt_l, blunt_r = rng.range(0.05, 0.5), rng.range(0.05, 0.5)
    bumps_t = [(rng.range(0.1, 0.9), rng.range(0.2, 0.7)) for _ in range(rng.pick([2,3,3,4]))]
    bumps_b = [(rng.range(0.1, 0.9), rng.range(0.2, 0.7)) for _ in range(rng.pick([2,3,3,4]))]
    notch = rng.range(0.25, 0.75) if rng() < 0.3 else -1
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        prof = math.sin(math.pi * (t ** skew)) ** 0.65
        prof = max(prof, blunt_l if t == 0 else blunt_r if t == 1 else 0)
        bt = 0.62 + sum(a * math.exp(-((t-c)/0.16)**2) for c, a in bumps_t)
        bb = 0.62 + sum(a * math.exp(-((t-c)/0.16)**2) for c, a in bumps_b)
        dip = 0.45 if abs(t - notch) < 0.06 else 1.0
        xx = x + length * t
        top.append((xx, cy - thick * prof * bt * dip + rng.range(-0.5, 0.5)))
        bot.append((xx, cy + thick * prof * bb + rng.range(-0.5, 0.5)))
    return smooth(top) + ' ' + smooth(bot[::-1]).replace('M', 'L', 1) + ' Z'

def clouds(rng, density):
    """成列雲帶：上疏下密、左側為主、峰右少量短雲。density 0..1 控制一/二檔。"""
    out, y = [], 40.0
    while y < 192:
        lower = (y - 40) / 152                     # 越下越密越厚
        x_max = left_slope_x(y) - rng.range(2, 14) if y > 56 else rng.range(300, 345)
        x = rng.range(12, 30)
        while x < x_max - 14:
            r = rng()
            ln = rng.range(16, 38) if r < 0.22 else rng.range(42, 92) if r < 0.72 else rng.range(95, 165)
            ln = min(ln, x_max - x)
            if ln > 13 and rng() < density + lower * 0.35:
                thick = rng.range(1.7, 2.7) + lower * rng.range(0.8, 2.2)
                out.append(cloud_shape(rng, x, y + rng.range(-2, 2), ln, thick))
            x += ln + rng.range(3, 22) * (1.25 - lower * 0.85)
        # 峰右短雲
        if 44 < y < 122 and rng() < 0.75:
            x0 = right_slope_x(y) + rng.range(5, 16)
            if x0 < 340:
                out.append(cloud_shape(rng, x0, y + rng.range(-2, 2),
                                       min(rng.range(22, 52), 368 - x0), rng.range(1.8, 3.0)))
        y += rng.range(8.5, 11.5) - lower * 2.2
    return out

# ---------------- 雪紋（鋸齒雪溝） ----------------
def snow_gully(rng, x0, y0, length, drift, w0):
    """一條雪溝：中心線左右擺動、兩緣交替鋸齒、寬度向下收尖。"""
    k = max(6, int(length / 6))
    cx, cy, left, right = x0, y0, [], []
    for i in range(k + 1):
        t = i / k
        w = w0 * (1 - t) ** 1.15 + 0.22
        tooth_l = 1.3 if i % 2 == 0 else 0.5       # 鋸齒：交替外張/內收
        tooth_r = 0.5 if i % 2 == 0 else 1.3
        left.append((cx - w * tooth_l, cy + rng.range(-0.8, 0.8)))
        right.append((cx + w * tooth_r, cy + rng.range(-0.8, 0.8)))
        cx += drift / k + rng.range(-0.45, 0.45)
        cy += length / k
    return f'<path d="{poly(left + right[::-1])}" fill="{SNOW_C}"/>'

def snow(rng, detailed):
    out = []
    # 雪帽：沿平坦稜線，下緣成齒（齒長不一）
    cap_top = [(268,64),(276,55),(288,52.5),(299,53),(306,57),(313,66),(318,73)]
    cap_bot, x = [], 316.0
    while x > 270:
        cap_bot.append((x, interp([(270,66),(282,58),(294,57),(306,60),(316,71)], x)
                        + rng.range(1.0, 3.6)))    # 齒尖向下
        x -= rng.range(3.5, 6.5)
        if x > 270:
            cap_bot.append((x, interp([(270,66),(282,58),(294,57),(306,60),(316,71)], x)
                            + rng.range(0, 2)))    # 齒根
            x -= rng.range(3.5, 6.5)
    out.append(f'<path d="{poly(cap_top + cap_bot)}" fill="{SNOW_C}"/>')
    # 主要雪溝（位置/長度對照原畫：右側最長、左側斜下）
    gullies = [(279,57,34,-15,1.5),(287,55,44,-5,1.7),(294,55,36,2,1.4),
               (301,56,54,4,1.8),(307,59,40,8,1.5),(313,66,60,10,1.6)]
    if detailed:
        gullies += [(272,63,26,-17,1.2),(319,74,36,9,1.2),(290,56,26,-10,1.0),
                    (304,58,30,12,1.0)]
    for (x0, y0, ln, dr, w0) in gullies:
        out.append(snow_gully(rng, x0, y0, ln, dr, w0))
        if detailed and rng() < 0.35:               # 分岔小溝
            out.append(snow_gully(rng, x0 + dr * 0.45, y0 + ln * 0.45,
                                  ln * rng.range(0.3, 0.5), dr * 0.5 + rng.range(-7, 7), w0 * 0.5))
    return out

# ---------------- 森林散樹 ----------------
def tree_scatter(rng, n):
    """小三角樹冠：沿森林上緣與左坡下段，密度向右/向上遞減。"""
    ds = []
    tries = 0
    while len(ds) < n and tries < n * 6:
        tries += 1
        x = rng.range(12, 302)
        top = interp(FOREST_TOP, x)
        # 樹帶：上緣上下一帶，右側越散
        y = top + rng.range(-13, 10) * (1 - max(0, (x - 140)) / 300)
        if x > 150 and rng() < (x - 150) / 175:    # 向右遞減
            continue
        if y < top - 20 or y > 252:
            continue
        # 不越過山坡左界太多（樹只在坡腳一帶）
        if y < 200 and x > left_slope_x(y) + 46:
            continue
        s = rng.range(0.65, 1.2)
        ds.append(f'M{x:.0f} {y:.0f} l{s:.1f} {2.6*s:.1f} l{-2*s:.1f} 0 Z')
    return (f'<path d="{" ".join(ds)}" fill="#26434e" opacity="0.9"/>') if ds else ''

# ---------------- 文字（分級） ----------------
def cartouche_base():
    x, y, w, h = CARTOUCHE
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#efe3c8" stroke="#2c3e50" stroke-width="0.8"/>'
            f'<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="{h-3}" fill="none" stroke="#2c3e50" stroke-width="0.4"/>')

def signature():
    """落款草書：內容依 6.2 視覺描形，近似筆畫。"""
    return ('<path d="M45 50 q4 2 1 6 q-3 3 1 6 q3 2 1 6 q-2 4 2 6 q3 3 0 7 q-2 4 2 7 q2 4 -1 8" '
            'fill="none" stroke="#22364a" stroke-width="1.15" stroke-linecap="round"/>'
            '<path d="M42 55 q5 -2 6 2 M42 68 q5 0 6 4 M43 82 q4 0 5 4 M44 93 q4 1 4 5" '
            'fill="none" stroke="#22364a" stroke-width="1.15" stroke-linecap="round"/>')

def title_blocks():
    """一檔：題字只標欄位色塊，不轉字形。"""
    x, y, w, h = CARTOUCHE
    out = [cartouche_base()]
    for i in range(6):
        out.append(f'<rect x="{x+8.6}" y="{y+4+i*6.6:.1f}" width="4.4" height="4.4" fill="#2c3e50"/>')
    for i in range(4):
        out.append(f'<rect x="{x+2.2}" y="{y+31+i*6.6:.1f}" width="4.4" height="4.4" fill="#2c3e50"/>')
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
        texts.append(f'<text x="{x+10.9}" y="{y+9.6+i*6.6:.1f}" font-family="Noto Serif CJK JP" '
                     f'font-size="6.2" fill="#22364a" text-anchor="middle">{ch}</text>')
    for i, ch in enumerate('凱風快晴'):
        texts.append(f'<text x="{x+4.4}" y="{y+36.6+i*6.6:.1f}" font-family="Noto Serif CJK JP" '
                     f'font-size="6.2" fill="#22364a" text-anchor="middle">{ch}</text>')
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

def forest_shape(fd):
    return f'<path d="{fd}" fill="url(#forestFade)"/>'

# ---------------- 一檔 ----------------
def tier1():
    rng = RNG(20261222)
    fd = forest_d(rng)
    out = base_open()
    out += [f'<path d="{d}" fill="{CLOUD_C}"/>' for d in clouds(rng, density=0.58)]
    out.append(fuji_shape())
    out += snow(rng, detailed=False)
    out.append(forest_shape(fd))
    out.append(title_blocks())
    return svg_doc(''.join(out), fd)

# ---------------- 二檔 ----------------
def tier2():
    rng = RNG(20261223)
    fd = forest_d(rng)
    out = base_open()
    out += [f'<path d="{d}" fill="{CLOUD_C}"/>' for d in clouds(rng, density=0.95)]
    out.append(fuji_shape())
    # 山體 bokashi 明暗：左坡微亮、右坡微暗、山腳霧帶（半透明色面，裁在山體內）
    out.append('<g clip-path="url(#clipFuji)">'
               '<path d="M250 80 L292 54 L300 254 L110 254 Z" fill="#eda987" opacity="0.14"/>'
               '<path d="M306 57 L370 124 L370 254 L322 254 Z" fill="#6e4238" opacity="0.15"/>'
               '<ellipse cx="250" cy="248" rx="190" ry="26" fill="#a8b39a" opacity="0.35"/></g>')
    out += snow(rng, detailed=True)
    out.append(forest_shape(fd))
    out.append(tree_scatter(rng, 190))
    out.append(title_text_paths())
    return svg_doc(''.join(out), fd)

# ---------------- 三檔：低對比平塗場 ----------------
def flat_field(items):
    """items: (d, color) -> 同色合併，opacity 0.35（v12 低對比平塗場）。"""
    groups = defaultdict(list)
    for d, c in items:
        groups[c].append(d)
    return ''.join(f'<path d="{" ".join(ds)}" stroke="{c}" stroke-width="1.9" '
                   f'stroke-linecap="round" fill="none" opacity="0.35"/>'
                   for c, ds in groups.items())

def tier3():
    rng = RNG(20261224)
    fd = forest_d(rng)
    out = base_open()

    # 天空平塗場：方向水平微波（順 bokashi 色帶），色=該 y 底色 ±3%
    sky = []
    for _ in range(1500):
        x, y = rng.range(11, 362), rng.range(9, 250)
        base = grad_at(SKY_STOPS, (y - 8) / 246)
        c = shade(base, rng.range(0.975, 1.025))
        ln, dy = rng.range(8, 16), math.sin(x / 52 + y / 26) * 1.1
        sky.append((f'M{x:.0f} {y:.0f} l{ln:.0f} {dy:.1f}', c))
    out.append(flat_field(sky))

    # 雲帶底形（同二檔形狀）+ 雲內平塗場（水平，順雲帶走向）。
    # 筆觸以雲形本身 clip，否則奶油色短劃落在藍天上就不再是低對比。
    cloud_ds = clouds(rng, density=0.95)
    out += [f'<path d="{d}" fill="{CLOUD_C}"/>' for d in cloud_ds]
    cloud_strokes = []
    y = 40.0
    while y < 192:
        x_max = left_slope_x(y) - 4 if y > 56 else 340
        for _ in range(60):
            x = rng.range(14, max(20, x_max))
            c = shade(CLOUD_C, rng.range(0.975, 1.025))
            cloud_strokes.append((f'M{x:.0f} {y + rng.range(-3.2, 3.2):.0f} '
                                  f'l{rng.range(6, 12):.0f} {rng.range(-0.6, 0.6):.1f}', c))
        y += rng.range(8.5, 11.5)
    clip = ''.join(f'<path d="{d}"/>' for d in cloud_ds)
    out.append(f'<clipPath id="clipClouds">{clip}</clipPath>'
               f'<g clip-path="url(#clipClouds)">{flat_field(cloud_strokes)}</g>')

    # 富士山底形 + 平塗場：方向順坡面（近水平、離峰軸漸向外下傾，貼合色面），
    # 色=該 y 山體底色 ±3%，裁在山體內。
    out.append(fuji_shape())
    fuji = []
    for _ in range(1900):
        x, y = rng.range(60, 368), rng.range(54, 252)
        base = grad_at(FUJI_STOPS, (y - 52) / 202)
        c = shade(base, rng.range(0.975, 1.025))
        ang = 0.16 * math.tanh((x - 291) / 55) * max(0.0, 1 - (y - 54) / 150)
        ln = rng.range(7, 14)
        fuji.append((f'M{x:.0f} {y:.0f} l{ln * math.cos(ang):.1f} {ln * math.sin(ang):.1f}', c))
    out.append(f'<g clip-path="url(#clipFuji)">{flat_field(fuji)}</g>')

    # 固定形狀壓在平塗場上：雪紋、森林、散樹、題字（沿用二檔）
    out += snow(rng, detailed=True)
    out.append(forest_shape(fd))
    forest = []
    for _ in range(850):
        x, y = rng.range(11, 368), rng.range(186, 252)
        base = mix('#33525e', '#5d7a72', max(0.0, min(1.0, (x - 60) / 300)))
        c = shade(base, rng.range(0.975, 1.025))
        forest.append((f'M{x:.0f} {y:.0f} l{rng.range(-0.7, 0.7):.1f} {-rng.range(2.4, 4.2):.1f}', c))
    out.append(f'<g clip-path="url(#clipForest)">{flat_field(forest)}</g>')
    out.append(tree_scatter(rng, 320))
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
