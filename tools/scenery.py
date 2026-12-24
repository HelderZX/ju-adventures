"""Peças comuns dos cenários e o fundo do menu. Também acerta a emenda de um recife. A floresta está em forest.py.

Tudo é desenhado ao pixel, com cores lisas e sem suavizar, como o deserto e o oceano do original.
As camadas repetem-se na horizontal: tudo o que passa da borda direita continua na esquerda.
"""
import math
import random

from PIL import Image

from gm import frames, rgb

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


def reef():
    """O recife do meio não batia certo: a borda direita estava mais baixa do que a esquerda."""
    img = frames('bg3_1')[0]
    px = img.load()
    w, h = img.size
    near, far = rgb('#0069aa'), rgb('#0098dc')

    def top(x, colors):
        # a primeira linha a partir da qual a coluna é toda dessa cor
        y = h
        while y > 0 and px[x, y - 1] in colors:
            y -= 1
        return y

    for colors, c, span in (((near, far), far, 26), ((near,), near, 34)):
        want, have = top(0, colors), top(w - 1 - span, colors)
        for i in range(span + 1):
            x = w - 1 - span + i
            k = i / span
            k = k * k * (3 - 2 * k)
            y = round(have + (want - have) * k + math.sin(x * 1.1) * .6 * (1 - k))
            for j in range(h):
                if c == far and j < y and px[x, j] in (far, near):
                    px[x, j] = (0, 0, 0, 0)
                elif j >= y and (c == near or px[x, j][3] == 0):
                    px[x, j] = c
    return img


def scenery():
    from forest import forest
    return {**forest(), **menu(), 'bg3_1': reef()}
