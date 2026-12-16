"""Draws the sun that won't set.

    pip install fonttools
    python source/sun.py path/to/Elsie-Regular.ttf

Writes assets/sun-night.svg and assets/sun-day.svg.
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

W, H, SEA, X, R = 1200, 470, 300, 905, 128
LINES = ["Stay a little", "longer."]
THEMES = {"night": dict(ink="#f6e6df", top="#ffc27a", low="#f0566a", sea="#f6e6df"),
          "day": dict(ink="#3a1a2a", top="#ffb45e", low="#ea4a62", sea="#3a1a2a")}
OUT = Path(__file__).resolve().parent.parent / "assets"
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")

def headline(font, size, x, y, lead):
    f = TTFont(font); gs, cmap, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    k, d = size / f["head"].unitsPerEm, ""
    for i, line in enumerate(LINES):
        cx = x
        for ch in line:
            g = cmap[ord(ch)]; pen = SVGPathPen(gs, ntos=n)
            gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y + i * lead))); d += pen.getCommands(); cx += hm[g][0] * k
    return d

def draw(c, font):
    # reflection: a few strokes, narrower as they come closer
    waves = "".join(f'<path class="w" style="animation-delay:-{i * 1.7:.1f}s" d="M{X - w} {SEA + y}H{X + w}" stroke-width="{s}" opacity="{o}"/>'
                    for i, (y, w, s, o) in enumerate([(17, 116, 5, .9), (36, 88, 5.5, .75), (57, 96, 6, .58), (80, 58, 6.5, .42), (105, 66, 7, .28), (132, 30, 7.5, .16)]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{' '.join(LINES)}</title><desc id="d">A sun begins to set over the sea, changes its mind, and stays.</desc>
<style>
.sun{{transform:translateY(34px)}}
.w{{transform-origin:{X}px 0}}
@media (prefers-reduced-motion:no-preference){{
.sun{{animation:stay 16s ease-in-out infinite}}
.w{{animation:shimmer 7s ease-in-out infinite}}
}}
@keyframes stay{{0%,100%{{transform:translateY(10px)}}48%,56%{{transform:translateY(104px)}}}}
@keyframes shimmer{{0%,100%{{transform:scaleX(1)}}50%{{transform:scaleX(.74)}}}}
</style>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{c['top']}"/><stop offset="1" stop-color="{c['low']}"/></linearGradient>
<linearGradient id="h"><stop stop-color="{c['sea']}" stop-opacity="0"/><stop offset=".5" stop-color="{c['sea']}" stop-opacity=".55"/><stop offset="1" stop-color="{c['sea']}" stop-opacity="0"/></linearGradient>
<clipPath id="s"><path d="M0 0H{W}V{SEA}H0Z"/></clipPath></defs>
<g clip-path="url(#s)"><circle class="sun" cx="{X}" cy="{SEA - 110}" r="{R}" fill="url(#g)"/></g>
<rect x="610" y="{SEA - 1}" width="590" height="2" fill="url(#h)"/>
<g stroke="{c['low']}" stroke-linecap="round">{waves}</g>
<path fill="{c['ink']}" d="{headline(font, 108, 8, 190, 112)}"/>
</svg>"""

if __name__ == "__main__":
    for name, c in THEMES.items():
        p = OUT / f"sun-{name}.svg"
        p.write_text(draw(c, sys.argv[1]), encoding="utf-8"); print(p.name, p.stat().st_size // 1024, "KB")
