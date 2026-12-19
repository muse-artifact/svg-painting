#!/usr/bin/env python3
"""Girl with a Pearl Earring, tiers 1-3, guide v10.0.2. Canvas 380x450.
Source: Wikimedia Commons File:1665 Girl with a Pearl Earring.jpg (1280px thumb).
Coordinates measured on 10x10 grid overlay."""
import math

W, H = 380, 450
C = dict(
    bg="#211a10", bg2="#2b2114",
    blue_light="#7ea6cf", blue="#3d74b8", blue_dark="#23497e",
    yellow="#e3d3a4", yellow_shadow="#b39b62", yellow_deep="#8a7440",
    skin_light="#eed3b8", skin="#deb894", skin_mid="#c9a07c", skin_shadow="#9a7355",
    lips="#b4655a", lips_dark="#8c443c",
    dress="#b98a3e", dress_light="#d3a856", dress_shadow="#6e5a2e", back="#4a4426",
    collar="#e9e6da", pearl="#d8d5cc", pearl_shadow="#8f8b80",
    dark="#2a1d12",
)

FACE = ("M132 132 C120 150 118 186 124 216 C129 242 140 260 156 268 "
        "C182 272 208 260 222 236 C232 218 234 192 228 168 "
        "C220 144 198 129 172 127 C156 126 140 127 132 132 Z")
SCARF_BLUE = ("M128 134 C142 104 174 84 208 82 C238 82 258 104 262 140 "
              "C264 172 258 200 246 214 C232 192 214 168 192 150 "
              "C168 132 146 128 128 134 Z")
SCARF_YELLOW = ("M196 84 C214 58 248 48 272 60 C292 72 300 98 302 140 "
                "C304 200 306 280 312 340 L282 344 C276 280 272 210 268 150 "
                "C264 112 238 88 196 84 Z")
SCARF_TAIL_BLUE = "M282 344 L312 340 L316 362 L284 364 Z"
DRESS = ("M178 292 C150 330 128 392 114 450 L326 450 C322 396 312 330 292 282 "
         "C262 262 214 268 178 292 Z")
COLLAR = "M172 310 C202 284 244 264 284 256 L286 266 C246 274 208 292 182 318 Z"
NECK = "M182 264 L212 260 L216 290 L188 298 Z"


def features(detail=False):
    s = []
    # eyes: white, iris, pupil, highlight, lid line, brow
    for cx, cy, w in [(142, 170, 19), (186, 174, 21)]:
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{w/2}" ry="{w*0.32:.1f}" fill="#f2ead9"/>')
        s.append(f'<circle cx="{cx-1}" cy="{cy}" r="{w*0.21:.1f}" fill="#4a3520"/>')
        s.append(f'<circle cx="{cx-1}" cy="{cy}" r="{w*0.11:.1f}" fill="#140d06"/>')
        s.append(f'<circle cx="{cx-2.5}" cy="{cy-1.5}" r="1.3" fill="#ffffff"/>')
        s.append(f'<path d="M{cx-w/2} {cy-1} Q{cx} {cy-w*0.42:.0f} {cx+w/2} {cy-1}" fill="none" '
                 f'stroke="{C["dark"]}" stroke-width="1.8" stroke-linecap="round"/>')
        s.append(f'<path d="M{cx-w/2-1} {cy-11} Q{cx} {cy-16} {cx+w/2+1} {cy-12}" fill="none" '
                 f'stroke="#6e5136" stroke-width="2.2" stroke-linecap="round" opacity="0.8"/>')
    # nose: bridge shadow, tip, nostril shadow
    s.append(f'<path d="M162 178 C158 194 154 206 150 214" fill="none" stroke="{C["skin_shadow"]}" '
             f'stroke-width="3" stroke-linecap="round" opacity="0.55"/>')
    s.append(f'<path d="M144 220 Q154 226 166 220" fill="none" stroke="{C["skin_shadow"]}" '
             f'stroke-width="2.6" stroke-linecap="round" opacity="0.7"/>')
    if detail:
        s.append(f'<ellipse cx="156" cy="212" rx="6" ry="4" fill="{C["skin_light"]}" opacity="0.8"/>')
    # mouth: lower lip, upper lip, seam, highlight
    s.append(f'<path d="M140 240 Q153 252 168 240 Q153 247 140 240 Z" fill="{C["lips"]}"/>')
    s.append(f'<path d="M140 240 Q147 232 153 236 Q159 232 168 240 Q153 244 140 240 Z" fill="{C["lips_dark"]}"/>')
    s.append(f'<path d="M140 240 Q153 244 168 240" fill="none" stroke="#5e2a24" stroke-width="1.6"/>')
    if detail:
        s.append('<ellipse cx="150" cy="243" rx="5" ry="1.8" fill="#e8a294" opacity="0.85"/>')
    # ear + pearl
    s.append(f'<ellipse cx="232" cy="218" rx="7" ry="11" fill="{C["skin_shadow"]}" opacity="0.85"/>')
    s.append(f'<ellipse cx="235" cy="243" rx="8.5" ry="10.5" fill="{C["pearl"]}"/>')
    s.append(f'<path d="M228 250 A8.5 10.5 0 0 0 242 250 A10 8 0 0 1 228 250 Z" fill="{C["pearl_shadow"]}" opacity="0.7"/>')
    s.append('<circle cx="232" cy="238" r="3" fill="#ffffff"/>')
    return "".join(s)


def tier(detail=False):
    defs = ""
    if detail:
        defs = ('<defs>'
                '<linearGradient id="skin" x1="0" y1="0" x2="1" y2="0.4">'
                f'<stop offset="0" stop-color="{C["skin_light"]}"/>'
                f'<stop offset="0.55" stop-color="{C["skin"]}"/>'
                f'<stop offset="1" stop-color="{C["skin_mid"]}"/></linearGradient>'
                '<linearGradient id="scarf" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{C["blue_light"]}"/>'
                f'<stop offset="1" stop-color="{C["blue_dark"]}"/></linearGradient>'
                '<filter id="soft" x="-60%" y="-60%" width="220%" height="220%">'
                '<feGaussianBlur stdDeviation="6"/></filter>'
                f'<clipPath id="faceclip"><path d="{FACE}"/></clipPath></defs>')
    face_fill = "url(#skin)" if detail else C["skin"]
    scarf_fill = "url(#scarf)" if detail else C["blue"]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        defs,
        f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>',
        f'<path d="{DRESS}" fill="{C["dress"]}"/>',
        f'<path d="M236 272 C268 264 292 272 300 292 L310 450 L238 450 Z" fill="{C["back"]}"/>',
        f'<path d="{NECK}" fill="{C["skin_shadow"]}"/>',
        f'<path d="{COLLAR}" fill="{C["collar"]}"/>',
        f'<path d="{SCARF_YELLOW}" fill="{C["yellow"]}"/>',
        f'<path d="{SCARF_TAIL_BLUE}" fill="{C["blue_light"]}"/>',
        f'<path d="{FACE}" fill="{face_fill}"/>',
    ]
    if detail:
        parts.append(
            f'<g clip-path="url(#faceclip)" filter="url(#soft)">'
            f'<ellipse cx="222" cy="210" rx="34" ry="62" fill="{C["skin_shadow"]}" opacity="0.55"/>'
            f'<ellipse cx="140" cy="196" rx="26" ry="44" fill="{C["skin_light"]}" opacity="0.6"/>'
            f'<ellipse cx="168" cy="262" rx="30" ry="14" fill="{C["skin_shadow"]}" opacity="0.5"/></g>')
        # scarf folds
        for d, col, wdt in [
            ("M150 108 C180 92 220 90 248 108", C["blue_dark"], 3),
            ("M142 124 C176 106 222 104 254 126", C["blue_light"], 2.4),
            ("M286 110 C292 180 296 260 300 336", C["yellow_shadow"], 3.4),
            ("M272 96 C282 170 286 260 290 340", C["yellow_deep"], 2.2),
            ("M214 74 C240 62 268 66 286 86", C["yellow_shadow"], 2.6),
            ("M170 330 C160 372 150 412 142 448", C["dress_shadow"], 3.4),
            ("M214 318 C206 362 200 406 196 448", C["dress_light"], 2.6),
            ("M262 330 C268 372 272 412 274 448", C["dress_shadow"], 3),
        ]:
            parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{wdt}" '
                         f'stroke-linecap="round" opacity="0.75"/>')
    parts.append(f'<path d="{SCARF_BLUE}" fill="{scarf_fill}"/>')
    if detail:
        parts.append(f'<path d="M150 108 C180 92 220 90 248 108" fill="none" '
                     f'stroke="{C["blue_dark"]}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
        parts.append(f'<path d="M142 124 C176 106 222 104 254 126" fill="none" '
                     f'stroke="{C["blue_light"]}" stroke-width="2.4" stroke-linecap="round" opacity="0.8"/>')
    parts.append(features(detail))
    parts.append('</svg>')
    return "".join(parts)


class RNG:
    def __init__(self, seed=20261219):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646


def mix(a, b, t):
    ca = [int(a[i:i+2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(ca[i]+(cb[i]-ca[i])*t):02x}" for i in range(3))


def tier3():
    r = RNG()
    groups = {"bg": {}, "face": {}, "blue": {}, "yellow": {}, "dress": {}}

    def add(region, pts, color, width):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        groups[region].setdefault((color, width), []).append(d)

    # background: sparse dark strokes
    for _ in range(500):
        x, y = r() * W, r() * H
        add("bg", [(x, y), (x + 6 + r() * 8, y + (r() - 0.5) * 3)],
            ["#1d160c", "#241b10", "#2b2114"][int(r() * 3)], 2.0)

    # face: ellipse-tangent strokes, light from left
    for _ in range(2200):
        a = r() * 2 * math.pi
        d = math.sqrt(r()) * 0.97
        x = 174 + 60 * d * math.cos(a)
        y = 198 + 72 * d * math.sin(a)
        ang = a + math.pi / 2
        pts = [(x + math.cos(ang) * i * 2.2, y + math.sin(ang) * i * 2.2) for i in range(4)]
        t = min(1.0, max(0.0, (x - 112) / 128 * 0.85 + (y - 128) / 150 * 0.25 + (r() - 0.5) * 0.25))
        add("face", pts, mix(C["skin_light"], C["skin_mid"], min(1.0, t * 1.15)), 1.4 if r() < 0.6 else 2.0)

    # blue scarf: arc strokes
    for _ in range(800):
        a = r() * 2 * math.pi
        d = math.sqrt(r()) * 0.97
        x = 198 + 72 * d * math.cos(a)
        y = 146 + 68 * d * math.sin(a)
        ang = a + math.pi / 2
        pts = [(x + math.cos(ang) * i * 2.4, y + math.sin(ang) * i * 2.4) for i in range(4)]
        t = min(1.0, max(0.0, (x - 126) / 140 * 0.8 + (r() - 0.5) * 0.3))
        add("blue", pts, mix(C["blue_light"], C["blue_dark"], t), 1.9)

    # yellow scarf + tail: vertical flowing strokes
    for _ in range(800):
        x = 262 + r() * 52
        y = 60 + r() * 282
        if y < 130:
            x = 205 + r() * 100
        pts = [(x + math.sin(i * 1.2 + y) * 2, y + i * 4) for i in range(4)]
        t = min(1.0, max(0.0, (x - 205) / 110 + (r() - 0.5) * 0.35))
        add("yellow", pts, mix(C["yellow"], C["yellow_deep"], t), 2.0)

    # dress: diagonal strokes, light from upper left
    for _ in range(1100):
        x = 120 + r() * 205
        y = 272 + r() * 178
        pts = [(x + i * 1.6, y + i * 3.4) for i in range(4)]
        t = min(1.0, max(0.0, (x - 120) / 205 * 0.75 + (y - 272) / 178 * 0.3 + (r() - 0.5) * 0.25))
        add("dress", pts, mix(C["dress_light"], C["dress_shadow"], t), 2.0)

    def render(group):
        return "".join(
            f'<path d="{" ".join(subs)}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round"/>'
            for (color, width), subs in group.items())

    defs = ('<defs>'
            f'<clipPath id="faceclip"><path d="{FACE}"/></clipPath>'
            f'<clipPath id="blueclip"><path d="{SCARF_BLUE}"/></clipPath>'
            f'<clipPath id="yellowclip"><path d="{SCARF_YELLOW}"/></clipPath>'
            f'<clipPath id="dressclip"><path d="{DRESS}"/></clipPath></defs>')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        defs,
        f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>',
        render(groups["bg"]),
        f'<path d="{DRESS}" fill="{C["dress_shadow"]}"/>',
        f'<g clip-path="url(#dressclip)">{render(groups["dress"])}</g>',
        f'<path d="M236 272 C268 264 292 272 300 292 L310 450 L238 450 Z" fill="{C["back"]}" opacity="0.85"/>',
        f'<path d="{NECK}" fill="{C["skin_shadow"]}"/>',
        f'<path d="{COLLAR}" fill="{C["collar"]}"/>',
        f'<path d="{SCARF_YELLOW}" fill="{C["yellow_shadow"]}"/>',
        f'<g clip-path="url(#yellowclip)">{render(groups["yellow"])}</g>',
        f'<path d="{SCARF_TAIL_BLUE}" fill="{C["blue_light"]}"/>',
        f'<path d="{FACE}" fill="{C["skin_mid"]}"/>',
        f'<g clip-path="url(#faceclip)">{render(groups["face"])}</g>',
        f'<path d="{SCARF_BLUE}" fill="{C["blue"]}"/>',
        f'<g clip-path="url(#blueclip)">{render(groups["blue"])}</g>',
        features(detail=True),
        '</svg>',
    ]
    return "".join(parts)


if __name__ == "__main__":
    open("pearl-earring-tier1.svg", "w").write(tier(False))
    open("pearl-earring-tier2.svg", "w").write(tier(True))
    open("pearl-earring-tier3.svg", "w").write(tier3())
    print("written")
