"""A snake, let loose on a year of commits.

Every day with a contribution is a dot; busier days are bigger. The snake eats
them all and gets longer, exactly like the game, except the best day of the year.

    GITHUB_TOKEN=... python source/snake.py <login>

Standard library only. Writes assets/snake-night.svg and assets/snake-day.svg.
"""
import json, math, os, sys, urllib.request
from collections import deque
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
C, MX, MY, R = 21.6, 38, 34, 9.2       # cell, margins, corner radius
THEMES = {
    "night": dict(soil="#252b34", body="#f6e6df", back="#f6e6df", eye="#0d1117", tongue="#f0566a", dot="#86707a", one="#ff8a66"),
    "day": dict(soil="#e6e0e2", body="#3a1a2a", back="#3a1a2a", eye="#ffffff", tongue="#ea4a62", dot="#b9a3ab", one="#f2643f"),
}

def fetch(login):
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount weekday}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"l": login}}).encode(),
        {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "commit-snake"})
    with urllib.request.urlopen(req, timeout=30) as r: data = json.load(r)
    if data.get("errors") or not data.get("data", {}).get("user"): sys.exit(f"GitHub said no: {data}")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {(x, d["weekday"]): d["contributionCount"] for x, w in enumerate(weeks) for d in w["contributionDays"]}

def slither(days, cols):
    """Grid route that eats everything but the one. Returns route and the index where it stops to look."""
    food = {k for k, v in days.items() if v}
    one = max(food, key=lambda k: (days[k], k), default=None)
    food.discard(one)
    total, eaten = max(len(food), 1), 0
    route = [(-3, 3), (-2, 3), (-1, 3)]
    def path(goal_fn, body):
        start = route[-1]; seen = {start: None}; dq = deque([start])
        while dq:
            p = dq.popleft()
            if p != start and goal_fn(p):
                out = []
                while p != start: out.append(p); p = seen[p]
                return out[::-1]
            for dx, dy in ((1, 0), (0, 1), (0, -1), (-1, 0)):
                q = (p[0] + dx, p[1] + dy)
                if q in seen or q == one or q in body or not (-1 <= q[0] <= cols and -1 <= q[1] <= 7): continue
                seen[q] = p; dq.append(q)
    def go(goal_fn):
        ln = int(length(eaten / total)) + 1
        p = path(goal_fn, set(route[-ln:])) or path(goal_fn, set(route[-2:-1])) or path(goal_fn, set())
        if p: route.extend(p)
        return bool(p)
    while food:
        hx, hy = route[-1]
        t = min(food, key=lambda f: (abs(f[0] - hx) + abs(f[1] - hy) + .8 * f[0], f))
        if not go(lambda p: p == t): food.discard(t); continue
        now = food & set(route); eaten += len(now); food -= now
    stop = None
    if one:
        x, y = one
        if go(lambda p: p in ((x - 1, y), (x + 1, y))) or True: stop = len(route) - 1
    go(lambda p: p[0] == cols)
    route += [(route[-1][0] + i, route[-1][1]) for i in range(1, 22)]
    return route, stop, one

def length(p): return 3 + 9 * p        # snake length in cells, p = share of the year eaten

def draw(c, days):
    cols = max(x for x, _ in days) + 1
    W, H = MX * 2 + (cols - 1) * C, MY * 2 + 6 * C
    route, stop, one = slither(days, cols)
    xy = lambda p: (MX + p[0] * C, MY + p[1] * C)
    n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") or "0"

    # rounded path, and arc length at every cell
    x0, y0 = xy(route[0]); d = f"M{n(x0)} {n(y0)}"; at = [0.0]; s = 0.0
    for i in range(1, len(route)):
        a, b = route[i - 1], route[i]; nx = route[i + 1] if i + 1 < len(route) else None
        turn = nx and (nx[0] - b[0], nx[1] - b[1]) != (b[0] - a[0], b[1] - a[1])
        prev_turn = i > 1 and (a[0] - route[i-2][0], a[1] - route[i-2][1]) != (b[0] - a[0], b[1] - a[1])
        if turn and (nx[0], nx[1]) == a: turn = False
        ux, uy = b[0] - a[0], b[1] - a[1]; bx, by = xy(b)
        s += C - (R if prev_turn else 0) - (R if turn else 0)
        if turn:
            vx, vy = nx[0] - b[0], nx[1] - b[1]
            d += f"L{n(bx - ux*R)} {n(by - uy*R)}A{R} {R} 0 0 {1 if ux*vy - uy*vx > 0 else 0} {n(bx + vx*R)} {n(by + vy*R)}"
            at.append(s + math.pi * R / 4); s += math.pi * R / 2
        else:
            if nx is None or prev_turn or i % 1 == 0: d += f"L{n(bx)} {n(by)}"
            at.append(s)
    total = s

    # timeline
    speed = C * 8.0
    t_stop = at[stop] / speed if stop else total / speed
    look = 3.2 if stop else 0
    t_end = total / speed + look; T = t_end + 2.2
    pct = lambda t: f"{t / T * 100:.3f}%"
    time_at = lambda i: at[i] / speed + (look if stop and i > stop else 0)

    first, order = {}, 0
    for i, p in enumerate(route): first.setdefault(p, i)
    css, plants = [], ""
    top = sorted(v for v in days.values() if v)
    def size(v): return .5 + .5 * (top.index(v) / max(len(top) - 1, 1)) if v else 0
    soil = "".join(f"M{n(xy(p)[0])} {n(xy(p)[1])}h0" for p in sorted(days))
    for p, v in sorted(days.items()):
        if not v or p == one: continue
        x, y = xy(p); k = size(v); t = time_at(first[p]) - .05
        order += 1
        css.append(f"@keyframes e{order}{{0%,{pct(t - .06)}{{transform:scale(1)}}{pct(t + .07)},{pct(t_end + .1 + p[0] / cols * 1.1)}{{transform:scale(0)}}{pct(t_end + .9 + p[0] / cols * 1.2)},to{{transform:scale(1)}}}}")
        plants += f'<g transform="translate({n(x)} {n(y)}) scale({k:.2f})"><circle r="7.6" class="a" style="animation-name:e{order}"/></g>'

    # body: one route, several dashes. Head end lines up, tails are cut shorter as they get fatter.
    L0, L1 = length(0) * C, length(1) * C
    grow = lambda t: L0 + (L1 - L0) * min(t / max(t_stop, .01), 1)
    marks = [(0, 0.0), (t_stop, at[stop] if stop else total)]
    if stop: marks += [(t_stop + look, at[stop]), (t_end, total)]
    marks.append((T, total))
    layers = [(3 + i * 1.22, i * .34, "body") for i in range(8)]
    body = ""
    for i, (w, cut, col) in enumerate(layers):
        kf = ""
        for t, h in marks:
            L = grow(t) - cut * C
            kf += f"{pct(t)}{{stroke-dasharray:{n(L)} {n(total * 2)};stroke-dashoffset:{n(L - h)}}}"
        css.append(f"@keyframes b{i}{{{kf}}}")
        body += f'<path class="m" style="animation-name:b{i}" d="{d}" stroke="{c[col]}" stroke-width="{w}"/>'
    css.append("@keyframes h{" + "".join(f"{pct(t)}{{offset-distance:{h / total * 100:.3f}%}}" for t, h in marks) + "}")
    flick = "".join(f"{pct(t_stop + o)}{{transform:scaleX(0)}}{pct(t_stop + o + .12)},{pct(t_stop + o + .3)}{{transform:scaleX(1)}}{pct(t_stop + o + .42)}{{transform:scaleX(0)}}" for o in (.9, 1.5)) if stop else ""
    css.append(f"@keyframes tongue{{0%{{transform:scaleX(0)}}{flick}to{{transform:scaleX(0)}}}}")
    if stop:
        # it turns to face it
        hx, hy = route[stop]; px, py = route[stop - 1]
        qx, qy = route[stop + 1]
        ax, ay, zx, zy = hx - px, hy - py, qx - hx, qy - hy
        have = math.atan2(ay + zy, ax + zx) if (ax + zx, ay + zy) != (0, 0) else math.atan2(ay, ax); want = math.atan2(one[1] - hy, one[0] - hx)
        turn = math.degrees((want - have + math.pi) % math.tau - math.pi)
        css.append(f"@keyframes face{{0%,{pct(t_stop)}{{transform:rotate(0)}}{pct(t_stop + .5)},{pct(t_stop + look - .5)}{{transform:rotate({turn:.0f}deg)}}{pct(t_stop + look)},to{{transform:rotate(0)}}}}")
        css.append(f"@keyframes one{{0%,{pct(t_stop + 1)}{{transform:scale(1.12)}}{pct(t_stop + 1.6)},{pct(t_stop + 2.6)}{{transform:scale(1.4)}}{pct(t_stop + 3.4)},to{{transform:scale(1.12)}}}}")

    special = ""
    if one:
        x, y = xy(one)
        special = f'<g transform="translate({n(x)} {n(y)})"><circle class="one" r="8.4" fill="{c["one"]}"/></g>'
    nl = "\n"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(W)} {n(H)}" role="img" aria-labelledby="t">
<title id="t">A snake eats its way through a year of commits and leaves the best day for you.</title>
<style>
.snake{{display:none}}
.m{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.one{{transform:scale(1.12)}}
@media (prefers-reduced-motion:no-preference){{
.snake{{display:inline}}
.a,.m,.head,.face,.tongue,.one{{animation:{T:.2f}s linear infinite}}
.head{{animation-name:h;offset-path:path("{d}");offset-rotate:auto}}
.tongue{{animation-name:tongue}}.face{{animation-name:face;animation-timing-function:ease-in-out}}.one{{animation-name:one;animation-timing-function:ease-in-out}}
}}
{nl.join(css)}</style>
<path d="{soil}" stroke="{c['soil']}" stroke-width="3.4" stroke-linecap="round"/>
<g fill="{c['dot']}">{plants}</g>{special}
<g class="snake">{body}<g class="head"><g class="face"><path class="tongue" d="M9 0H15L18 -2.4M15 0L18 2.4" fill="none" stroke="{c['tongue']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
<path fill="{c['body']}" d="M-8 -5.7C-3 -8.6 4 -8.4 8.4 -4.6C11 -2.2 11 2.2 8.4 4.6C4 8.4 -3 8.6 -8 5.7Z"/><circle cx="3.2" cy="-4.3" r="1.8" fill="{c['eye']}"/><circle cx="3.2" cy="4.3" r="1.8" fill="{c['eye']}"/></g></g></g>
</svg>"""

if __name__ == "__main__":
    days = fetch(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    for name, c in THEMES.items():
        p = OUT / f"snake-{name}.svg"
        p.write_text(draw(c, days), encoding="utf-8")
        print(p.name, p.stat().st_size // 1024, "KB")
