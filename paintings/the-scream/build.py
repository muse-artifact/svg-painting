#!/usr/bin/env python3
"""The Scream (1893, National Gallery Oslo NG.M.00939) tiers 1-3.
Source: Wikimedia Commons thumb 1280x1589, grid-measured. Canvas 380x472."""
import math
W, H = 380, 472
C = dict(sky_pale="#e0cfa8", red="#b93a26", orange="#d97b2f", yellow="#e8b93c",
         teal="#4a8a8a", fjord="#33507e", fjord_light="#8aa4c4", shore="#2c3e5e",
         land="#6d7a76", bridge="#b89a6a", bridge_dark="#7a6248", rail="#3a2e28",
         rail_light="#d9a84a", face="#e6d6ac", face_shadow="#c9b384",
         body="#22263a", body2="#313a55", people="#1c2438", edge="#9a5a4a")

def sky(detail=False):
    bands = [  # (y, color, width)
        (26, C["red"], 17), (52, C["orange"], 13), (76, C["red"], 19),
        (100, C["yellow"], 11), (118, C["orange"], 13), (134, C["yellow"], 10),
    ]
    s = [f'<rect width="{W}" height="150" fill="{C["sky_pale"]}"/>']
    for y, col, w in bands:
        s.append(f'<path d="M-5 {y} C90 {y-16} 200 {y+14} 385 {y-8}" fill="none" '
                 f'stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
        if detail:
            s.append(f'<path d="M-5 {y+9} C100 {y-4} 210 {y+20} 385 {y+2}" fill="none" '
                     f'stroke="{col}" stroke-width="3" stroke-dasharray="16 7" '
                     f'stroke-linecap="round" opacity="0.75"/>')
    if detail:
        s.append(f'<path d="M20 44 C90 34 170 40 250 34" fill="none" stroke="{C["teal"]}" '
                 f'stroke-width="5" stroke-linecap="round" opacity="0.8"/>')
    return "".join(s)

def fjord(detail=False):
    s = [f'<rect y="196" width="{W}" height="276" fill="{C["land"]}"/>',f'<path d="M0 142 C90 128 240 124 355 132 L355 250 C300 236 250 224 205 214 '
         f'C140 200 60 196 0 204 Z" fill="{C["fjord"]}"/>',
         f'<path d="M0 168 C110 156 260 154 355 164 L355 196 C240 184 110 186 0 196 Z" '
         f'fill="{C["fjord_light"]}" opacity="0.65"/>',
         # right shore slope
         f'<path d="M355 132 L355 472 L300 472 C280 360 258 280 232 222 C268 196 318 160 355 132 Z" '
         f'fill="{C["land"]}"/>',
         f'<path d="M355 140 C318 168 272 198 238 220 C262 282 284 368 302 472 L355 472 Z" '
         f'fill="{C["shore"]}" opacity="0.35"/>']
    if detail:
        for i, y in enumerate(range(160, 216, 11)):
            s.append(f'<path d="M6 {y} C90 {y-8} 200 {y+7} 330 {y-4}" fill="none" '
                     f'stroke="{C["fjord_light"] if i%2 else C["yellow"]}" stroke-width="2.4" '
                     f'stroke-dasharray="14 6" stroke-linecap="round" opacity="0.7"/>')
        for i in range(5):  # shore contour curves
            s.append(f'<path d="M{352-i*9} {170+i*38} C{310-i*8} {230+i*36} {292-i*6} {330+i*30} '
                     f'{306-i*4} 468" fill="none" stroke="{C["fjord"]}" stroke-width="2.2" '
                     f'stroke-dasharray="12 6" opacity="0.65"/>')
    return "".join(s)

def bridge(detail=False):
    s = [f'<polygon points="0,214 40,200 352,472 0,472" fill="{C["bridge"]}"/>',
         f'<polygon points="40,200 352,472 300,472 52,222" fill="{C["bridge_dark"]}" opacity="0.55"/>']
    # railing: top rail + mid rail along diagonal (38,202)->(358,424)
    for dy, col, w in [(0, C["rail_light"], 6), (16, C["rail"], 5), (34, C["rail"], 4)]:
        s.append(f'<path d="M34 {202+dy} L360 {424+dy}" stroke="{col}" stroke-width="{w}" '
                 f'stroke-linecap="round"/>')
    for t in (0.06, 0.3, 0.55, 0.8):  # posts
        x, y = 34 + 326 * t, 202 + 222 * t
        s.append(f'<path d="M{x:.0f} {y:.0f} L{x:.0f} {y+52:.0f}" stroke="{C["rail"]}" '
                 f'stroke-width="7" stroke-linecap="round"/>')
    if detail:  # deck planks along perspective
        for i in range(7):
            x0 = 6 + i * 16
            s.append(f'<path d="M{x0} 250 C{x0+34} 330 {x0+72} 410 {x0+104} 470" fill="none" '
                     f'stroke="{C["bridge_dark"]}" stroke-width="2.4" stroke-dasharray="18 8" '
                     f'opacity="0.8"/>')
    return "".join(s)

def bg_people():
    s = []
    for x, y, h in [(16, 172, 78), (40, 176, 84)]:
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="10" fill="{C["people"]}"/>')
        s.append(f'<path d="M{x-9} {y+10} L{x+9} {y+10} L{x+7} {y+h} L{x-7} {y+h} Z" '
                 f'fill="{C["people"]}"/>')
    return "".join(s)

def figure(detail=False, head_only=False):
    body = (f'<path d="M152 318 C146 366 148 424 152 472 L232 472 C230 420 228 364 222 320 '
            f'C210 302 196 294 186 294 C172 294 158 304 152 318 Z" fill="{C["body"]}"/>')
    arms = (f'<path d="M156 326 C148 292 150 262 158 240" fill="none" stroke="{C["body2"]}" '
            f'stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M220 326 C228 292 226 262 218 240" fill="none" stroke="{C["body2"]}" '
            f'stroke-width="11" stroke-linecap="round"/>')
    head = (f'<ellipse cx="188" cy="262" rx="24" ry="39" fill="{C["face"]}"/>'
            f'<path d="M188 222 C206 222 215 240 215 262 C215 288 204 302 188 302 '
            f'C200 282 202 244 188 222 Z" fill="{C["face_shadow"]}" opacity="0.55"/>'
            # hands pressed to cheeks
            f'<ellipse cx="162" cy="270" rx="6" ry="21" fill="{C["face"]}"/>'
            f'<ellipse cx="214" cy="270" rx="6" ry="21" fill="{C["face"]}"/>'
            # eyes, nostrils, open mouth
            f'<circle cx="177" cy="258" r="3.4" fill="#4a3a28"/>'
            f'<circle cx="199" cy="258" r="3.4" fill="#4a3a28"/>'
            f'<circle cx="184" cy="272" r="1.8" fill="#4a3a28"/>'
            f'<circle cx="192" cy="272" r="1.8" fill="#4a3a28"/>'
            f'<ellipse cx="188" cy="288" rx="6.5" ry="10" fill="#5a4030"/>')
    if head_only:
        return arms + head
    s = body + arms + head
    if detail:
        for x in range(164, 220, 13):  # body wave folds
            s += (f'<path d="M{x} 330 C{x-7} 380 {x+7} 426 {x-3} 468" fill="none" '
                  f'stroke="{C["body2"]}" stroke-width="3" stroke-linecap="round"/>')
    return s

def edge():
    return f'<rect x="355" width="25" height="{H}" fill="{C["edge"]}"/>'

def tier(detail=False):
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="{C["sky_pale"]}"/>',
        sky(detail), fjord(detail), bridge(detail), bg_people(),
        figure(detail), edge(), '</svg>'])

class RNG:
    def __init__(self, seed=1893): self.s = seed
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

def tier3():
    """Self-created generator (5.5): horizontal wave-band field.
    Direction: near-horizontal, sine-bent by band; region: sky/fjord bands
    parameterized by y with color by band; shore: contour-parallel arcs;
    body: vertical sine folds. Fixed shapes: head+hands last."""
    r = RNG()
    groups = {"sky": {}, "fjord": {}, "land": {}, "body": {}}
    def add(region, pts, color, width):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)
    sky_pal = ["#b5502f", "#c96a35", "#d99a44", "#c95a30", "#e0cfa8", "#5d8a8a"]
    for _ in range(2100):  # sky wave bands
        y = r() * 146
        x = r() * W
        band = int(y / 24)
        col = sky_pal[band % 5] if r() < 0.82 else sky_pal[int(r() * 6)]
        pts = [(x + i * 5, y + math.sin((x + i * 5) / 46 + band) * 4) for i in range(4)]
        add("sky", pts, col, 2.6 if r() < 0.5 else 3.6)
    fjord_pal = [C["fjord"], "#46679c", "#7d97b8", "#b8a67e", "#c9a84c"]
    for _ in range(1300):  # fjord horizontal shimmer
        y = 140 + r() * 82
        x = r() * 350
        pts = [(x + i * 5, y + math.sin((x + i * 5) / 38) * 2.4) for i in range(4)]
        add("fjord", pts, fjord_pal[int(r() * 5)], 2.2)
    for _ in range(800):  # shore contour arcs (right slope)
        t = r()
        x = 246 + r() * 106
        y = 150 + t * 316
        pts = [(x + math.sin(i * 1.2 + t * 8) * 3, y + i * 6) for i in range(4)]
        add("land", pts, [C["land"], C["shore"], "#71828a", C["fjord"]][int(r() * 4)], 2.4)
    for _ in range(420):  # bridge deck diagonal strokes
        t = r()
        x, y = r() * 150, 240 + t * 226
        pts = [(x + i * 6, y + i * 7) for i in range(4)]
        add("land", pts, [C["bridge"], C["bridge_dark"], "#cbb086", "#8a7256"][int(r() * 4)], 2.6)
    for _ in range(420):  # body vertical folds
        x = 156 + r() * 68
        y = 316 + r() * 140
        pts = [(x + math.sin(i * 1.4 + x) * 3, y + i * 6) for i in range(4)]
        add("body", pts, [C["body2"], "#3d4a6e", "#141a2c"][int(r() * 3)], 2.4)
    def render(g):
        return "".join(f'<path d="{" ".join(v)}" fill="none" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="round"/>'
                       for (c, w), v in g.items())
    clips = ('<defs>'
             '<clipPath id="skyreg"><rect width="380" height="150"/></clipPath>'
             '<clipPath id="fjordreg"><path d="M0 132 L355 132 L355 252 C300 236 250 224 '
             '205 214 C140 200 60 196 0 204 Z"/></clipPath></defs>')
    return "".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="{C["sky_pale"]}"/>',
        sky(), fjord(), bridge(), bg_people(), figure(),
        clips,
        f'<g clip-path="url(#skyreg)">{render(groups["sky"])}</g>',
        f'<g clip-path="url(#fjordreg)">{render(groups["fjord"])}</g>',
        render(groups["land"]),
        figure(),                        # body back above strokes
        render(groups["body"]),          #衣紋筆觸壓在身體上
        figure(head_only=True),          # fixed head/hands last
        edge(), '</svg>'])

if __name__ == "__main__":
    open("the-scream-tier1.svg", "w").write(tier(False))
    open("the-scream-tier2.svg", "w").write(tier(True))
    open("the-scream-tier3.svg", "w").write(tier3())
    print("written")
