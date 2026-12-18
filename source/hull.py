"""Carves a sculpture from two silhouettes: an A from the front, a heart from the side.

This is a visual hull, the way computer vision rebuilds a 3D shape from the
outlines it sees. Every block is kept only if both views agree it belongs.

    pip install pillow
    python source/hull.py

Prints an ASCII STL to stdout, ready for a ```stl block.
"""
import math, sys
from PIL import Image, ImageDraw

N = 40

def letter():
    """A plain, even-weight A, so no stroke is thinner than a block."""
    im = Image.new("L", (400, 400)); d = ImageDraw.Draw(im)
    d.polygon([(158, 20), (242, 20), (380, 380), (294, 380), (200, 104), (106, 380), (20, 380)], fill=255)
    d.polygon([(118, 236), (282, 236), (306, 304), (94, 304)], fill=255)
    return fit(im)

def heart():
    big = 400; im = Image.new("L", (big, big)); d = ImageDraw.Draw(im)
    pts = [(200 + 11.5 * 16 * math.sin(t) ** 3, 190 - 11.5 * (13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)))
           for t in (i * math.tau / 400 for i in range(400))]
    d.polygon(pts, fill=255)
    return fit(im)

def fit(im):
    """Crop to the shape, then stretch to fill the grid so both views share a height."""
    im = im.crop(im.getbbox()).resize((N, N), Image.LANCZOS)
    return [[im.getpixel((x, N - 1 - y)) > 110 for x in range(N)] for y in range(N)]   # [y][x], y up

def carve():
    front, side = letter(), heart()
    return {(x, y, z) for x in range(N) for y in range(N) for z in range(N) if front[y][x] and side[y][z]}

def stl(cells):
    """Greedy-merge each exposed face into rectangles, two triangles each."""
    out = ["solid hull"]
    for axis in range(3):
        for sign in (1, -1):
            u, v = [a for a in range(3) if a != axis]
            normal = [0, 0, 0]; normal[axis] = sign
            for layer in range(N):
                mask = {}
                for c in cells:
                    if c[axis] != layer: continue
                    nb = list(c); nb[axis] += sign
                    if tuple(nb) not in cells: mask[(c[u], c[v])] = True
                while mask:
                    a0, b0 = min(mask)
                    a1 = a0
                    while (a1 + 1, b0) in mask: a1 += 1
                    b1 = b0
                    while all((a, b1 + 1) in mask for a in range(a0, a1 + 1)): b1 += 1
                    for a in range(a0, a1 + 1):
                        for b in range(b0, b1 + 1): del mask[(a, b)]
                    w = layer + (1 if sign > 0 else 0)
                    def P(a, b):
                        p = [0, 0, 0]; p[axis] = w; p[u] = a; p[v] = b
                        return "vertex " + " ".join(str(q) for q in (p[0], p[2], p[1]))   # z up for the viewer
                    q = [(a0, b0), (a1 + 1, b0), (a1 + 1, b1 + 1), (a0, b1 + 1)]
                    if (sign > 0) == (axis != 1): q = q[::-1]   # output swaps y and z, which mirrors
                    nm = f"facet normal {normal[0]} {normal[2]} {normal[1]}"
                    for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                        out += [nm, " outer loop", *("  " + P(*t) for t in tri), " endloop", "endfacet"]
    out.append("endsolid hull")
    return "\n".join(out)

if __name__ == "__main__":
    cells = carve()
    s = stl(cells)
    sys.stdout.write(s)
    print(f"\n{len(cells)} blocks, {s.count('facet normal')} triangles, {len(s)//1024} KB", file=sys.stderr)
