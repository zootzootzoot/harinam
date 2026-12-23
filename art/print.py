"""Flat ink: the cloth repeat, the border strip and the favicon. python art/print.py"""
import os, random
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
PETAL = 'M0-2.35C-.5-3.3-.95-4.2-.82-4.95-.72-5.5-.25-5.75 0-6 .25-5.75.72-5.5.82-4.95.95-4.2.5-3.3 0-2.35Z'
BUD = 'M0-.85C-.3-1.3-.5-1.6-.42-1.85-.35-2.1-.1-2.2 0-2.3 .1-2.2.35-2.1.42-1.85 .5-1.6.3-1.3 0-.85Z'


def flower():
    return (''.join(f'<use href="#p" transform="rotate({i * 22.5})"/>' for i in range(16))
            + ''.join(f'<use href="#b" transform="rotate({i * 45})"/>' for i in range(8)) + '<circle r=".55"/>')


def leaf(x, y, r, s=.62):
    return f'<use href="#p" transform="translate({x} {y}) rotate({r}) scale({s}) translate(0 2.35)"/>'


DEFS = f'<defs><path id="p" d="{PETAL}"/><path id="b" d="{BUD}"/><g id="f">{flower()}</g></defs>'


def write(name, s):
    open(os.path.join(IMG, name), 'w', encoding='utf8').write(s); print(name, len(s))


random.seed(16)
# half-drop repeat, 2x2 hand-placed stamps so the eye can find the printer's wrist
T, stamps = 34, []
for i in range(2):
    for j in range(2):
        for dx, dy, kind in ((0, 0, 0), (T / 2, T / 2, 1)):
            x = i * T + dx + 8.5 + random.uniform(-.35, .35); y = j * T + dy + 8.5 + random.uniform(-.35, .35)
            r = random.uniform(-3, 3); o = random.choice((.82, .9, 1, 1))
            g = '<use href="#f"/>' if kind == 0 else (
                ''.join(leaf(0, 0, a, .8) for a in (0, 90, 180, 270)) + ''.join(f'<circle cx="{a}" cy="{b}" r=".5"/>' for a, b in ((2.2, 2.2), (-2.2, 2.2), (2.2, -2.2), (-2.2, -2.2))))
            stamps.append(f'<g transform="translate({x:.2f} {y:.2f}) rotate({r:.1f})" opacity="{o}">{g}</g>')
write('cloth.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * T} {2 * T}" width="{2 * T * 5}" height="{2 * T * 5}">{DEFS}<g fill="#9c0d42">{"".join(stamps)}</g></svg>')

# border: petals standing on the edge of the next cloth, a bead over each gap
write('edge.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 14" width="24" height="28">'
      '<path d="M0 14V12.2H12V14Z"/><path d="M6 11.4C4.2 9.2 3 7.4 3.2 5.6 3.4 4 5 3 6 1.4 7 3 8.6 4 8.8 5.6 9 7.4 7.8 9.2 6 11.4Z"/>'
      '<circle cx="0" cy="9.6" r="1.1"/><circle cx="12" cy="9.6" r="1.1"/></svg>')
write('icon.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -8 16 16">{DEFS}<rect x="-8" y="-8" width="16" height="16" rx="3" fill="#b3124e"/><g fill="#f7a81b" transform="scale(1.12)">{flower()}</g></svg>')
