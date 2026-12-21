#!/usr/bin/env python3
"""神奈川沖浪裏 18.0.0 從頭重跑產生器。固定種子，輸出 skeleton/tier1/2/3。"""
import math, os, re, subprocess, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
W, H = 380, 262
_s = [20261222]
def rnd():
    _s[0] = (_s[0] * 16807) % 2147483647
    return (_s[0] - 1) / 2147483646
def rr(a, b): return a + rnd() * (b - a)

# 色票（像素取樣後上調飽和）
SKY1, SKY2 = "#e8d3ae", "#dfc49c"
CLOUD = "#f4ecd8"
GRAY1, GRAY2 = "#b3aa9a", "#3d3c36"
WHITE = "#f6f1e2"
FOAM = "#eef0e6"
LBLUE = "#8fb4c9"
MBLUE = "#3d6a9e"
DBLUE = "#16236b"
DDBLUE = "#0d174e"
OCHRE = "#c8a35a"
OCHRE_D = "#9a7a3c"
INK = "#22252a"

def P(pts, close=True):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return d + (" Z" if close else "")
def smooth(pts, close=True):
    """Catmull-Rom -> cubic"""
    if len(pts) < 3: return P(pts, close)
    ext = ([pts[-1]] + pts + [pts[0], pts[1]]) if close else ([pts[0]] + pts + [pts[-1], pts[-1]])
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    rng = range(len(pts)) if close else range(len(pts) - 1)
    for i in rng:
        p0, p1, p2, p3 = ext[i], ext[i+1], ext[i+2], ext[i+3]
        c1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
        c2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + (" Z" if close else "")
def curve_pt(pts, t):
    # polyline interpolation by arc-ish parameter (index based)
    n = len(pts) - 1
    f = min(max(t, 0), 1) * n
    i = min(int(f), n - 1); u = f - i
    return (pts[i][0] + (pts[i+1][0]-pts[i][0])*u, pts[i][1] + (pts[i+1][1]-pts[i][1])*u)

# ---- 關鍵形體座標（量測）----
# 巨浪外包絡：左緣入畫 -> 浪峰 -> 爪尖 -> 內凹壁 -> 浪谷 -> 左下
WAVE_OUT = [(-5,108),(28,82),(66,56),(102,38),(132,31),(160,38),(186,52),(208,70),(224,88),
            (214,96),(196,92),(182,104),(168,128),(158,152),(150,176),(128,192),(88,200),(40,196),(-5,186)]
# 巨浪內緣（深藍帶紋區的內界，順浪體流向）
WAVE_IN = [(-5,186),(40,196),(88,200),(128,192),(150,176),(158,152),(168,128),(182,104),(198,94),(216,92)]
# 前景浪：白色泡沫峰大質量，峰在中左，掃向右下
FG_CREST = [(-5,196),(30,182),(66,168),(98,156),(124,150),(148,160),(180,182),(224,204),(282,222),(340,234),(385,240)]
FG_BODY = FG_CREST + [(385,267),(-5,267)]
def body_path(pts):
    return smooth(pts[:-2], False) + f" L{pts[-2][0]} {pts[-2][1]} L{pts[-1][0]} {pts[-1][1]} Z"
# 右坡浪：右緣高，弧形浪谷降至中央
RS_CREST = [(385,104),(352,128),(322,152),(292,174),(264,192),(240,202),(214,208)]
RS_BODY = RS_CREST + [(385,267),(190,267)]
# 灰暈染海面（開放邊界，上緣波浪漸隱）
GRAY_SEA = [(148,144),(180,130),(212,124),(244,120),(276,118),(308,117),(340,116),(385,114),(385,215),(330,208),(272,198),(224,198),(186,188),(160,166)]
CLOUD_SHAPE = [(218,82),(240,68),(262,62),(278,50),(292,52),(302,62),(326,66),(338,74),(316,80),(290,78),(266,85),(238,86),(224,87)]
FUJI = [(200,196),(222,176),(239,162),(256,176),(280,196)]
FUJI_SNOW = [(222,176),(239,162),(256,176),(248,181),(241,177),(234,182),(227,179)]

def claw(x, y, ang, ln, wid, fill, depth=2):
    """鉤爪泡沫：描邊指形逐段收細，尖端下探內勾，遞迴分岔"""
    steps = 6
    a = ang
    cx, cy = x, y
    centers = []
    for i in range(steps + 1):
        centers.append((cx, cy, a))
        a += 0.17
        cx += math.cos(a) * ln / steps
        cy += math.sin(a) * ln / steps
    out = []
    for i in range(steps):
        t = i / steps
        wdt = max(wid * 1.5 * (1 - t * 0.85), 0.45)
        (x1, y1, _), (x2, y2, _) = centers[i], centers[i+1]
        out.append(f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{fill}" stroke-width="{wdt:.2f}" stroke-linecap="round" fill="none" opacity="0.88"/>')
    if depth > 0:
        for t in (0.4, 0.65):
            i = int(t * steps)
            px, py, pa = centers[i]
            out += claw(px, py, pa + rr(0.35, 0.65), ln * 0.45, wid * 0.55, fill, depth - 1)
    return out

def foam_along(pts, n, size, fill, ang_base, jitter=0.35):
    out = []
    for i in range(n):
        t = i / max(n - 1, 1)
        x, y = curve_pt(pts, t)
        # 切線
        x2, y2 = curve_pt(pts, min(t + 0.02, 1))
        tang = math.atan2(y2 - y, x2 - x)
        out += claw(x + rr(-3, 3), y + rr(-2, 2), ang_base + tang * 0.35 + rr(-jitter, jitter),
                    size * rr(0.8, 1.35), size * 0.15, fill, depth=2)
    return out

def boat(x1, y1, x2, y2, thick, tier):
    """長船：甲板直邊、船腹弧、兩端上翹"""
    L = math.hypot(x2-x1, y2-y1)
    ang = math.degrees(math.atan2(y2-y1, x2-x1))
    hull = [(-L/2, -thick*0.62), (-L*0.40, -thick*0.30), (-L*0.15, -thick*0.12), (L*0.18, -thick*0.12), (L*0.42, -thick*0.38), (L/2, -thick*0.72),
            (L*0.42, thick*0.38), (L*0.14, thick*0.82), (-L*0.20, thick*0.80), (-L*0.42, thick*0.30)]
    mx, my = (x1+x2)/2, (y1+y2)/2
    g = f'transform="translate({mx:.1f} {my:.1f}) rotate({ang:.1f})"'
    out = [f'<g {g}><path d="{smooth(hull)}" fill="{OCHRE}" stroke="{INK}" stroke-width="0.8"/>']
    if tier >= 2:
        deck = [(-L*0.44,-thick*0.30),(-L*0.15,-thick*0.14),(L*0.18,-thick*0.14),(L*0.44,-thick*0.40),(L*0.36,thick*0.28),(-L*0.34,thick*0.30)]
        out.append(f'<path d="{smooth(deck)}" fill="#d9b878"/>')
        out.append(f'<path d="M{-L*0.44:.1f} {-thick*0.28:.1f} L{L*0.44:.1f} {-thick*0.36:.1f}" stroke="#5a4632" stroke-width="1.7" fill="none"/>')
        for k in (-0.28, -0.05, 0.18, 0.36):
            out.append(f'<path d="M{L*k:.1f} {-thick*0.15:.1f} L{L*k:.1f} {thick*0.85:.1f}" stroke="{OCHRE_D}" stroke-width="0.9" fill="none"/>')
        out.append(f'<path d="M{-L*0.38:.1f} {thick*0.42:.1f} Q0 {thick*0.78:.1f} {L*0.40:.1f} {thick*0.30:.1f}" stroke="{OCHRE_D}" stroke-width="1.0" fill="none"/>')
    out.append("</g>")
    return out


def boat_curve(top, bottom, tier):
    """彎曲長船：上緣甲板線、下緣船腹，尺度依量測細長"""
    out = [f'<path d="{P(top + bottom[::-1])}" fill="{OCHRE}" stroke="{INK}" stroke-width="0.8" stroke-linejoin="round"/>']
    if tier >= 1:
        # 甲板面（上緣內縮帶）
        deck_top = [(x, y + 1.2) for x, y in top]
        deck_bot = [(x, y + (b[1] - y) * 0.45) for (x, y), b in zip(top, bottom[::-1])]
        out.append(f'<path d="{P(deck_top + deck_bot[::-1])}" fill="#d9b878" opacity="0.9"/>')
        out.append(f'<path d="{smooth([(x, y + 1.6) for x, y in top], False)}" stroke="#5a4632" stroke-width="1.4" fill="none"/>')
    if tier >= 2:
        # 板線：沿船身等分連上、下緣
        for f in (0.18, 0.36, 0.54, 0.72, 0.88):
            tx, ty = curve_pt(top, f); bx, by = curve_pt(bottom, 1 - f)
            out.append(f'<path d="M{tx:.1f} {ty+1:.1f} L{bx:.1f} {by-0.5:.1f}" stroke="{OCHRE_D}" stroke-width="0.8" fill="none"/>')
        mid = [((x + b[0]) / 2, (y + b[1]) / 2 + 1.5) for (x, y), b in zip(top, bottom[::-1])]
        out.append(f'<path d="{smooth(mid, False)}" stroke="{OCHRE_D}" stroke-width="0.9" fill="none"/>')
    return out

# 三船量測座標（380x262）：細長、浪谷遮擋
BOAT_LEFT_TOP = [(8,128),(28,142),(52,154),(76,168),(88,176)]
BOAT_LEFT_BOT = [(74,194),(48,186),(26,170),(14,150),(10,138)]
BOAT_MID_TOP = [(204,190),(240,192),(276,184),(308,168),(334,152),(350,140)]
BOAT_MID_BOT = [(344,148),(328,162),(304,176),(272,190),(238,198),(214,196)]
BOAT_FRONT_TOP = [(152,206),(186,224),(224,234),(260,237),(292,235)]
BOAT_FRONT_BOT = [(288,243),(250,247),(212,243),(182,232),(162,218)]

def foam_clusters(pts, n, rmin, rmax, colors, dx=0, dy=0, spread=3.0):
    """泡沫簇質量：沿緣重疊圓簇，非散布鉤記"""
    out = []
    for i in range(n):
        t = (i + rnd() * 0.8) / n
        x, y = curve_pt(pts, min(t, 1))
        r = rr(rmin, rmax)
        c = colors[i % len(colors)]
        out.append(f'<circle cx="{x+dx+rr(-spread,spread):.1f}" cy="{y+dy+rr(-spread*0.7,spread*0.7):.1f}" r="{r:.1f}" fill="{c}" opacity="{rr(0.82,0.98):.2f}"/>')
    return out

def scallop_band(pts, depth, color):
    """沿緣鋸齒泡沫帶（單一路徑，一檔破碎邊）"""
    top, bot = [], []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        x, y = curve_pt(pts, t)
        top.append((x, y - 1.5))
        d = depth * (0.45 + 0.55 * abs(math.sin(i * 2.7)))
        bot.append((x, y + d))
    return f'<path d="{P(top + bot[::-1])}" fill="{color}"/>'

def crew(x1, y1, x2, y2, n, r=3.4):
    out = []
    # 先鋪一團深色衣身質量，船員只作頭肩暗示
    for i in range(n):
        t = i / max(n - 1, 1)
        x = x1 + (x2 - x1) * t + rr(-2.2, 2.2)
        y = y1 + (y2 - y1) * t + rr(-1.6, 1.6)
        out.append(f'<ellipse cx="{x:.1f}" cy="{y+1.2:.1f}" rx="{r*0.78:.1f}" ry="{r*1.05:.1f}" fill="#24366b"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y-r*0.72:.1f}" r="{r*0.40:.1f}" fill="#e8d9c4"/>')
    return out

def spray(n, x0, x1, y0, y1):
    out = []
    for _ in range(n):
        x, y = rr(x0, x1), rr(y0, y1)
        # 密度往左下（浪爪下方）集中
        if rnd() < 0.55: x = x0 + (x - x0) * 0.45
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr(0.6,1.7):.1f}" fill="{WHITE}" opacity="{rr(0.5,0.95):.2f}"/>')
    return out

def text_paths():
    """題字+落款：字形轉路徑（usvg + 明確字型檔），快取"""
    cache = os.path.join(OUT, ".text-cache.svg")
    if not os.path.exists(cache):
        tspans = ""
        col1 = "冨嶽三十六景"; col2 = "神奈川沖浪裏"
        for i, ch in enumerate(col1):
            tspans += f'<tspan x="27.5" y="{33+i*8.6}">{ch}</tspan>'
        for i, ch in enumerate(col2):
            tspans += f'<tspan x="19.8" y="{50+i*8.6}">{ch}</tspan>'
        sig = "前北斎為一筆"
        sig_spans = ""
        for i, ch in enumerate(sig):
            sig_spans += f'<tspan x="7.5" y="{56+i*5.6}">{ch}</tspan>'
        src = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 262"><text font-family="Noto Serif CJK JP" font-size="7.6" fill="{INK}">{tspans}</text><text font-family="Noto Serif CJK JP" font-size="5.0" fill="{INK}">{sig_spans}</text></svg>'
        # 落款字級較小，另行處理：上面同字級可接受，位置在框左
        open("/tmp/gw-text-src.svg", "w").write(src)
        subprocess.run(["/home/hatch/workspace/tools/resvg-0.51.0/usvg", "--use-font-file",
                        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
                        "--skip-system-fonts", "/tmp/gw-text-src.svg", cache], check=True)
    txt = open(cache).read()
    return "".join(re.findall(r"<path[^>]*/>", txt))

def bands(outer, inner, specs, clip_id):
    """帶狀插值條紋：outer->inner 之間 k 分帶，順浪體流向"""
    out = [f'<g clip-path="url(#{clip_id})">']
    for (k0, k1, color, t0, t1) in specs:
        pts_a, pts_b = [], []
        steps = 26
        for i in range(steps + 1):
            t = t0 + (t1 - t0) * i / steps
            oa, ia = curve_pt(outer, t), curve_pt(inner, t)
            pts_a.append((oa[0] + (ia[0]-oa[0])*k0, oa[1] + (ia[1]-oa[1])*k0))
            pts_b.append((oa[0] + (ia[0]-oa[0])*k1, oa[1] + (ia[1]-oa[1])*k1))
        out.append(f'<path d="{smooth(pts_a + pts_b[::-1])}" fill="{color}"/>')
    out.append("</g>")
    return out

DEFS = f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY1}"/><stop offset="1" stop-color="{SKY2}"/></linearGradient>
<linearGradient id="gray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GRAY1}" stop-opacity="0"/><stop offset="0.5" stop-color="#8d877b" stop-opacity="0.45"/><stop offset="0.7" stop-color="#6e6a60" stop-opacity="0.95"/><stop offset="1" stop-color="{GRAY2}"/></linearGradient>
<clipPath id="waveclip"><path d="{smooth(WAVE_OUT)}"/></clipPath>
<clipPath id="fgclip"><path d="{body_path(FG_BODY)}"/></clipPath>
<clipPath id="rsclip"><path d="{body_path(RS_BODY)}"/></clipPath>
</defs>'''

def base_layers(tier):
    e = []
    e.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    # 雲（淡色，開放形）
    e.append(f'<path d="{smooth(CLOUD_SHAPE)}" fill="{CLOUD}" opacity="0.46"/>')
    e.append(f'<path d="{smooth([(14,70),(32,58),(54,56),(66,64),(48,72),(20,74)])}" fill="{CLOUD}" opacity="0.62"/>')
    # 灰暈染海面
    e.append(f'<path d="{smooth(GRAY_SEA)}" fill="url(#gray)"/>')
    # 富士山
    e.append(f'<path d="{P(FUJI)}" fill="{DBLUE}"/>')
    e.append(f'<path d="{P(FUJI_SNOW)}" fill="{WHITE}"/>')
    # 右下海面色塊（補灰海與前景峰之間的楔形空面）
    e.append(f'<path d="{smooth([(168,214),(226,202),(292,186),(348,168),(385,156),(385,267),(168,267)])}" fill="{MBLUE}"/>')
    e.append(f'<path d="{smooth([(214,230),(286,208),(352,190),(385,182),(385,267),(214,267)])}" fill="{DBLUE}"/>')
    # 右坡浪體（白底，帶紋後加）
    e.append(f'<path d="{body_path(RS_BODY)}" fill="{FOAM}"/>')
    # 巨浪本體白底
    e.append(f'<path d="{smooth(WAVE_OUT)}" fill="{DBLUE}"/>')
    crest_curve = WAVE_OUT[:10]
    specs = [(0.0,0.26,WHITE,0.0,1.0),(0.26,0.33,LBLUE,0.0,1.0),(0.33,0.415,DBLUE,0.0,1.0),(0.42,0.435,LBLUE,0.02,0.98),(0.44,0.50,DBLUE,0.0,1.0),
             (0.50,0.53,LBLUE,0.02,0.98),(0.53,0.68,DDBLUE,0.0,1.0),(0.68,0.705,LBLUE,0.05,0.95),
             (0.71,0.78,DBLUE,0.0,1.0),(0.78,0.795,LBLUE,0.05,0.95),(0.80,0.86,DBLUE,0.0,1.0),(0.86,0.885,MBLUE,0.05,0.95),(0.89,1.05,DDBLUE,0.0,1.0)]
    e += bands(crest_curve, WAVE_IN, specs, "waveclip")
    # 左下深藍浪（前景左下捲浪）
    # 前景白色泡沫浪峰大質量
    e.append(f'<path d="{body_path(FG_BODY)}" fill="{FOAM}"/>')
    e.append(scallop_band(FG_CREST[1:8], 7, LBLUE))
    # 前景浪面藍帶（下半，順坡掃向右下）
    fg_specs = [(0.42,0.58,LBLUE,0.05,1.0),(0.58,0.76,MBLUE,0.12,1.0),(0.76,1.35,DBLUE,0.25,1.0)]
    fg_inner = [(x, y + 78) for x, y in FG_CREST]
    e += bands(FG_CREST, fg_inner, fg_specs, "fgclip")
    # 右坡帶紋
    rs_inner = [(x - 34, y + 58) for x, y in RS_CREST]
    rs_specs = [(0.45,0.58,LBLUE,0.0,1.0),(0.58,0.75,MBLUE,0.0,1.0),(0.75,0.80,WHITE,0.1,1.0),(0.80,1.05,DBLUE,0.05,1.0)]
    e += bands(RS_CREST, rs_inner, rs_specs, "rsclip")
    e.append(f'<path d="{smooth([(-5,214),(24,202),(52,206),(66,224),(58,248),(34,262),(-5,262)])}" fill="{DBLUE}"/>')
    e.append(f'<path d="{smooth([(52,206),(84,200),(108,212),(112,234),(96,254),(70,262),(58,248),(66,224)])}" fill="{MBLUE}"/>')
    e.append(f'<path d="{smooth([(196,262),(292,224),(385,196),(385,262)])}" fill="{MBLUE}"/>')
    e.append(f'<path d="{smooth([(268,262),(332,232),(385,216),(385,262)])}" fill="{DBLUE}"/>')
    e.append(f'<path d="{smooth([(196,262),(292,224),(385,196),(385,202),(300,232),(222,262)])}" fill="{FOAM}"/>')
    e.append(f'<path d="{smooth([(385,118),(340,146),(306,170),(278,190),(300,206),(348,196),(385,176)])}" fill="{MBLUE}"/>')
    e.append(f'<path d="{smooth([(385,140),(348,164),(320,184),(340,198),(385,182)])}" fill="{DBLUE}"/>')
    # 三船（一檔形體；左船被前景峰遮下半 -> 先畫左船再補前景峰緣泡沫在二檔）
    e += boat_curve(BOAT_LEFT_TOP, BOAT_LEFT_BOT, tier)
    e.append(scallop_band([(56,180),(80,170),(106,159)], 7, FOAM))
    e += boat_curve(BOAT_MID_TOP, BOAT_MID_BOT, tier)
    e += boat_curve(BOAT_FRONT_TOP, BOAT_FRONT_BOT, tier)
    # 題字框
    e.append(f'<rect x="16" y="22" width="18" height="76" fill="#efe8d6" stroke="{INK}" stroke-width="0.8"/>')
    if tier == 1:
        e.append(f'<rect x="25.5" y="27" width="5" height="52" fill="#cbbfa4"/>')
        e.append(f'<rect x="18.5" y="44" width="5" height="50" fill="#cbbfa4"/>')
    return e

def detail_layers(tier):
    e = []
    # 浪冠泡沫質量：沿白冠下緣重疊簇，爪尖分岔下探
    crest = WAVE_OUT[1:10]
    e += foam_clusters(crest, 230, 0.9, 2.3, [WHITE, FOAM, FOAM, FOAM], dy=5, spread=5)
    e += foam_clusters([(150,44),(176,56),(200,72),(218,86)], 110, 0.9, 2.5, [WHITE, FOAM, LBLUE], dy=7, spread=5.5)
    e += foam_along(WAVE_OUT[7:10], 7, 14, FOAM, 1.45, jitter=0.2)
    e += foam_along([(196,92),(182,104),(172,120)], 5, 12, FOAM, 1.9, jitter=0.2)
    # 左坡泡沫簇（浪面下半）
    e += foam_clusters([(6,150),(30,128),(58,106),(84,88)], 70, 1.1, 2.9, [FOAM, WHITE, LBLUE], spread=4.5)
    e += foam_clusters([(24,172),(52,152),(82,132),(108,116)], 60, 1.0, 2.7, [LBLUE, FOAM, WHITE], spread=4.5)
    # 前景峰泡沫簇破碎邊
    e += foam_clusters(FG_CREST[0:8], 200, 0.9, 2.2, [WHITE, FOAM, FOAM, FOAM], dy=4, spread=5)
    e += foam_clusters([(40,206),(78,196),(116,190),(150,196)], 56, 1.0, 2.6, [LBLUE, FOAM], spread=4.5)
    # 右坡白沫緣簇
    e += foam_clusters(RS_CREST, 130, 0.9, 2.1, [WHITE, FOAM, FOAM, FOAM], dy=4, spread=4.5)
    # 飛沫點（灰海面）
    e += spray(150, 165, 330, 92, 196)
    # 浪面白點（深藍帶上，k 自深藍區起）
    for _ in range(90):
        t = rnd(); k = rr(0.4, 1.0)
        oa, ia = curve_pt(WAVE_OUT, t), curve_pt(WAVE_IN, t)
        x, y = oa[0]+(ia[0]-oa[0])*k, oa[1]+(ia[1]-oa[1])*k
        e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr(0.5,1.3):.1f}" fill="{WHITE}" opacity="0.85"/>')
    for k in (0.50,0.60,0.71,0.80,0.90):
        pts=[]
        for i in range(21):
            t=i/20; oa,ia=curve_pt(WAVE_OUT[:10],t),curve_pt(WAVE_IN,t)
            pts.append((oa[0]+(ia[0]-oa[0])*k, oa[1]+(ia[1]-oa[1])*k))
        e.append(f'<path d="{smooth(pts,False)}" stroke="{WHITE}" stroke-width="0.7" fill="none" opacity="0.45"/>')
    # 船員小簇（船尾集中，尺度縮小）
    e += crew(38, 152, 66, 168, 5, 2.1)
    e += crew(314, 155, 342, 142, 7, 2.2)
    e += crew(262, 231, 289, 230, 6, 2.3)
    # 題字落款字形路徑
    e.append(text_paths())
    return e

def texture_layers():
    """三檔低對比平塗場：分區 clip、順形體方向、明度差小"""
    e = []
    def strokes(n, gen, color, width, opacity, clip=None):
        paths = []
        for _ in range(n):
            pts = gen()
            if pts: paths.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
        g = f'<path d="{" ".join(paths)}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round" opacity="{opacity}"/>'
        return f'<g clip-path="url(#{clip})">{g}</g>' if clip else g
    # 天空紙紋
    e.append(strokes(260, lambda: [(x:=rr(0,380), y:=rr(0,110)), (x+rr(6,16), y+rr(-1,1))], "#d9bd92", 0.7, 0.07))
    # 灰海面水平微紋
    e.append(strokes(240, lambda: [(x:=rr(150,380), y:=rr(100,205)), (x+rr(5,13), y+rr(-0.8,0.8))], "#8f887a", 0.7, 0.07))
    # 巨浪帶紋順流向短筆
    def wave_stroke():
        t, k = rnd(), rr(0.3, 1.0)
        pts = []
        for i in range(4):
            tt = t + i * 0.012
            oa, ia = curve_pt(WAVE_OUT, tt), curve_pt(WAVE_IN, tt)
            pts.append((oa[0]+(ia[0]-oa[0])*k, oa[1]+(ia[1]-oa[1])*k))
        return pts
    e.append(strokes(420, wave_stroke, "#2a3f8f", 0.75, 0.08, "waveclip"))
    e.append(strokes(220, wave_stroke, "#cfe0ea", 0.7, 0.07, "waveclip"))
    # 前景白峰淺藍順坡紋
    def fg_stroke():
        t, k = rnd(), rr(0.02, 0.6)
        pts = []
        for i in range(4):
            tt = t + i * 0.015
            oa = curve_pt(FG_CREST, tt)
            pts.append((oa[0], oa[1] + 78 * k + i * 1.2))
        return pts
    e.append(strokes(340, fg_stroke, "#b9cfdd", 0.75, 0.11, "fgclip"))
    # 右坡順坡紋
    def rs_stroke():
        t, k = rnd(), rr(0.05, 0.9)
        pts = []
        for i in range(4):
            tt = t + i * 0.015
            oa = curve_pt(RS_CREST, tt)
            pts.append((oa[0] - 6*k, oa[1] + 62*k + i * 0.8))
        return pts
    e.append(strokes(260, rs_stroke, "#7fa6c4", 0.75, 0.10, "rsclip"))
    return e

def svg_doc(elems):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{DEFS}' + "".join(elems) + "</svg>"

def skeleton():
    lines = [
        ("giant-wave-envelope", WAVE_OUT[:10]),
        ("giant-wave-inner-concave", WAVE_OUT[9:16]),
        ("foreground-crest", FG_CREST),
        ("right-slope-crest", RS_CREST),
        ("gray-sea-boundary", GRAY_SEA[:6]),
        ("fuji", FUJI),
        ("boat-left-axis", [(8,128),(84,180)]),
        ("boat-mid-axis", [(204,190),(350,140)]),
        ("boat-front-axis", [(152,206),(292,235)]),
        ("title-box", [(16,22),(34,22),(34,98),(16,98)]),
    ]
    e = [f'<rect width="{W}" height="{H}" fill="#f2ead8"/>']
    for name, pts in lines:
        e.append(f'<path id="{name}" d="{smooth(pts, False)}" fill="none" stroke="#c0392b" stroke-width="1.6"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">' + "".join(e) + "</svg>"

def main():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "skeleton.svg"), "w").write(skeleton())
    _s[0] = 20261222
    open(os.path.join(OUT, "tier1.svg"), "w").write(svg_doc(base_layers(1)))
    _s[0] = 20261222
    open(os.path.join(OUT, "tier2.svg"), "w").write(svg_doc(base_layers(2) + detail_layers(2)))
    _s[0] = 20261222
    open(os.path.join(OUT, "tier3.svg"), "w").write(svg_doc(base_layers(3) + texture_layers() + detail_layers(3)))
    for f in ("skeleton", "tier1", "tier2", "tier3"):
        txt = open(os.path.join(OUT, f + ".svg")).read()
        subs = txt.count("M")  # 近似子路徑
        print(f, len(txt), "bytes, ~subpaths", subs)

if __name__ == "__main__":
    main()
