"""Draws a field of dots, and a lens that finds the right one.

    pip install fonttools
    python source/lens.py path/to/Elsie-Regular.ttf

Writes assets/lens-night.svg and assets/lens-day.svg.
"""
import math, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

W, H, T, N = 1200, 420, 13.0, 78
LINES = ["Good eye.", "You found me."]
COLS, ROWS, GAP, X0, Y0 = 11, 8, 44, 718, 56
ONE = (7, 3)                           # the dot worth finding
LENS = 66
THEMES = {"night": dict(ink="#f6e6df", dot="#75646e", near="#f6e6df", top="#ffc27a", low="#f0566a"),
          "day": dict(ink="#3a1a2a", dot="#c4b2b9", near="#3a1a2a", top="#ffb45e", low="#ea4a62")}
OUT = Path(__file__).resolve().parent.parent / "assets"
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
at = lambda c, r: (X0 + c * GAP, Y0 + r * GAP)

# where the lens looks, and when: (seconds, column, row)
LOOK = [(0, *ONE), (4.2, *ONE), (5.9, 2, 1.4), (6.4, 2, 1.4), (8.1, 3.2, 5.8), (8.6, 3.2, 5.8), (10.3, 9.2, 5.2), (10.6, 9.2, 5.2), (12, *ONE), (T, *ONE)]
ease = lambda u: u * u * u * (u * (6 * u - 15) + 10)
def lens(t):
    for (a, ax, ay), (b, bx, by) in zip(LOOK, LOOK[1:]):
        if a <= t <= b:
            u = ease((t - a) / (b - a)); bow = math.sin(math.pi * u) * .5 * ((ax, ay) != (bx, by))
            return at(ax + (bx - ax) * u + bow * (by - ay) * .25, ay + (by - ay) * u - bow * (bx - ax) * .15)
def found(t):
    """1 when the lens is resting on the one, 0 once it wanders off."""
    if t < 4.0: return 1
    if t < 4.7: return 1 - ease((t - 4.0) / .7)
    if t < 11.6: return 0
    return ease(min(1, (t - 11.6) / 1.1))

def headline(font, size, x, y, lead):
    f = TTFont(font); gs, cmap, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    k, d = size / f["head"].unitsPerEm, ""
    for i, line in enumerate(LINES):
        cx = x
        for ch in line:
            g = cmap[ord(ch)]; pen = SVGPathPen(gs, ntos=n)
            gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y + i * lead))); d += pen.getCommands(); cx += hm[g][0] * k
    return d

def radius(c, r, t):
    x, y = at(c, r); lx, ly = lens(t); d = math.hypot(x - lx, y - ly)
    swell = 4.5 + 9 * math.exp(-(d / 44) ** 2)
    if (c, r) == ONE: return swell + (34 - swell) * found(t)
    return swell + ((1.6 if d < LENS else 4.5) - swell) * found(t)

def draw(c, font):
    ts = [T * i / N for i in range(N + 1)]
    def anim(attr, vals):
        if len(set(vals)) == 1: return ""
        return f'<animate attributeName="{attr}" dur="{T}s" repeatCount="indefinite" values="{";".join(vals)}"/>'
    def scene(moving):
        A = anim if moving else (lambda *_: "")
        out = ""
        for r in range(ROWS):
            for col in range(COLS):
                if (col, r) == ONE: continue
                x, y = at(col, r); v = [n(radius(col, r, t)) for t in ts]
                out += f'<circle cx="{x}" cy="{y}" r="{v[0]}">{A("r", v)}</circle>'
        x, y = at(*ONE); v = [n(radius(*ONE, t)) for t in ts]
        one = f'<circle cx="{x}" cy="{y}" r="{v[0]}" fill="{c["dot"]}">{A("r", v)}</circle>'
        one += f'<circle cx="{x}" cy="{y}" r="{v[0]}" fill="url(#g)">{A("r", v)}{A("opacity", [f"{found(t):.2f}" for t in ts])}</circle>'
        p = [lens(t) for t in ts]
        ring = (f'<circle cx="{n(p[0][0])}" cy="{n(p[0][1])}" r="{LENS}" fill="none" stroke="{c["near"]}" stroke-width="2.5">'
                f'{A("cx", [n(q[0]) for q in p])}{A("cy", [n(q[1]) for q in p])}{A("r", [n(LENS - 12 * found(t)) for t in ts])}</circle>')
        if not moving: ring = ring.replace(f'r="{LENS}"', f'r="{LENS - 12}"')
        return f'<g fill="{c["dot"]}">{out}</g>{one}{ring}'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{' '.join(LINES)}</title><desc id="d">A lens drifts across a field of dots, then finds the one that lights up.</desc>
<style>.s{{display:none}}@media (prefers-reduced-motion:reduce){{.m{{display:none}}.s{{display:inline}}}}</style>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{c['top']}"/><stop offset="1" stop-color="{c['low']}"/></linearGradient></defs>
<g class="m">{scene(True)}</g><g class="s">{scene(False)}</g>
<path fill="{c['ink']}" d="{headline(font, 96, 8, 186, 112)}"/>
</svg>"""

if __name__ == "__main__":
    for name, c in THEMES.items():
        p = OUT / f"lens-{name}.svg"
        p.write_text(draw(c, sys.argv[1]), encoding="utf-8"); print(p.name, p.stat().st_size // 1024, "KB")
