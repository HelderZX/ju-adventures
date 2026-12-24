"""Peças comuns dos cenários e o fundo do menu. Cada mundo tem o seu ficheiro: desert.py, ocean.py e forest.py.

Tudo é desenhado ao pixel, com cores lisas e sem suavizar, como o deserto e o oceano do original.
As camadas repetem-se na horizontal: tudo o que passa da borda direita continua na esquerda.
"""
import math
import random

from PIL import Image

from gm import rgb

H = 232


class Layer:
    def __init__(self, w, h=H):
        self.w, self.h = w, h
        self.img = Image.new('RGBA', (w, h))
        self.px = self.img.load()

    def dot(self, x, y, c):
        if 0 <= y < self.h:
            self.px[int(x) % self.w, int(y)] = c

    def get(self, x, y):
        return self.px[int(x) % self.w, int(y)] if 0 <= y < self.h else (0, 0, 0, 0)

    def box(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                self.dot(x + i, y + j, c)

    def rows(self, rows, x, y, colors):
        for j, row in enumerate(rows):
            for i, k in enumerate(row):
                if k != '.':
                    self.dot(x + i, y + j, colors[k])


def wave(w, seed, parts):
    """Uma linha ondulada que acaba à altura a que começou. parts: (ondas por volta, altura)."""
    rnd = random.Random(seed)
    waves = [(n, a, rnd.random() * math.tau) for n, a in parts]
    return [sum(a * math.sin(math.tau * n * x / w + p) for n, a, p in waves) for x in range(w)]


def bands(layer, colors, tops, seed):
    """Faixas de cor com a borda rasgada na horizontal, como o céu do deserto."""
    rnd = random.Random(seed)
    layer.box(0, 0, layer.w, layer.h, colors[0])
    for n, (c, top) in enumerate(zip(colors[1:], tops)):
        edge = wave(layer.w, seed + n, [(1, 3), (2, 2), (5, 1)])
        for x in range(layer.w):
            layer.box(x, round(top + edge[x]), 1, layer.h, c)
        for _ in range(layer.w // 9):
            x, long = rnd.randrange(layer.w), rnd.randrange(8, 30)
            up = rnd.choice((-1, 1))
            y = round(top + edge[x]) + up * rnd.randrange(1, 6)
            for i in range(long):
                layer.dot(x + i, y, c if up < 0 else colors[n])
                if 4 < i < long - 5:
                    layer.dot(x + i, y + up * -1, c if up < 0 else colors[n])


LEAVES = [['.##..', '####.', '.####', '..##.'], ['..#..', '.###.', '#####', '.##..'], ['.##.', '####', '###.'],
          ['..##.', '#####', '.###.', '..#..'], ['##...', '####.', '.###.', '...#.']]


def tones(*c):
    """Do mais escuro para o mais claro."""
    return [rgb(k) for k in c]


def stamp(l, x, y, shape, c):
    for j, row in enumerate(shape):
        for i, k in enumerate(row):
            if k == '#':
                l.dot(round(x) + i - 2, round(y) + j - 2, c)


def foliage(l, puffs, t, rnd, step=3.4):
    """Copa feita de tufos: cada tufo é um monte de folhas, claro em cima à esquerda e escuro em baixo."""
    for cx, cy, rx, ry in sorted(puffs, key=lambda p: p[1]):
        marks = []
        for gy in range(int(-ry / step) - 1, int(ry / step) + 2):
            for gx in range(int(-rx / step) - 1, int(rx / step) + 2):
                x, y = (gx + rnd.uniform(-.45, .45)) * step, (gy + rnd.uniform(-.45, .45)) * step
                d = math.hypot(x / rx, y / ry)
                if d > 1:
                    continue
                v = -.8 * y / ry - .45 * x / rx + rnd.uniform(-.22, .22)
                n = 0 if v < -.42 else 1 if v < .22 else 2 if v < .72 else 3
                marks.append((n, x, y))
        for n, x, y in sorted(marks):
            stamp(l, cx + x, cy + y, rnd.choice(LEAVES), t[min(n, len(t) - 1)])


def curve(points):
    """Passa pelos pontos (x, y, grossura) sem bicos, um ponto por pixel."""
    out = []
    p = [points[0], *points, points[-1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(2, int(math.hypot(c[0] - b[0], c[1] - b[1]) * 1.6))
        for i in range(n):
            k = i / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * k + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * k * k
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * k ** 3) for j in range(3)))
    return out


def wood(l, points, t, rnd, bark=True):
    """Tronco, ramo ou raiz: claro do lado da luz, com os veios da casca ao comprido."""
    line = curve(points)
    grooves = [(u + rnd.uniform(-.04, .04), rnd.random() * 6, rnd.randrange(99)) for u in (.24, .42, .6, .78)]
    if points[0][2] < 13:
        grooves = grooves[1:3]
    for i, (x, y, w) in enumerate(line):
        x2, y2, _ = line[min(i + 1, len(line) - 1)]
        x1, y1, _ = line[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        if nx * .8 + ny < 0:
            nx, ny = -nx, -ny
        w = max(1, w)
        for s in range(int(w * 2) + 1):
            u = s / (w * 2)
            n = 3 if u < .13 else 2 if u < .42 else 1 if u < .8 else 0
            if w < 3:
                n = 2 if u < .5 else 0
            elif bark and w > 7:
                for g, ph, seed in grooves:
                    off = (u - g - .035 * math.sin(i * .045 + ph)) * w
                    on = ((i // 11) * 7 + seed) % 5 > 1
                    if on and abs(off) < .55:
                        n = max(0, n - 1)
                    elif on and -1.5 < off < -.5 and n < 3 and u < .5:
                        n += 1
            l.dot(round(x + nx * (u - .5) * w), round(y + ny * (u - .5) * w), t[n])


def ball(l, cx, cy, rx, ry, t, rnd, turn=0, flat=None):
    """Forma redonda com luz de cima, da esquerda, em manchas lisas. flat: corta tudo abaixo dessa linha."""
    ca, sa = math.cos(turn), math.sin(turn)
    r = math.ceil(max(rx, ry)) + 1
    wob = [rnd.uniform(-.05, .05) for _ in range(2 * r + 2)]
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            u, v = (x * ca + y * sa) / rx, (-x * sa + y * ca) / ry
            d = u * u + v * v
            if d > 1 or flat is not None and cy + y > flat:
                continue
            k = -.55 * x / r * (r / rx if not turn else 1) - .85 * y / ry + wob[(y + r) // 2] + (.05 if (x // 3 + y) % 2 else 0)
            n = len(t) - 1 if k > .62 else 0 if k < -.5 else min(len(t) - 2, 2 if k > .12 else 1)
            l.dot(round(cx) + x, round(cy) + y, t[n])


# ---------- Menu: fim de tarde, só céu e mar ----------

def menu():
    sky = Layer(704)
    tones = [rgb(c) for c in ('#1f2f55', '#33406e', '#5c5488', '#94688f', '#d18a86', '#f0b184')]
    bands(sky, tones, (40, 74, 102, 126, 146), 41)
    rnd = random.Random(6)
    for _ in range(80):
        x, y = rnd.randrange(704), rnd.randrange(80)
        if sky.get(x, y) in tones[:3]:
            sky.dot(x, y, rnd.choice([rgb('#c7cfdd'), rgb('#92a1b9'), rgb('#92a1b9')]))
    # Mar ao fundo, com o reflexo do céu
    sea, sea_l, sea_d = map(rgb, ('#2f7fa8', '#58b1c6', '#27658f'))
    sky.box(0, 160, 704, H, sea)
    for _ in range(420):
        y = 161 + int(rnd.random() ** 1.5 * 60)
        long = 3 + (y - 160) // 5
        sky.box(rnd.randrange(704), y, rnd.randrange(2, long + 2), 1, rnd.choice((sea_l, sea_d, sea_d)))
    sky.box(0, 160, 704, 1, sea_l)

    return {'menu_sky': sky.img}


def scenery():
    from desert import desert
    from forest import forest
    from ocean import ocean
    return {**desert(), **ocean(), **forest(), **menu()}
