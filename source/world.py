"""Draws a small world, and the dot that fell for it.

    pip install fonttools
    python source/world.py path/to/Elsie-Regular.ttf

Writes assets/world-night.svg and assets/world-day.svg.
"""
import math, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

W, H = 1200, 430
LINES = ["The love that moves", "the sun and the", "other stars."]          # Dante, Paradiso, XXXIII
X, Y, R = 918, 215, 124                # the world
A, B, TILT = 222, 62, -18              # the orbit
FALL, LAP, SPIN = 3.2, 7, 18           # seconds
THEMES = {"night": dict(ink="#f6e6df", top="#ffc27a", low="#f0566a", line="#fff3e6", dot="#f6e6df", ring="#86707a"),
          "day": dict(ink="#3a1a2a", top="#ffb45e", low="#ea4a62", line="#fff3e6", dot="#3a1a2a", ring="#b9a3ab")}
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
    # falls in from above, then goes round: near side first, far side second
    p = [(250, -340), (268, -170), (A, -90), (A, 0)]
    bez = lambda t: [sum(k * q[i] for k, q in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), p)) for i in (0, 1)]
    ell = lambda t: (A * math.cos(math.tau * t), B * math.sin(math.tau * t))
    size = lambda f: sum(math.dist(f(i / 2000), f((i + 1) / 2000)) for i in range(2000))
    caught = size(bez) / (size(bez) + size(ell)) * 100
    route = f"M250 -340C268 -170 {A} -90 {A} 0A{A} {B} 0 0 1 {-A} 0A{A} {B} 0 0 1 {A} 0"
    def dots(cls):
        return "".join(f'<circle class="d {cls}" style="--t:{i * .075:.3f}s" r="{n(11 - i * 1.15)}" opacity="{1 if i == 0 else .42 - i * .05:.2f}"/>' for i in range(7, -1, -1))
    meridians = "".join(f'<path class="mer" style="animation-delay:-{i * SPIN / 12:.2f}s;transform:scaleX({math.cos(math.pi * (i + .5) / 6):.2f})" d="M0 {-R}A{R} {R} 0 0 1 0 {R}"/>' for i in range(6))
    parallels = "".join(f'<path d="M{n(-math.sqrt(R*R - h*h))} {h}Q0 {n(h + 26 * math.sqrt(1 - (h/R)**2) * 1.6)} {n(math.sqrt(R*R - h*h))} {h}"/>' for h in (-74, -22, 34, 84))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{' '.join(LINES)}</title><desc id="d">A small world turns. A dot falls past, is caught in its orbit, and never leaves.</desc>
<style>
.d{{offset-path:path("{route}");offset-rotate:0deg;offset-distance:{caught + (100 - caught) * .2:.2f}%}}
.mer{{vector-effect:non-scaling-stroke}}
@media (prefers-reduced-motion:no-preference){{
.d{{offset-distance:0%;animation:fall {FALL}s cubic-bezier(.3,.1,.7,.75) var(--t) both,orbit {LAP}s linear calc({FALL}s + var(--t)) infinite}}
.near{{animation:fall {FALL}s cubic-bezier(.3,.1,.7,.75) var(--t) both,orbit {LAP}s linear calc({FALL}s + var(--t)) infinite,side {LAP}s step-end calc({FALL}s + var(--t)) infinite}}
.mer{{animation:turn {SPIN / 2}s cubic-bezier(.364,0,.636,1) infinite}}
}}
@keyframes fall{{from{{offset-distance:0%}}to{{offset-distance:{caught:.3f}%}}}}
@keyframes orbit{{from{{offset-distance:{caught:.3f}%}}to{{offset-distance:100%}}}}
@keyframes side{{0%{{visibility:visible}}50%,100%{{visibility:hidden}}}}
@keyframes turn{{from{{transform:scaleX(-1)}}to{{transform:scaleX(1)}}}}
</style>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{c['top']}"/><stop offset="1" stop-color="{c['low']}"/></linearGradient></defs>
<g transform="translate({X} {Y})">
<g transform="rotate({TILT})"><path d="M{-A} 0A{A} {B} 0 0 1 {A} 0" fill="none" stroke="{c['ring']}" stroke-width="2" opacity=".5"/><g fill="{c['dot']}">{dots("far")}</g></g>
<circle r="{R}" fill="url(#g)"/>
<g transform="rotate({TILT})" fill="none" stroke="{c['line']}" stroke-width="2" opacity=".5">{parallels}{meridians}</g>
<g transform="rotate({TILT})"><path d="M{A} 0A{A} {B} 0 0 1 {-A} 0" fill="none" stroke="{c['ring']}" stroke-width="2" opacity=".5"/><g fill="{c['dot']}">{dots("near")}</g></g>
</g>
<path fill="{c['ink']}" d="{headline(font, 72, 8, 150, 90)}"/>
</svg>"""

if __name__ == "__main__":
    for name, c in THEMES.items():
        p = OUT / f"world-{name}.svg"
        p.write_text(draw(c, sys.argv[1]), encoding="utf-8"); print(p.name, p.stat().st_size // 1024, "KB")
