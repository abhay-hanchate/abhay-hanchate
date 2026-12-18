"""Draws the dart scene: he aims for her heart, hits his own desk twice, and she leaves.

    python source/darts.py

Writes assets/darts-night.svg and assets/darts-day.svg.
"""
from pathlib import Path

W, H, T = 1200, 400, 15.0
OUT = Path(__file__).resolve().parent.parent / "assets"
THEMES = {"night": dict(ink="#f6e6df", soft="#86707a", heart="#f0566a", can="#262b33", band="#4ad66d", screen="#2a3442", glow="#7fb2ff", cloud="#6b7684", rain="#7fb2ff"),
          "day": dict(ink="#3a1a2a", soft="#b9a3ab", heart="#ea4a62", can="#2a2f38", band="#2fbf57", screen="#dfe8f5", glow="#4c8ee8", cloud="#9aa5b3", rain="#4c8ee8")}

SHOULDER, HAND = (200, 208), (246, 194)
SHOT_CAN = f"M{HAND[0]} {HAND[1]}C470 40 820 30 950 104C1000 140 860 236 742 268"     # sails past her heart, comes back
SHOT_LAPTOP = f"M{HAND[0]} {HAND[1]}C500 80 760 90 880 160C930 190 760 236 652 262"

def kf(name, frames):
    return f"@keyframes {name}{{" + "".join(f"{t / T * 100:.2f}%{{{v}}}" for t, v in frames) + "}"
def rot(name, frames): return kf(name, [(t, f"transform:rotate({a}deg)") for t, a in frames])

# the story, in seconds
THROW1, HIT1 = 1.45, 3.0
THROW2, HIT2 = 5.45, 7.0
LEAVE, GONE = 8.6, 11.2
RAIN = 10.0
FADE = 13.9

def draw(c):
    css = [
        kf("scene", [(0, "opacity:0"), (.4, "opacity:1"), (FADE, "opacity:1"), (T, "opacity:0")]),
        # his whole body leans into each throw
        rot("lean", [(0, 0), (.6, 0), (1.3, -5), (1.5, 6), (2.1, 0), (4.6, 0), (5.3, -5), (5.5, 6), (6.1, 0), (9.7, 0), (10.4, 5), (FADE, 5), (T, 5)]),
        rot("arm", [(0, 0), (.6, 0), (1.3, -80), (1.5, 30), (2.1, 0), (4.6, 0), (5.3, -80), (5.5, 30), (6.1, 0),
                    (7.3, 0), (7.8, -86), (9.4, -86), (10.2, 92), (10.5, 84), (FADE, 88), (T, 88)]),   # then it just hangs
        rot("head", [(0, 0), (3.2, 0), (3.6, 10), (4.4, 10), (4.7, 0), (7.2, 0), (7.6, -12), (9.4, -12), (9.9, 14), (FADE, 14), (T, 14)]),
        # the darts: hidden in his hand, fly, then stay stuck
        kf("d1", [(0, "offset-distance:0%;opacity:0"), (THROW1 - .05, "offset-distance:0%;opacity:0"), (THROW1, "offset-distance:0%;opacity:1"), (HIT1, "offset-distance:100%;opacity:1"), (T, "offset-distance:100%;opacity:1")]),
        kf("d2", [(0, "offset-distance:0%;opacity:0"), (THROW2 - .05, "offset-distance:0%;opacity:0"), (THROW2, "offset-distance:0%;opacity:1"), (HIT2, "offset-distance:100%;opacity:1"), (T, "offset-distance:100%;opacity:1")]),
        rot("q1", [(0, 0), (HIT1, 0), (HIT1 + .08, 9), (HIT1 + .16, -7), (HIT1 + .24, 5), (HIT1 + .32, -3), (HIT1 + .4, 0), (T, 0)]),
        rot("q2", [(0, 0), (HIT2, 0), (HIT2 + .08, 9), (HIT2 + .16, -7), (HIT2 + .24, 5), (HIT2 + .32, -3), (HIT2 + .4, 0), (T, 0)]),
        rot("can", [(0, 0), (HIT1, 0), (HIT1 + .15, 8), (HIT1 + .3, -5), (HIT1 + .45, 3), (HIT1 + .6, 0), (T, 0)]),
        kf("spill", [(0, "transform:scaleX(0)"), (HIT1 + .4, "transform:scaleX(0)"), (HIT1 + 1.4, "transform:scaleX(1)"), (T, "transform:scaleX(1)")]),
        kf("crack", [(0, "opacity:0"), (HIT2, "opacity:0"), (HIT2 + .04, "opacity:1"), (T, "opacity:1")]),
        kf("dim", [(0, "opacity:1"), (HIT2, "opacity:1"), (HIT2 + .1, "opacity:.25"), (HIT2 + .2, "opacity:.8"), (HIT2 + .3, "opacity:.15"), (T, "opacity:.15")]),
        kf("shake", [(0, "transform:translate(0,0)"), (HIT2, "transform:translate(0,0)"), (HIT2 + .08, "transform:translate(3px,-1px)"),
                     (HIT2 + .16, "transform:translate(-3px,1px)"), (HIT2 + .24, "transform:translate(2px,0)"), (HIT2 + .32, "transform:translate(0,0)"), (T, "transform:translate(0,0)")]),
        # she watches, then walks off with her heart
        kf("walk", [(0, "transform:translateX(0)"), (LEAVE, "transform:translateX(0)"), (GONE, "transform:translateX(300px)"), (T, "transform:translateX(300px)")]),
        kf("bob", [(0, "transform:translateY(0)"), (LEAVE, "transform:translateY(0)")] + [(LEAVE + (i + 1) * (GONE - LEAVE) / 8, f"transform:translateY({-4 if i % 2 == 0 else 0}px)") for i in range(8)] + [(T, "transform:translateY(0)")]),
        rot("legA", [(0, 0), (LEAVE, 0)] + [(LEAVE + (i + 1) * (GONE - LEAVE) / 8, 14 if i % 2 == 0 else -14) for i in range(8)] + [(GONE + .2, 0), (T, 0)]),
        rot("legB", [(0, 0), (LEAVE, 0)] + [(LEAVE + (i + 1) * (GONE - LEAVE) / 8, -14 if i % 2 == 0 else 14) for i in range(8)] + [(GONE + .2, 0), (T, 0)]),
        kf("float", [(0, "transform:translateY(0)"), (1.6, "transform:translateY(-6px)"), (3.2, "transform:translateY(0)"), (4.8, "transform:translateY(-6px)"),
                     (6.4, "transform:translateY(0)"), (8, "transform:translateY(-6px)"), (9.6, "transform:translateY(0)"), (11.2, "transform:translateY(-6px)"), (T, "transform:translateY(0)")]),
        # and the weather turns
        kf("cloud", [(0, "opacity:0;transform:translateY(-14px)"), (RAIN, "opacity:0;transform:translateY(-14px)"), (RAIN + .8, "opacity:1;transform:translateY(0)"), (T, "opacity:1;transform:translateY(0)")]),
        kf("drop", [(0, "transform:translateY(0);opacity:0"), (12, "transform:translateY(0);opacity:1"), (88, "opacity:1"), (100, "transform:translateY(28px);opacity:0")]).replace(f"{12 / T * 100:.2f}%", "12%").replace(f"{88 / T * 100:.2f}%", "88%").replace(f"{100 / T * 100:.2f}%", "100%"),
    ]
    dart = (f'<path d="M-26 0H8" stroke="{c["ink"]}" stroke-width="3" stroke-linecap="round"/><path d="M8 -4L18 0L8 4Z" fill="{c["ink"]}"/>'
            f'<path d="M-26 0L-34 -8M-26 0L-34 8M-20 0L-28 -8M-20 0L-28 8" stroke="{c["heart"]}" stroke-width="3" stroke-linecap="round"/>')
    heart = "M0 6C-14 -4 -16 -14 -9 -19C-5 -22 -1 -20 0 -16C1 -20 5 -22 9 -19C16 -14 14 -4 0 6Z"
    drops = "".join(f'<path class="drop" style="animation-delay:-{d}s" d="M{x} 104v8" stroke="{c["rain"]}" stroke-width="3" stroke-linecap="round"/>'
                    for x, d in ((182, 0), (198, .35), (214, .15), (230, .5), (190, .6), (222, .25)))
    a = f"{T}s infinite"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">A stick figure throws darts at the heart above a girl. The first hits his energy drink, the second cracks his laptop. She walks away with her heart, and a little rain cloud settles over him.</title>
<style>
.l{{fill:none;stroke:{c['ink']};stroke-width:4;stroke-linecap:round;stroke-linejoin:round}}
.me{{transform-origin:200px 356px}}.arm{{transform-origin:{SHOULDER[0]}px {SHOULDER[1]}px}}.head{{transform-origin:200px 192px}}
.can{{transform-origin:738px 299px}}.spill{{transform-origin:750px 300px}}
.legA{{transform-origin:996px 296px}}.legB{{transform-origin:1024px 296px}}
.q{{transform-origin:0 0}}
.d1{{offset-path:path("{SHOT_CAN}");offset-rotate:auto;offset-distance:100%}}
.d2{{offset-path:path("{SHOT_LAPTOP}");offset-rotate:auto;offset-distance:100%}}
.cloud{{opacity:1}}.crack{{opacity:1}}.screen{{opacity:.15}}
.drop{{animation:drop .9s linear infinite}}
@media (prefers-reduced-motion:reduce){{.drop{{animation:none}}}}
@media (prefers-reduced-motion:no-preference){{
.scene{{animation:scene {a} linear}}
.me{{animation:lean {a} ease-in-out}}.arm{{animation:arm {a} ease-in-out}}.head{{animation:head {a} ease-in-out}}
.d1{{animation:d1 {a} cubic-bezier(.35,.15,.6,1)}}.d2{{animation:d2 {a} cubic-bezier(.35,.15,.6,1)}}
.q1{{animation:q1 {a} linear}}.q2{{animation:q2 {a} linear}}
.can{{animation:can {a} ease-in-out}}.spill{{animation:spill {a} ease-out}}
.crack{{animation:crack {a} linear}}.screen{{animation:dim {a} linear}}.laptop{{animation:shake {a} linear}}
.girl{{animation:walk {a} linear}}.step{{animation:bob {a} linear}}.legA{{animation:legA {a} linear}}.legB{{animation:legB {a} linear}}
.heart{{animation:float {a} ease-in-out}}.cloud{{animation:cloud {a} ease-out}}
}}
{chr(10).join(css)}
</style>
<path d="M40 358H1160" stroke="{c['soft']}" stroke-width="2" stroke-linecap="round"/>
<g class="scene">

<g class="me">
  <g class="cloud"><path d="M166 96C154 96 150 80 162 76C162 62 182 58 188 68C196 54 220 58 220 74C234 72 240 90 228 96Z" fill="{c['cloud']}"/>{drops}</g>
  <g class="head"><circle class="l" cx="200" cy="170" r="21"/></g>
  <path class="l" d="M200 191V280M200 280L176 356M200 280L224 356M200 208L174 254"/>
  <g class="arm"><path class="l" d="M{SHOULDER[0]} {SHOULDER[1]}L{HAND[0]} {HAND[1]}"/></g>
</g>

<path class="l" d="M560 300H800M576 300V358M784 300V358"/>
<g class="laptop">
  <path d="M598 298H700L708 300H590Z" fill="{c['ink']}"/>
  <path d="M606 296L614 236H694L700 296Z" fill="{c['screen']}" stroke="{c['ink']}" stroke-width="4" stroke-linejoin="round"/>
  <path class="screen" d="M612 290L619 242H689L694 290Z" fill="{c['glow']}" opacity=".35"/>
  <path class="crack" d="M652 262L634 248L626 252M652 262L670 244L684 246M652 262L660 286M652 262L628 278L620 290M652 262L676 274" fill="none" stroke="{c['ink']}" stroke-width="2" stroke-linecap="round"/>
</g>
<path class="spill" d="M748 300C770 304 800 300 814 302C800 306 772 306 748 304Z" fill="{c['band']}"/>
<g class="can"><rect x="727" y="242" width="22" height="57" rx="4" fill="{c['can']}" stroke="{c['ink']}" stroke-width="3"/><path d="M730 262H746M730 268H746" stroke="{c['band']}" stroke-width="3"/><path d="M732 246H744" stroke="{c['soft']}" stroke-width="2"/></g>

<g class="girl"><g class="step">
  <g class="heart"><path d="{heart}" transform="translate(1010 104) scale(1.4)" fill="{c['heart']}"/></g>
  <circle class="l" cx="1010" cy="170" r="20"/>
  <path class="l" d="M990 168C986 194 984 208 978 222M1030 168C1034 194 1036 208 1042 222M992 160C998 146 1022 146 1028 160"/>
  <path class="l" d="M1010 190V214M1010 214L982 296H1038L1010 214M1010 214L986 258M1010 214L1034 258"/>
  <path class="l legA" d="M996 296L992 356"/><path class="l legB" d="M1024 296L1028 356"/>
</g></g>

<g class="d1"><g class="q q1">{dart}</g></g><g class="d2"><g class="q q2">{dart}</g></g>
</g>
</svg>"""

if __name__ == "__main__":
    for name, c in THEMES.items():
        p = OUT / f"darts-{name}.svg"
        p.write_text(draw(c), encoding="utf-8"); print(p.name, p.stat().st_size // 1024, "KB")
