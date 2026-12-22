"""Cenários novos: a floresta em camadas e o fundo do menu. Também acerta a emenda de um recife.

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


def blob(layer, cx, cy, r, main, light, dark, rnd, squash=.85):
    """Um tufo de folhas: contorno recortado, luz em cima à esquerda, sombra em baixo."""
    teeth = [rnd.random() for _ in range(max(8, int(r * 2.2)))]
    for y in range(-r - 2, r + 3):
        for x in range(-r - 2, r + 3):
            d = math.hypot(x, y / squash)
            a = (math.atan2(y, x) / math.tau) % 1
            edge = r - 1.6 + 2.2 * teeth[int(a * len(teeth))]
            if d > edge:
                continue
            c = main
            lit = math.hypot(x + r * .3, (y + r * .38) / squash)
            leaf = ((cx + x) * 7 + (cy + y) * 13 + ((cx + x) // 3) * 5) % 9
            if light and lit < r * .5 and leaf < 5 or light and lit < r * .3:
                c = light
            if dark and lit > r * 1.02 and leaf < 6 or dark and lit > r * 1.18:
                c = dark
            layer.dot(cx + x, cy + y, c)


def crown(layer, cx, cy, size, main, light, dark, rnd):
    spots = [(0, 0, 1)] + [(math.cos(a) * .8, math.sin(a) * .5, .66) for a in [i * math.tau / 6 + rnd.random() * .5 for i in range(6)]]
    for dx, dy, k in sorted(spots, key=lambda s: s[1]):
        blob(layer, round(cx + dx * size), round(cy + dy * size), max(4, round(size * k)), main, light, dark, rnd)


def trunk(layer, x, w, base, main, light, dark, rnd, top=0, lean=0):
    """Tronco com raízes, casca e um ou dois ramos."""
    for y in range(top, base):
        k = (y - top) / max(1, base - top)
        flare = max(0, 1 - (base - y) / 14) ** 2 * w * .7
        mid = x + lean * (1 - k)
        a, b = round(mid - w / 2 - flare), round(mid + w / 2 + flare)
        for i in range(a, b):
            c = main
            if i - a < max(1, w // 6):
                c = light
            elif b - i <= max(1, w // 4):
                c = dark
            elif w > 6 and (i * 5 + (y // 7) * 3) % 11 == 0 and y % 7 < 5:
                c = dark
            layer.dot(i, y, c)


def branch(layer, x, y, long, side, thick, c, light):
    for i in range(long):
        t = max(1, round(thick * (1 - i / long)))
        yy = round(y - i * .55 - (i / long) ** 2 * 5)
        layer.box(x + side * i, yy, 1, t, c)
        layer.dot(x + side * i, yy, light)


FERN = ['....a....', '.a..a..a.', '..a.a.a..', 'a..aaa..a', '.aa.a.aa.', '...aaa...', '.aa.a.aa.', 'a...a...a']
SHROOM = ['..rrr..', '.rwrrr.', 'rrrrwrr', '.sssss.', '..sss..', '..sss..']


# ---------- Floresta ----------

def forest():
    mist = [rgb(c) for c in ('#29544d', '#35695a', '#4a8768', '#6ba878', '#98c78c')]
    back = Layer(352)
    bands(back, mist, (34, 66, 98, 132), 11)

    # Árvores ao longe, quase da cor da névoa
    far = Layer(528)
    rnd = random.Random(3)
    c1, c1l, c1d = map(rgb, ('#7db784', '#8dc48a', '#6ba87a'))
    ridge = wave(528, 4, [(2, 5), (3, 4), (7, 2)])
    for x in range(528):
        far.box(x, round(150 + ridge[x]), 1, H, c1)
    for x in range(0, 528, 22):
        x += rnd.randrange(-6, 7)
        y = 150 + ridge[x % 528]
        far.box(x - 1, round(y - 26), 3, 30, c1d)
        crown(far, x, round(y - 26 - rnd.randrange(0, 18)), rnd.randrange(10, 16), c1, c1l, c1d, rnd)

    # Árvores do meio, com a casa na árvore
    mid = Layer(704)
    rnd = random.Random(8)
    m, ml, md = map(rgb, ('#4f8f70', '#64a67a', '#417e67'))
    floor = wave(704, 9, [(2, 4), (5, 3), (11, 1)])
    ground = [round(178 + floor[x]) for x in range(704)]
    spots = [(30, 9), (96, 13), (170, 8), (238, 12), (300, 9), (452, 9), (520, 13), (590, 8), (654, 12)]
    for x, w in spots:
        trunk(mid, x, w, ground[x % 704] + 6, m, ml, md, rnd, lean=rnd.randrange(-10, 11))
        for _ in range(2):
            y, side, long = rnd.randrange(70, 128), rnd.choice((-1, 1)), rnd.randrange(16, 30)
            branch(mid, x + side * w // 2, y, long, side, 4, m, ml)
            crown(mid, x + side * (long + w // 2), y - round(long * .55) - 5, rnd.randrange(7, 11), m, ml, md, rnd)
    house(mid, 376, ground[376], m, ml, md, rnd)
    for x in range(704):
        mid.box(x, ground[x], 1, H, m)
        if (x * 7) % 11 < 6:
            mid.dot(x, ground[x] - 1, m)
        if (x * 5) % 13 < 5:
            mid.dot(x, ground[x], ml)
            mid.dot(x, ground[x] + 1, ml)
    for x in range(0, 704, 26):
        x += rnd.randrange(-9, 10)
        blob(mid, x, ground[x % 704] + 1, rnd.randrange(5, 10), m, ml, md, rnd, .7)

    # Arbustos junto ao chão, baixos e escuros, para os obstáculos ficarem à frente da névoa clara
    near = Layer(528)
    rnd = random.Random(21)
    n, nl, nd = map(rgb, ('#2f6a5a', '#3a7a62', '#29544d'))
    low = [v - 7 for v in wave(528, 14, [(1, 3), (3, 3), (8, 1)])]
    for x in range(528):
        near.box(x, round(201 + low[x]), 1, H, n)
    for x in range(0, 528, 17):
        x += rnd.randrange(-6, 7)
        blob(near, x, round(202 + low[x % 528]), rnd.randrange(6, 12), n, nl, nd, rnd, .75)
    for x in range(20, 528, 58):
        x += rnd.randrange(-12, 13)
        y = round(194 + low[x % 528]) - rnd.randrange(4, 8)
        near.rows(FERN, x, y, {'a': nl})
    for x in (74, 262, 430):
        near.rows(SHROOM, x, round(189 + low[x]), {'r': rgb('#93484a'), 'w': rgb('#c9b9a0'), 's': rgb('#a9a489')})

    # Copas penduradas no topo, como as nuvens do deserto
    cover = Layer(352, 72)
    rnd = random.Random(30)
    c, cl, cd = map(rgb, ('#24493f', '#2f5d4c', '#1c3a35'))
    drop = wave(352, 31, [(1, 6), (2, 7), (5, 4)])
    for x in range(352):
        cover.box(x, 0, 1, max(4, round(18 + drop[x])), c)
    for x in range(0, 352, 15):
        x += rnd.randrange(-5, 6)
        blob(cover, x, round(16 + drop[x % 352]), rnd.randrange(9, 16), c, cl, cd, rnd)
    for x in range(8, 352, 41):
        x += rnd.randrange(-8, 9)
        y = round(28 + drop[x % 352])
        for i in range(rnd.randrange(10, 26)):
            cover.dot(x + (i // 5) % 2, y + i, cl)
            if i % 4 == 1:
                cover.dot(x + 1 + (i // 5) % 2, y + i, c)
                cover.dot(x - 1 + (i // 5) % 2, y + i + 1, c)

    # Raios de sol entre as copas
    rays = Layer(352)
    for x0, w in ((40, 16), (74, 6), (170, 22), (214, 8), (300, 12)):
        for y in range(200):
            a = round(46 * (1 - y / 200))
            for i in range(w):
                rays.dot(x0 + i + 60 - y // 2, y, rgb('#e6f2b0', a - a % 6))
    return {'forest_back': back.img, 'forest_far': far.img, 'forest_mid': mid.img, 'forest_near': near.img,
            'forest_cover': cover.img, 'forest_rays': rays.img}


def house(l, x, ground, m, ml, md, rnd):
    """Casa numa árvore grossa: é o que o olho apanha, como as pirâmides no deserto."""
    trunk(l, x, 26, ground + 6, m, ml, md, rnd)
    branch(l, x - 12, 118, 40, -1, 6, m, ml)
    branch(l, x + 12, 104, 36, 1, 6, m, ml)
    crown(l, x - 52, 88, 13, m, ml, md, rnd)
    crown(l, x + 48, 76, 12, m, ml, md, rnd)
    wall, wall_d, roof, roof_l, glow = map(rgb, ('#6f7f5c', '#5a6b52', '#46604c', '#55745a', '#f0dc8a'))
    l.box(x - 24, 138, 48, 3, wall_d)
    for i in range(7):
        l.box(x - 23 + i * 7, 131, 1, 7, wall_d)
    l.box(x - 23, 131, 44, 1, wall_d)
    l.box(x - 16, 112, 32, 26, wall)
    for y in range(115, 138, 5):
        l.box(x - 16, y, 32, 1, wall_d)
    for i in range(13):
        l.box(x - 21 + i, 111 - i, 42 - 2 * i, 1, roof_l if i % 3 == 0 else roof)
    l.box(x - 11, 118, 8, 8, wall_d)
    l.box(x - 10, 119, 6, 6, glow)
    l.box(x - 7, 119, 1, 6, wall_d)
    l.box(x + 3, 120, 8, 18, wall_d)
    l.box(x + 4, 121, 6, 17, roof)
    l.dot(x + 8, 130, glow)
    for y in range(141, ground):
        l.dot(x - 20, y, wall_d)
        l.dot(x - 14, y, wall_d)
        if y % 5 == 0:
            l.box(x - 20, y, 7, 1, wall_d)


# ---------- Menu: fim de tarde na praia, entre o deserto e a floresta ----------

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

    land = Layer(704)
    sand, sand_l, sand_d = map(rgb, ('#c97f56', '#dd9a68', '#a9634c'))
    # Dunas e pirâmides de um lado
    dune = [0] * 704
    for x in range(704):
        a = max(0, math.sin(math.pi * (x - 20) / 300)) if 20 < x < 320 else 0
        dune[x] = a * 44 + a * 4 * math.sin(x / 13) + a * 3 * math.sin(x / 5.3)
    for cx, size in ((150, 46), (204, 30)):
        for y in range(size):
            for i in range(-y, y + 1):
                brick = (y % 6 == 5) or ((i + (y // 6) * 5) % 11 == 0)
                c = sand_l if i < y * .25 else sand
                if brick:
                    c = sand if i < y * .25 else sand_d
                land.dot(cx + i, 162 - size - 12 + y, c)
    for x in range(704):
        top = round(176 - dune[x])
        if dune[x] > 1:
            for y in range(top, 176):
                slope = dune[(x + 3) % 704] - dune[x]
                land.dot(x, y, sand_l if slope > 0 and y - top < 9 - (x * 3 + y * 5) % 5 else sand_d if slope < -.4 and y - top < 7 else sand)
    # Floresta do outro
    g, gl, gd = map(rgb, ('#2c5a5a', '#3b7164', '#224650'))
    rnd = random.Random(17)
    hill = [max(0, math.sin(math.pi * (x - 380) / 290)) if 380 < x < 670 else 0 for x in range(704)]
    for x in range(388, 664, 15):
        tall = 16 + 30 * hill[x] + rnd.randrange(-4, 5)
        land.box(x - 1, round(168 - tall), 3, round(tall), gd)
        crown(land, x, round(168 - tall), 9 + rnd.randrange(4), g, gl, gd, rnd)
    for x in range(704):
        if hill[x] > 0:
            land.box(x, 176 - round(20 * hill[x]), 1, round(20 * hill[x]), g)
    # Espuma onde a terra toca no mar
    for x in range(704):
        if dune[x] > 1 or hill[x] > .02:
            land.dot(x, 176 if dune[x] > 1 else 176, rgb('#94d6d8') if (x // 3) % 4 else rgb('#58b1c6'))
    return {'menu_sky': sky.img, 'menu_land': land.img}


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
    return {**forest(), **menu(), 'bg3_1': reef()}
