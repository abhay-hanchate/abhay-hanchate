"""Draw the three birds on the wire. Each one is a link.

    python source/wire.py assets

A peacock shows off (portfolio), two sparrows talk (LinkedIn), a pigeon carries a letter
(email). The wire runs through all three pictures, so they must sit side by side.
"""

import sys
from pathlib import Path

W, H = 300, 208
WIRE = 86
INK = {"day": ("#1f2328", "#ffffff"), "night": ("#f0f6fc", "#0d1117")}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def wire(i):
    """This picture's third of one long, slightly slack wire."""
    y = [WIRE + 9 * (1 - (x / 1.5 - 1) ** 2) for x in (i, i + 0.5, i + 1)]
    mid = 2 * y[1] - (y[0] + y[2]) / 2
    return f'<path d="M-1 {y[0]:.2f}Q150 {mid:.2f} 301 {y[2]:.2f}" fill="none" stroke="INK" stroke-width="2"/>', y[1]


def turn(body, origin, values, times, dur):
    """Rotate a part now and then, with rests in between."""
    ox, oy = origin
    n = values.count(";")
    return (f'<g>{body}<animateTransform attributeName="transform" type="rotate" dur="{dur}s" repeatCount="indefinite" '
            f'calcMode="spline" keySplines="{";".join([".4 0 .2 1"] * n)}" keyTimes="{times}" '
            f'values="{";".join(f"{v} {ox} {oy}" for v in values.split(";"))}"/></g>')


def peacock():
    train = '<path d="M-6 -30C-26 -22 -34 6 -36 40C-37 66 -33 92 -25 104C-14 96 -4 70 0 40C3 16 6 -8 8 -20Z"/>'
    eyes = "".join(
        f'<g transform="translate({x} {y})rotate({r})"><ellipse rx="4.4" ry="5.8" fill="PAPER"/><ellipse cy="1" rx="2.1" ry="2.9"/></g>'
        for x, y, r in ((-25, 90, 8), (-29, 68, 5), (-15, 72, 14), (-28, 45, 2), (-13, 48, 8), (-24, 22, -6), (-9, 25, 5)))
    tail = turn(train + eyes, (0, -20), "0;0;3.5;-2;0;0", "0;.3;.45;.6;.72;1", 9)
    body = ('<path d="M-9 -26C-6 -40 6 -44 12 -56C15 -63 13 -72 17 -78C20 -83 28 -83 31 -78L39 -74.5L30 -73'
            'C26 -68 27 -60 26 -52C24 -34 16 -16 2 -13C-7 -12 -11 -18 -9 -26Z"/>')
    crest = "".join(f'<path d="M23 -80L{x} {y}" stroke="INK" stroke-width="1.3"/><circle cx="{x}" cy="{y}" r="1.9"/>'
                    for x, y in ((12, -93), (18, -96), (24.5, -97), (31, -95)))
    legs = '<path d="M4 -14L6 0M10 -17L12 0" stroke="INK" stroke-width="2.2"/>'
    eye = '<circle cx="26" cy="-77.5" r="1.5" fill="PAPER"/>'
    return tail + legs + body + crest + eye


def sparrow(flip, dur, nods, times):
    head = ('<path d="M6 -25C5 -34 12 -39 19 -37C24 -36 26 -32 26 -29L32 -26.5L25 -24.5C23 -19 15 -14 9 -17Z"/>'
            '<circle cx="20" cy="-30.5" r="1.5" fill="PAPER"/>')
    body = ('<path d="M-32 -1L-14 -17C-9 -25 0 -29 9 -28C19 -27 23 -19 20 -12C17 -5 8 -2 0 -3C-8 -4 -13 -7 -17 -8L-29 3Z"/>'
            '<path d="M-10 -14C-4 -20 4 -20 9 -16C4 -10 -3 -9 -10 -14Z" fill="none" stroke="PAPER" stroke-width="1.4"/>'
            '<path d="M3 -4L4 1M9 -5L10 1" stroke="INK" stroke-width="1.8"/>')
    return f'<g transform="scale({flip} 1)">{body}{turn(head, (12, -20), nods, times, dur)}</g>'


def pigeon():
    head = ('<path d="M12 -40C14 -52 20 -60 29 -59C36 -58 39 -53 38 -48L45 -44.5L37 -43C35 -36 34 -30 32 -24L8 -22Z"/>'
            '<circle cx="32" cy="-51.5" r="1.7" fill="PAPER"/>')
    letter = ('<path d="M44 -44.5V-36" stroke="INK" stroke-width="1.3"/>'
              '<rect x="36" y="-36" width="27" height="18" rx="1.5" fill="PAPER" stroke="INK" stroke-width="2"/>'
              '<path d="M37 -35L49.5 -25.5L62 -35" fill="none" stroke="INK" stroke-width="1.7"/>')
    body = ('<path d="M-46 0L-24 -20C-16 -32 -2 -42 13 -42C28 -42 36 -30 32 -18C28 -7 14 -3 0 -4C-10 -5 -18 -8 -24 -10L-42 5Z"/>'
            '<path d="M-22 -17C-12 -28 4 -30 13 -23C6 -13 -8 -10 -22 -17ZM-14 -17L6 -20" fill="none" stroke="PAPER" stroke-width="1.5"/>'
            '<path d="M8 -5L9 1M15 -7L16 1" stroke="INK" stroke-width="2.2"/>')
    swing = turn(letter, (44, -44), "0;5;-4;3;0;0", "0;.1;.22;.34;.45;1", 7)
    return body + turn(head + swing, (20, -30), "0;0;-5;-5;0;0", "0;.55;.6;.75;.8;1", 11)


def picture(i, label, birds, scale, x):
    line, y = wire(i)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="INK">{line}'
            f'<g transform="translate({x} {y:.1f})scale({scale})">{birds}</g>'
            f'<text x="150" y="{H - 12}" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="600">{label}</text></svg>')


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    talk = (f'<g transform="translate(-34 0)">{sparrow(1, 5, "0;-14;0;-10;0;0", "0;.08;.16;.24;.34;1")}</g>'
            f'<g transform="translate(36 0)">{sparrow(-1, 5, "0;0;-14;0;-9;0", "0;.5;.58;.68;.78;1")}</g>')
    pictures = {
        "portfolio": picture(0, "Portfolio", peacock(), 0.78, 152),
        "linkedin": picture(1, "LinkedIn", talk, 1.15, 150),
        "email": picture(2, "Email", pigeon(), 1.08, 142),
    }
    for name, drawing in pictures.items():
        for mode, (ink, paper) in INK.items():
            (out / f"{name}-{mode}.svg").write_text(drawing.replace("INK", ink).replace("PAPER", paper), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
