"""Draw a tree whose leaves are birds, one for every contribution in the past year.

    python source/tree.py 1334 out

Writes tree-day.svg and tree-night.svg. Standard library only.
"""

import math
import random
import sys
from pathlib import Path

W, H = 1000, 470
GROUND = 432
TRUNK_X = 640
LOOP = 30.0           # seconds
STARTLE = 3.2         # the first bird leaves
RETURN = 19.5         # the first bird lands again
FRAME = 0.65          # seconds between key frames
SQUADS = 8
MAX_BIRDS = 2000      # above this, one bird stands for several contributions

INK = {"day": "#1f2328", "night": "#f0f6fc"}


def flock_size(contributions):
    """How many birds to draw, and how many contributions each one stands for."""
    each = max(1, math.ceil(contributions / MAX_BIRDS))
    return math.ceil(contributions / each), each


# ---------------------------------------------------------------- the tree

def grow(rng):
    """Return tapered limbs as (x0, y0, cx, cy, x1, y1, w0, w1, depth)."""
    limbs = []

    def branch(x, y, angle, length, width, depth):
        bend = rng.uniform(-0.22, 0.22)
        cx = x + math.cos(angle + bend) * length * 0.55
        cy = y + math.sin(angle + bend) * length * 0.55
        x1 = x + math.cos(angle) * length
        y1 = y + math.sin(angle) * length
        tip = width * (0.70 if depth else 0.74)
        limbs.append((x, y, cx, cy, x1, y1, width, tip, depth))
        if depth == 7:
            return
        forks = 3 if depth in (0, 1, 3) else 2
        spread = 1.35 if depth == 0 else 0.95
        for i in range(forks):
            turn = (i / (forks - 1) - 0.5) * spread + rng.uniform(-0.16, 0.16)
            a = angle + turn
            # Limbs reach sideways, then lift a little toward the light.
            a += 0.10 * math.sin(-math.pi / 2 - a)
            if math.sin(a) > 0.30:
                a = angle - turn * 0.4
            branch(x1, y1, a, length * rng.uniform(0.70, 0.86),
                   tip * rng.uniform(0.62, 0.80), depth + 1)

    branch(TRUNK_X, GROUND, -math.pi / 2 - 0.05, 98, 19, 0)
    return limbs


def limb_path(limb):
    x0, y0, cx, cy, x1, y1, w0, w1, depth = limb
    a0 = math.atan2(cy - y0, cx - x0) + math.pi / 2
    a1 = math.atan2(y1 - cy, x1 - cx) + math.pi / 2
    flare = 1.5 if depth == 0 else 1.0
    c0, s0 = math.cos(a0) * w0 / 2 * flare, math.sin(a0) * w0 / 2 * flare
    c1, s1 = math.cos(a1) * w1 / 2, math.sin(a1) * w1 / 2
    mx, my = (c0 / flare + c1) / 2, (s0 / flare + s1) / 2
    return (f"M{x0 + c0:.1f} {y0 + s0:.1f}Q{cx + mx:.1f} {cy + my:.1f} {x1 + c1:.1f} {y1 + s1:.1f}"
            f"L{x1 - c1:.1f} {y1 - s1:.1f}Q{cx - mx:.1f} {cy - my:.1f} {x0 - c0:.1f} {y0 - s0:.1f}Z")


def perches(limbs, n, rng):
    """Spread n perches over the thin branches, each as far from the others as we can."""
    twigs = [l for l in limbs if l[8] >= 4]
    weights = [math.hypot(l[4] - l[0], l[5] - l[1]) for l in twigs]
    spots, grid, cell = [], {}, 8.0

    def nearest(x, y):
        gx, gy, best = int(x // cell), int(y // cell), 99.0
        for i in range(gx - 1, gx + 2):
            for j in range(gy - 1, gy + 2):
                for px, py in grid.get((i, j), ()):
                    best = min(best, math.hypot(px - x, py - y))
        return best

    for _ in range(n):
        best = None
        for l in rng.choices(twigs, weights, k=14):
            t = rng.random()
            x = (1 - t) ** 2 * l[0] + 2 * t * (1 - t) * l[2] + t * t * l[4] + rng.gauss(0, 2.2)
            y = (1 - t) ** 2 * l[1] + 2 * t * (1 - t) * l[3] + t * t * l[5] + rng.gauss(0, 2.2)
            d = nearest(x, y)
            if best is None or d > best[0]:
                best = (d, x, y, math.atan2(l[5] - l[1], l[4] - l[0]))
        _, x, y, a = best
        grid.setdefault((int(x // cell), int(y // cell)), []).append((x, y))
        spots.append((x, y, a + rng.uniform(-0.7, 0.7)))
    return spots


# --------------------------------------------------------------- the flock

def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def flock(t, u, v, w):
    """Where the bird at (u, v, w) inside the flock is at time t.

    The flock is a thin curved sheet following a leader. Birds further back copy the
    leader later, so every turn travels through the flock as a wave, and the sheet
    looks dark wherever it folds over itself.
    """
    s = t - STARTLE - 0.95 * (u + 1)
    cx = 375 - 200 * math.sin(0.50 * s - 0.60) + 50 * math.sin(1.13 * s)
    cy = 190 + 60 * math.sin(0.83 * s + 0.6) + 20 * math.sin(1.71 * s)
    breathe = 1 + 0.32 * math.sin(0.74 * s + 1.0)
    x = u * 150 * breathe
    y = v * 88 * (1.25 - 0.45 * breathe) + 34 * math.sin(2.1 * u + 1.15 * s)
    z = w * 34 + 60 * math.sin(2.6 * v + 0.9 * s) + 30 * u * v
    yaw, roll = 0.62 * s + 0.7 * u, 0.55 * math.sin(0.66 * s) + 0.5 * v
    x, z = x * math.cos(yaw) - z * math.sin(yaw), x * math.sin(yaw) + z * math.cos(yaw)
    x, y = x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll)
    k = 1 + z / 520
    return cx + x * k, cy + y * k * 0.92


class Bird:
    """One bird: its perch, its place in the flock, and when it leaves and returns."""

    def __init__(self, spot, rng, size):
        self.px, self.py, self.angle = spot
        self.size = size
        while True:
            u, v, w = (rng.gauss(0, 0.48) for _ in range(3))
            if u * u + v * v + w * w < 1.25:
                break
        self.seat = u, v, w
        # A noise at the foot of the tree, right side. The alarm spreads from there.
        alarm = math.hypot(self.px - (TRUNK_X + 190), self.py - 330) / 330
        self.off = STARTLE + alarm * 0.9 + rng.uniform(0, 0.22)
        self.on = RETURN + rng.betavariate(1.7, 2.2) * 6.0 + 0.5 * (u + 1)
        self.rise, self.settle = rng.uniform(1.9, 2.7), rng.uniform(2.8, 3.8)
        self.stays = False

    def at(self, t):
        if self.stays or not self.off < t < self.on:
            return self.px, self.py
        k = smooth((t - self.off) / self.rise) * smooth((self.on - t) / self.settle)
        fx, fy = flock(t, *self.seat)
        x, y = self.px + (fx - self.px) * k, self.py + (fy - self.py) * k
        return min(W - 6, max(6, x)), min(GROUND - 8, max(6, y))

    def outline(self, t):
        """Nose, wing, tail, wing: a bird from below with its wings swept back."""
        x, y = self.at(t)
        (x0, y0), (x1, y1) = self.at(t - 0.08), self.at(t + 0.08)
        # Heading follows the flight, and eases back to the perch as the bird stops.
        h = math.atan2((y1 - y0) / 0.16 + math.sin(self.angle) * 14, (x1 - x0) / 0.16 + math.cos(self.angle) * 14)
        c, s = math.cos(h) * self.size, math.sin(h) * self.size
        points = [(x + a * c - b * s, y + a * s + b * c) for a, b in ((3.8, 0), (-2.6, 3.1), (-1.1, 0), (-2.6, -3.1))]
        points = [(round(a, 1), round(b, 1)) for a, b in points]
        steps = [q - p for one, two in zip(points, points[1:]) for p, q in zip(one, two)]
        return "M" + numbers(points[0]) + "l" + numbers(steps) + "z"


def numbers(values):
    """Write numbers as briefly as SVG allows."""
    out = ""
    for value in values:
        s = f"{round(value, 1) + 0.0:g}"
        s = "-" + s[2:] if s.startswith("-0.") else s[1:] if s.startswith("0.") else s
        out += s if not out or s[0] == "-" else " " + s
    return out


def draw(contributions):
    n, _ = flock_size(contributions)
    rng = random.Random(1995)
    limbs = grow(rng)
    birds = [Bird(spot, rng, (0.85, 1.0, 1.2)[i % 3]) for i, spot in enumerate(perches(limbs, n, rng))]
    if birds:
        # The one that never leaves: whoever sits closest to the middle of the crown.
        min(birds, key=lambda b: math.hypot(b.px - TRUNK_X + 60, b.py - 250)).stays = True

    # Birds are drawn a squad at a time, each squad as one path that changes shape. That
    # is far lighter than moving every bird by itself, and keeps phones smooth. Squads take
    # their key frames at different moments, so the joins between frames never line up.
    flying = []
    count = math.ceil((RETURN + 8 - STARTLE) / FRAME) + 2
    for g in range(SQUADS):
        squad = birds[g::SQUADS]
        times = [0] + [STARTLE + FRAME * (g / SQUADS - 1 + i) for i in range(count)] + [LOOP]
        frames = ["".join(b.outline(t) for b in squad) for t in times]
        keys = ";".join(f"{t / LOOP:.4g}" for t in times)
        flying.append(f'<path d="{frames[0]}"><animate attributeName="d" dur="{LOOP:g}s" repeatCount="indefinite" '
                      f'keyTimes="{keys}" values="{";".join(frames)}"/></path>')
    still = f'<path d="{"".join(b.outline(0) for b in birds)}"/>'
    return "".join(limb_path(l) for l in limbs), "".join(flying), still


def svg(parts, ink):
    wood, flying, still = parts
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="{ink}">'
        "<style>.still{display:none}@media(prefers-reduced-motion:reduce){.still{display:inline}.fly{display:none}}</style>"
        f'<path d="{wood}"/>'
        f'<path d="M40 {GROUND}Q{TRUNK_X - 200} {GROUND - 3} {TRUNK_X} {GROUND - 2}T{W - 40} {GROUND}'
        f'Q{TRUNK_X + 120} {GROUND + 1.5} {TRUNK_X} {GROUND + 1}T40 {GROUND}Z"/>'
        f'<g class="fly">{flying}</g><g class="still">{still}</g></svg>')


def main(contributions, out):
    out.mkdir(parents=True, exist_ok=True)
    parts = draw(contributions)
    for name, ink in INK.items():
        (out / f"tree-{name}.svg").write_text(svg(parts, ink), encoding="utf-8")


if __name__ == "__main__":
    main(int(sys.argv[1]), Path(sys.argv[2]))
