"""The block motif, shared by the gold relief (Blender) and the printed cloth (SVG).

Units are millimetres on the face of the earring: 15 wide, 22 tall, origin at the centre.
Sixteen petals, one for each name in the maha-mantra.
"""
from math import cos, sin, pi, tau

W, H = 15.0, 22.0


def petal(cx, cy, ang, r0, r1, w, n=22):
    """A teardrop pointing outward from (cx, cy), from radius r0 to r1, widest near the tip."""
    pts = []
    for i in range(n + 1):
        t = i / n
        half = w * (sin(pi * t ** 1.45)) ** 0.8 if 0 < t < 1 else 0
        pts.append((r0 + (r1 - r0) * t, half))
    outline = pts + [(r, -h) for r, h in reversed(pts[1:-1])]
    c, s = cos(ang), sin(ang)
    return [(cx + r * c - h * s, cy + r * s + h * c) for r, h in outline]


def disc(cx, cy, r, n=28):
    return [(cx + r * cos(tau * i / n), cy + r * sin(tau * i / n)) for i in range(n)]


def shapes():
    """Every raised island, as closed polygons."""
    out = []
    for i in range(16):
        out.append(petal(0, 0, tau * i / 16 + pi / 2, 2.35, 5.75, 0.80))
    for i in range(8):
        out.append(petal(0, 0, tau * i / 8 + pi / 2, 0.85, 2.15, 0.42))
    out.append(disc(0, 0, 0.55))
    for sy in (1, -1):
        for i, x in enumerate((-4.4, -2.2, 0, 2.2, 4.4)):
            lift = 0.55 * (1 - abs(x) / 4.4)
            a = pi / 2 * sy - sy * x * 0.10
            out.append(petal(x, sy * (6.35 + lift * 0.2), a, 0.0, 2.05 + lift, 0.62))
        for x in (-5.5, -3.3, -1.1, 1.1, 3.3, 5.5):
            out.append(disc(x, sy * 9.55, 0.34, 18))
    return out


def svg_path(prec=2):
    d = []
    for s in shapes():
        d.append('M' + 'L'.join(f'{x:.{prec}f} {-y:.{prec}f}' for x, y in s) + 'Z')
    return ''.join(d)


if __name__ == '__main__':
    import sys
    p = svg_path()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-7.5 -11 15 22" width="600" height="880">'
           f'<rect x="-7.5" y="-11" width="15" height="22" fill="#b3124e"/>'
           f'<rect x="-6.7" y="-10.2" width="13.4" height="20.4" rx=".5" fill="none" stroke="#ffd9d6" stroke-width=".28"/>'
           f'<path d="{p}" fill="#ffd9d6"/></svg>')
    open(sys.argv[1], 'w').write(svg)
    print(len(p))
