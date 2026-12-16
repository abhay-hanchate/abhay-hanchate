"""Draws a sun and a moon, flirting.

    pip install fonttools
    python source/closer.py path/to/Elsie-Regular.ttf

Writes assets/closer-night.svg and assets/closer-day.svg.
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

W, H = 1200, 420
LINES = ["Come a little", "closer."]
THEMES = {"night": dict(ink="#f6e6df", top="#ffc27a", low="#f0566a", moon="#e9dfe6", blush="#ff8fa0"),
          "day": dict(ink="#3a1a2a", top="#ffb45e", low="#ea4a62", moon="#d9cbdc", blush="#ff8ba0")}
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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{' '.join(LINES)}</title><desc id="d">A sun leans towards a moon. The moon shies away, then comes closer on its own, blushing.</desc>
<style>
.sun{{transform:translate(38px,0)}}.moon{{transform:translate(-88px,6px)}}.blush{{opacity:.9}}
@media (prefers-reduced-motion:no-preference){{
.sun,.moon,.blush{{animation:sun 14s cubic-bezier(.5,0,.2,1) infinite}}
.moon{{animation-name:moon}}.blush{{animation-name:blush}}
}}
/* leans in, waits, gets an answer, stays */
@keyframes sun{{0%,6%{{transform:translate(0,0)}}20%,44%{{transform:translate(38px,0)}}58%,80%{{transform:translate(46px,0)}}96%,100%{{transform:translate(0,0)}}}}
/* shies away, peeks, then comes closer by itself */
@keyframes moon{{0%,12%{{transform:translate(0,0)}}24%,32%{{transform:translate(26px,-12px)}}38%,42%{{transform:translate(14px,-6px)}}60%,80%{{transform:translate(-88px,6px)}}96%,100%{{transform:translate(0,0)}}}}
@keyframes blush{{0%,14%{{opacity:0}}26%,42%{{opacity:.35}}60%,82%{{opacity:.9}}98%,100%{{opacity:0}}}}
</style>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{c['top']}"/><stop offset="1" stop-color="{c['low']}"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{c['blush']}"/><stop offset="1" stop-color="{c['blush']}" stop-opacity=".1"/></linearGradient></defs>
<circle class="sun" cx="786" cy="206" r="118" fill="url(#g)"/>
<g class="moon"><circle cx="1058" cy="196" r="86" fill="{c['moon']}"/><circle class="blush" cx="1058" cy="196" r="86" fill="url(#b)"/></g>
<circle class="sun" cx="786" cy="206" r="118" fill="url(#g)" fill-opacity=".8"/>
<path fill="{c['ink']}" d="{headline(font, 104, 8, 186, 110)}"/>
</svg>"""

if __name__ == "__main__":
    for name, c in THEMES.items():
        p = OUT / f"closer-{name}.svg"
        p.write_text(draw(c, sys.argv[1]), encoding="utf-8"); print(p.name, p.stat().st_size // 1024, "KB")
