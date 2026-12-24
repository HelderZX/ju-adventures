"""O fundo da floresta, em camadas: luz ao fundo da mata, árvores velhas com casca e raízes, a casa e a ponte de corda.

A luz vem de cima, da esquerda. Quanto mais longe, mais claro e mais quente: a Julia, as uvas e os
obstáculos passam sempre à frente da parte clara. Cada camada continua na borda esquerda.
"""
import math
import random

from gm import rgb
from scenery import Layer, bands, wave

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


def tree(l, x, ground, w, t, rnd, lean=0, roots=3):
    """Árvore velha: engrossa para o chão, agarra-se com raízes e não é direita."""
    for k in range(roots):
        for side in (-1, 1):
            far = w * (.95 + .5 * k) + 3 + rnd.uniform(0, 4)
            wood(l, [(x + side * w * .22, ground - 26 + k * 5, w * .36), (x + side * w * .62, ground - 9 + k * 2, w * .3),
                     (x + side * far, ground + 3 + k, 1.5)], t, rnd, False)
    bend = rnd.uniform(-.25, .25) * w
    wood(l, [(x + lean, -6, w * .78), (x + lean * .7 + bend, 60, w * .8), (x + lean * .25 - bend * .6, 122, w * .9),
             (x, ground - 18, w * 1.06), (x, ground + 5, w * 1.5)], t, rnd)


def knot(l, x, y, t):
    """Buraco velho no tronco."""
    for j, (a, b) in enumerate(((1, 3), (0, 5), (0, 5), (0, 5), (1, 4), (2, 2))):
        l.box(x + a, y + j, b, 1, t[0])
    l.box(x + 1, y - 1, 4, 1, t[3])
    l.dot(x, y, t[3])


def grass(l, ground, t, rnd):
    """Chão da mata com manchas de luz e a erva a sair da linha."""
    for x in range(l.w):
        l.box(x, ground[x], 1, l.h, t[1])
        if rnd.random() < .5:
            l.box(x, ground[x] - rnd.choice((1, 1, 2)), 1, 3, t[2])
        l.dot(x, ground[x], t[3] if rnd.random() < .55 else t[2])
        l.box(x, ground[x] + 1, 1, rnd.choice((1, 1, 2)), t[2])


def fern(l, x, y, size, t, rnd):
    """Feto: folhas compridas que caem para os lados."""
    for a in (-1, -.62, -.25, .2, .55, .95):
        long = size * (1.1 - abs(a) * .2) + rnd.uniform(-1, 1)
        for i in range(int(long)):
            k = i / long
            px, py = x + a * i * .95, y - size * 1.25 * (k - .62 * k * k * (1 + abs(a) * .7))
            c = t[3] if a < 0 and k > .2 else t[2]
            l.dot(round(px), round(py), c)
            if i % 2 and k < .92:
                l.dot(round(px), round(py) - 1, c)
                l.dot(round(px), round(py) + 1, t[1] if k < .5 else c)


SHROOM = ['..lrr..', '.lwrrd.', 'lrrrwrd', 'rwrrrrd', '.ssssm.', '..ssm..', '..ssm..', '..ssm..']


def forest():
    # A luz ao fundo: de verde fundo em cima a amarelo quente por trás das árvores
    back = Layer(704)
    bands(back, tones('#1d4a4c', '#28605a', '#3d7d69', '#69a077', '#a5c380', '#dcdc92'), (26, 52, 78, 102, 126), 11)

    far = Layer(704)
    rnd = random.Random(3)
    # Mata muito longe, só silhueta
    a = tones('#8fb67c', '#9dc182', '#b0cc87', '#c3d68c')
    line = wave(704, 5, [(2, 6), (5, 4), (9, 2)])
    for x in range(-6, 704, 13):
        x += rnd.randrange(-4, 5)
        y = 112 + line[x % 704]
        far.box(x, round(y), rnd.choice((1, 2, 2)), 60, a[0])
    foliage(far, [(x + rnd.randrange(-6, 7), 106 + line[x % 704] + rnd.randrange(-7, 7), rnd.randrange(12, 19), rnd.randrange(7, 12))
                  for x in range(0, 704, 13)], a, rnd)
    # Encosta com clareiras e um ribeiro a brilhar
    b = tones('#5f9a76', '#75aa7a', '#8dba7f', '#a9cb84')
    ridge = [round(152 + v) for v in wave(704, 4, [(2, 5), (3, 4), (7, 1)])]
    grass(far, ridge, b, rnd)
    for _ in range(150):
        x, k = rnd.randrange(704), rnd.random()
        y, long = round(ridge[x] + 5 + k * 34), rnd.randrange(6, 26)
        c = rnd.choice((b[0], b[2], b[2], b[3] if k < .4 else b[2]))
        for i in range(long):
            far.dot(x + i, y + (1 if 4 < i < long - 4 else 0), c)
    for cx in (150, 505):
        for j in range(46):
            y = ridge[cx] + 3 + j
            mid = cx + 26 * math.sin(j * .16) - j * .5
            half = 1.5 + j * .3
            for x in range(round(mid - half), round(mid + half) + 1):
                edge = x - mid + half < 1 or mid + half - x < 1
                shine = (x // 5 + y * 3) % 7 == 0
                far.dot(x, y, b[0] if edge else rgb('#f3efb4') if shine else rgb('#cfe0a4'))
    # Árvores longe, com copas que se tocam e deixam ver a luz por baixo
    spots = [14, 52, 84, 128, 176, 205, 252, 291, 322, 370, 410, 437, 478, 527, 560, 604, 640, 676]
    for x in spots:
        y, w = ridge[x], rnd.choice((4, 5, 6))
        top = y - rnd.randrange(34, 74)
        lean = rnd.randrange(-6, 7)
        wood(far, [(x + lean, top, w * .6), (x + lean * .3, (top + y) / 2, w * .8), (x, y + 3, w * 1.7)], b, rnd, False)
        for side in (-1, 1):
            wood(far, [(x + lean * .4, y - 26, 2), (x + lean * .6 + side * 7, y - 36, 2), (x + lean + side * 13, top + 2, 1)], b, rnd, False)
        s = rnd.uniform(.85, 1.2)
        foliage(far, [(x + lean, top - 5, 15 * s, 10 * s), (x + lean - 13 * s, top + 2, 11 * s, 7 * s), (x + lean + 13 * s, top, 12 * s, 8 * s),
                      (x + lean + 3, top + 6, 12 * s, 6 * s)], b, rnd)

    # Árvores velhas
    mid = Layer(704)
    rnd = random.Random(8)
    t = tones('#1f5757', '#2d6c63', '#3f846e', '#63a079')
    leaf = tones('#256259', '#357766', '#4c9070', '#74ad7a')
    ground = [round(178 + v) for v in wave(704, 9, [(2, 3), (5, 2), (11, 1)])]

    def bough(x, y, dx, dy, w, size):
        """Ramo com a sua copa."""
        side = 1 if dx > 0 else -1
        wood(mid, [(x, y, w), (x + dx * .5, y + dy * .3, w * .7), (x + dx, y + dy, 1.5)], t, rnd, False)
        wood(mid, [(x + dx * .5, y + dy * .3, w * .5), (x + dx * .8, y + dy * .1 + 3, 1)], t, rnd, False)
        s = size
        foliage(mid, [(x + dx, y + dy - s * .5, s * 1.25, s * .75), (x + dx - side * s, y + dy + s * .1, s * .8, s * .5),
                      (x + dx + side * s * .95, y + dy + s * .1, s * .85, s * .5), (x + dx + side * s * .1, y + dy + s * .35, s, s * .45)], leaf, rnd)

    for x, w, lean in ((28, 9, 8), (196, 10, -9), (478, 9, 7), (560, 11, 9)):
        tree(mid, x, ground[x], w, t, rnd, lean, 2)
    bough(30, 104, 28, -18, 4, 13)
    bough(190, 88, -26, -14, 4, 12)
    bough(480, 104, 30, -20, 4, 13)
    bough(94, 92, -36, -18, 7, 15)
    bough(100, 118, 46, -24, 7, 15)
    tree(mid, 100, ground[100], 25, t, rnd, -7)
    knot(mid, 95, 128, t)
    swing(mid, 562, 96, 52, t, rnd)
    bough(648, 104, -42, -22, 7, 14)
    bough(648, 80, 42, -12, 6, 14)
    tree(mid, 644, ground[644], 22, t, rnd, 8)
    tree(mid, 412, ground[412], 17, t, rnd, 6)
    bough(414, 90, 34, -18, 5, 14)
    bough(318, 92, -60, -18, 9, 17)
    bough(318, 76, 50, -10, 8, 14)
    house(mid, 318, ground[318], 402, t, rnd)
    grass(mid, ground, t, rnd)
    for x in range(0, 704, 19):
        x += rnd.randrange(-7, 8)
        s = rnd.uniform(5, 9)
        foliage(mid, [(x, ground[x % 704] + 1, s, s * .55), (x + s, ground[x % 704] + 2, s * .7, s * .4)], leaf, rnd, 3)

    # Mato junto ao chão
    near = Layer(704)
    rnd = random.Random(21)
    n = tones('#123c42', '#1b4c4c', '#276057', '#3d7a63')
    low = [round(196 + v) for v in wave(704, 14, [(1, 2), (3, 3), (8, 1)])]
    for x in range(704):
        near.box(x, low[x], 1, H, n[1])
    for x in range(8, 704, 47):
        x += rnd.randrange(-10, 11)
        fern(near, x, low[x % 704] - 1, rnd.randrange(10, 15), n, rnd)
    foliage(near, [(x + rnd.randrange(-5, 6), low[x] + 3 + rnd.randrange(-2, 3), rnd.randrange(7, 14), rnd.randrange(4, 8))
                   for x in range(0, 704, 12)], n, rnd)
    red = dict(zip('lrdwsm', tones('#7f7a68', '#665f5c', '#4a4c52', '#a3a688', '#7f8f78', '#5b7468')))
    for x in (92, 104, 330, 548, 559):
        near.rows(SHROOM, x, low[x] - 9 + (x % 3), red)

    # Copas em cima, com lianas
    cover = Layer(704, 72)
    rnd = random.Random(30)
    c = tones('#0f3339', '#174246', '#215550', '#34705c')
    drop = wave(704, 31, [(2, 6), (3, 5), (7, 4)])
    for x in range(704):
        cover.box(x, 0, 1, max(3, round(12 + drop[x])), c[0])
    for x in range(6, 704, 37):
        x += rnd.randrange(-9, 10)
        y, long, sway = round(18 + drop[x % 704]), rnd.randrange(10, 28), rnd.random() * 6
        for i in range(long):
            px = x + round(1.4 * math.sin(i * .22 + sway))
            cover.dot(px, y + i, c[1])
            if i % 4 == 1:
                side = 1 if i % 8 == 1 else -1
                cover.dot(px + side, y + i, c[2])
                cover.dot(px + 2 * side, y + i + 1, c[3])
                cover.dot(px + side, y + i + 1, c[2])
    foliage(cover, [(x + rnd.randrange(-6, 7), 7 + drop[x] + rnd.randrange(-5, 9), rnd.randrange(12, 20), rnd.randrange(8, 14))
                    for x in range(0, 704, 11)], c, rnd)

    # Sol entre as copas: cada raio alarga até ao chão
    rays = Layer(704)
    for x0, w in ((60, 9), (92, 4), (236, 13), (268, 5), (400, 7), (520, 14), (556, 5), (660, 7)):
        for y in range(188):
            k = y / 188
            left, wide = x0 + 70 - y * .52, w * (1 + k * 1.3)
            for i in range(round(wide)):
                soft = 1 if 1.5 < i < wide - 2.5 else .55
                rays.dot(round(left) + i, y, rgb('#fbf3b2', round((52 - 8 * int(k * 6)) * soft * min(1, (y // 4 + 1) / 7))))
    return {'forest_back': back.img, 'forest_far': far.img, 'forest_mid': mid.img, 'forest_near': near.img,
            'forest_cover': cover.img, 'forest_rays': rays.img}


H = 232


def swing(l, x, y, long, t, rnd):
    """Um baloiço pendurado num ramo comprido, parado a meio do balanço."""
    wood(l, [(x, y + 8, 7), (x + long * .5, y - 3, 5), (x + long, y - 2, 3), (x + long + 8, y - 8, 1)], t, rnd, False)
    rope, seat, seat_d = tones('#7d6549', '#b99a66', '#5e4f42')
    drop = 52
    for i in range(drop):
        slide = round(i * .13)
        for px in (x + long * .5 - 1, x + long * .5 + 13):
            l.dot(round(px) + slide, y - 1 + i, rope)
    a = round(x + long * .5) + round(drop * .13)
    l.box(a - 3, y + drop - 1, 19, 1, seat)
    l.box(a - 3, y + drop, 19, 2, seat_d)


def house(l, x, ground, x2, t, rnd):
    """A casa abraça a árvore maior; uma ponte de corda leva ao estrado da árvore ao lado."""
    tree(l, x, ground, 32, t, rnd, 0)
    dark, wall_d, wall, wall_l, light = tones('#3d3a3a', '#5e4f42', '#7d6549', '#9a7f56', '#b99a66')
    roof_d, roof, roof_l = tones('#39504a', '#4b6852', '#6d8a60')
    glow, glow_l = tones('#f2c65a', '#fff0a8')
    floor = 138
    # Escoras do estrado
    for side in (-1, 1):
        for i in range(17):
            l.box(x + side * (12 + i) - 1, floor + 19 - i, 3, 1, wall_d)
            l.dot(x + side * (12 + i) - 1, floor + 19 - i, wall_l)
    # Parede de tábuas ao alto
    for i in range(38):
        px = x - 19 + i
        c = wall_d if i % 5 == 4 else wall_l if i % 5 == 0 and i < 26 else wall
        l.box(px, floor - 27, 1, 27, wall_d if i > 34 else c)
    l.box(x - 19, floor - 27, 38, 3, wall_d)
    for i, j in ((3, 9), (13, 20), (22, 6), (31, 17), (8, 23)):
        l.box(x - 19 + i, floor - 27 + j, 2, 1, wall_d)
    # Telhado de colmo, com beiral
    for j in range(21):
        half = 9 + round(j * .85)
        for i in range(-half, half + 1):
            edge = j % 5 == 4 and (i + j) % 4 != 0
            lit = j % 5 == 0 and i < half * .35
            l.dot(x + i, floor - 45 + j, roof_d if edge or i > half - 2 else roof_l if lit or i < -half + 2 else roof)
    for i in range(-26, 27):
        l.dot(x + i, floor - 24 + (i % 3 == 0), roof_d)
    # Janela acesa e porta
    l.box(x - 15, floor - 20, 13, 12, dark)
    l.box(x - 14, floor - 19, 11, 10, glow)
    l.box(x - 14, floor - 19, 5, 4, glow_l)
    l.box(x - 9, floor - 19, 1, 10, dark)
    l.box(x - 14, floor - 14, 11, 1, dark)
    l.box(x - 16, floor - 8, 15, 2, light)
    for i in range(6):
        l.dot(x - 15 + i * 2 + 1, floor - 9, roof_l)
    l.box(x + 4, floor - 19, 11, 19, dark)
    l.box(x + 5, floor - 18, 9, 18, wall_d)
    l.box(x + 6, floor - 17, 2, 17, wall)
    l.box(x + 10, floor - 17, 2, 17, wall)
    l.dot(x + 12, floor - 9, glow)
    platform(l, x - 32, 64, floor, wall_d, wall_l, light)
    for px in (x - 31, x - 24):
        l.box(px, floor - 9, 2, 9, wall_d)
        l.dot(px, floor - 9, light)
    l.box(x - 32, floor - 8, 13, 1, wall_l)
    # Escada de corda até ao chão
    for y in range(floor + 4, ground - 1):
        s = round(math.sin((y - floor) * .09))
        l.dot(x - 29 + s, y, wall_d)
        l.dot(x - 22 + s, y, wall_d)
        if y % 5 == 0:
            l.box(x - 29 + s, y, 8, 1, wall_l)
            l.box(x - 29 + s, y + 1, 8, 1, wall_d)
    # Ponte: tábuas penduradas em duas cordas, com uma lanterna a meio
    a, b = x + 31, x2 - 12
    for px in range(a, b + 1):
        k = (px - a) / (b - a)
        sag = 4 * k * (1 - k)
        y = round(floor + 9 * sag)
        rope = round(floor - 11 + 12 * sag)
        l.dot(px, rope, wall_l)
        l.dot(px, rope + 1, wall_d)
        if (px - a) % 4 != 3:
            l.box(px, y, 1, 2, light if (px - a) % 4 == 0 else wall_l)
            l.dot(px, y + 2, wall_d)
        if (px - a) % 8 == 4:
            l.box(px, rope + 1, 1, y - rope - 1, wall_d)
    platform(l, x2 - 13, 34, floor, wall_d, wall_l, light)
    for px in (x2 - 12, x2 + 18):
        l.box(px, floor - 11, 2, 11, wall_d)
        l.dot(px, floor - 11, light)
    lantern(l, x + 27, floor - 13, dark, glow, glow_l)
    lantern(l, x2 + 17, floor - 19, dark, glow, glow_l)


def platform(l, x, w, y, d, m, light):
    l.box(x, y, w, 1, light)
    l.box(x, y + 1, w, 2, m)
    l.box(x, y + 3, w, 1, d)
    for i in range(5, w, 6):
        l.box(x + i, y + 1, 1, 2, d)


def lantern(l, x, y, dark, glow, glow_l):
    l.box(x + 1, y, 3, 1, dark)
    l.box(x, y + 1, 5, 6, dark)
    l.box(x + 1, y + 2, 3, 4, glow)
    l.box(x + 1, y + 2, 2, 2, glow_l)
    l.box(x + 2, y - 2, 1, 2, dark)
