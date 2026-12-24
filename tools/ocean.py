"""O fundo do oceano, em camadas: a baleia ao longe, a caravela naufragada, recifes e florestas de algas.

Quanto mais perto, mais escuro e azul: os peixes, as uvas e os corais do caminho passam sempre à frente.
"""
import math
import random

from gm import rgb
from scenery import H, Layer, ball, bands, foliage, tones, wave, wood


def rocks(l, line, t, rnd, step=15, size=(9, 17)):
    """Fundo de pedra: penedos arredondados encostados uns aos outros."""
    for x in range(l.w):
        l.box(x, round(line[x]), 1, H, t[1])
    for x in range(0, l.w, step):
        x += rnd.randrange(-step // 3, step // 3 + 1)
        r = rnd.randrange(*size)
        ball(l, x, line[x % l.w] + r * .45, r * rnd.uniform(1, 1.5), r * .8, t, rnd)
    for x in range(l.w):
        l.box(x, round(line[x]) + size[1], 1, H, t[1])


def fade(l, y0, c, rnd):
    """Para baixo o recife fecha numa só cor, com a borda em riscos."""
    for x in range(l.w):
        l.box(x, y0 + 6, 1, H, c)
    for _ in range(l.w // 3):
        x, y = rnd.randrange(l.w), y0 + rnd.randrange(-3, 7)
        l.box(x, y, rnd.randrange(6, 22), 1, c)


def kelp(l, x, y, h, t, rnd):
    """Alga alta: um caule a ondular e folhas dos dois lados."""
    ph, amp = rnd.random() * 6, rnd.uniform(2, 4.5)
    for j in range(h):
        k = j / h
        px = round(x + amp * k ** .7 * 1.4 * math.sin(j * .075 + ph))
        l.box(px, y - j, 2 if k < .5 else 1, 1, t[1])
        if j % 5 == 3 and j > 5:
            side = 1 if j % 10 == 3 else -1
            long = round((13 - 9 * k) * rnd.uniform(.8, 1.1))
            for i in range(long):
                # folha comprida a subir encostada ao caule, larga a meio
                u = i / long
                qx, fat = px + side * (1 + 6 * (1 - .5 * k) * math.sin(u * 1.9)), 1 + 2.4 * math.sin(math.pi * u ** .8)
                for d in range(round(fat)):
                    l.dot(round(qx) + side * d, y - j - i, t[3] if (d == 0) == (side < 0) and u > .25 else t[2] if side < 0 else t[1])


def fan(l, x, y, r, t, rnd):
    """Leque-do-mar: ramos finos que abrem em roda."""
    for n in range(9):
        a = math.pi * (.12 + .76 * n / 8)
        long = r * (.82 + .18 * math.sin(a)) + rnd.uniform(-1, 1)
        for i in range(round(long)):
            px, py = x - math.cos(a) * i, y - math.sin(a) * i
            c = t[3] if n < 4 and i > r * .4 else t[2]
            l.dot(round(px), round(py), c)
            if i > r * .35 and i % 4 == 0:
                for d in (-2, -1, 1, 2):
                    l.dot(round(px + math.sin(a) * d), round(py - math.cos(a) * d - abs(d) * .5), t[2] if n < 5 else t[1])
    l.box(round(x) - 1, round(y) - 2, 3, 4, t[1])


def tubes(l, x, y, t, rnd):
    """Esponjas em tubo, com a boca aberta."""
    for dx, h, w in sorted(((0, 23, 6), (-7, 15, 5), (7, 17, 5), (13, 9, 4), (-12, 8, 4)), key=lambda s: -s[1]):
        for j in range(h):
            lean = round(dx * .25 * j / h)
            for i in range(w):
                l.dot(x + dx + lean + i, y - j, t[3] if i == 0 else t[1] if i >= w - 2 else t[2])
            if j % 5 == 3:
                l.box(x + dx + lean + 1, y - j, w - 2, 1, t[1])
        lean = round(dx * .25)
        l.box(x + dx + lean - 1, y - h, w + 2, 2, t[3])
        l.box(x + dx + lean + 1, y - h, w - 2, 1, t[0])


def staghorn(l, x, y, h, t, rnd):
    """Coral de ramos, a dividir-se para cima."""
    def go(px, py, a, long, w):
        qx, qy = px + math.cos(a) * long, py - math.sin(a) * long
        wood(l, [(px, py, w), ((px + qx) / 2 + rnd.uniform(-1, 1), (py + qy) / 2, w * .85), (qx, qy, w * .7)], t, rnd, False)
        l.box(round(qx) - 1, round(qy) - 1, 2, 2, t[3])
        if long > 5:
            go(qx, qy, a + rnd.uniform(.35, .6), long * .7, w * .75)
            go(qx, qy, a - rnd.uniform(.35, .6), long * .7, w * .75)
    for a in (1.1, 1.6, 2.1):
        go(x, y, a, h * .38, 3.4)


def brain(l, x, y, r, t, rnd):
    """Coral-cérebro: meia bola com sulcos."""
    ball(l, x, y, r * 1.3, r, t, rnd, flat=y + 2)
    for j in range(-r + 3, 1, 3):
        half = round(r * 1.3 * math.sqrt(max(0, 1 - (j / r) ** 2))) - 3
        for i in range(-half, half):
            if (i + j * 2) % 9 < 6:
                l.dot(x + i, y + j + round(math.sin(i * .7 + j)), t[0] if i > half * .2 else t[1])


AMPHORA = ['..lmmd..', '..lmmd..', '.l.md.d.', 'l.lmmd.d', 'l.lmmd.d', '.lmmmmd.', 'lmmmmmmd', 'lmmmmmdd', 'lnnnnndd', 'lmmmmmdd',
           'lmmmmmmd', '.lmmmmd.', '.lmmmdd.', '..lmmd..', '..lmmd..', '...md...']


def amphora(l, x, y, t):
    l.rows(AMPHORA, x, y - 16, {'l': t[3], 'm': t[2], 'd': t[1], 'n': t[0]})


def caravel(l, x, y, t, cloth, rnd):
    """Caravela no fundo, tombada para a popa, com as costelas à vista e a vela rasgada."""
    def deck(i):
        k = i / 118
        return y - 26 - round(26 * max(0, k - .7) ** 1 * 1.6 + 15 * max(0, .2 - k) * 3) + round(i * .1)
    # Mastros
    for mx, top, w, lean in ((36, 62, 4, -8), (74, 86, 5, -10)):
        wood(l, [(x + mx, deck(mx) + 8, w), (x + mx + lean * .5, deck(mx) - top * .5, w * .8), (x + mx + lean, deck(mx) - top, w * .55)], t, rnd, False)
    # Velas latinas rasgadas, com a cruz já desbotada
    for ax, ay, size, lean in ((30, -20, 44, 0), (66, -30, 60, 0)):
        ox, oy = x + ax, deck(ax) + ay + 10
        for j in range(size):
            k = j / size
            half0, half1 = -size * .30 + k * 4, size * .42 * k + 4 - 5 * math.sin(k * math.pi)
            for i in range(round(half0 * k), round(half1)):
                tear = k > .72 and (i * 5 + 40) % 13 < (k - .72) * 34
                hole = math.hypot(i - size * .12, j - size * .62) < size * .07 or math.hypot(i + size * .1, j - size * .8) < size * .06
                if tear or hole:
                    continue
                c = cloth[3] if i < half0 * k + 3 else cloth[1] if i > half1 - 4 or (i + j // 3) % 11 == 0 else cloth[2]
                cx, cy = i - 2, j - size * .42
                if size > 50 and (abs(cx) < 2 and abs(cy) < 9 or abs(cy) < 2 and abs(cx) < 8 or abs(cx) in (7, 8) and abs(cy) < 4 or abs(abs(cy) - 9) < 1 and abs(cx) < 4):
                    c = cloth[0]
                l.dot(ox + i, oy - size + j, c)
        wood(l, [(ox - size * .36, oy + 4, 1.6), (ox + 1, oy - size * .55, 2.6), (ox + size * .16, oy - size - 6, 1.4)], t, rnd, False)
    # Casco
    for i in range(119):
        k = i / 118
        top = deck(i)
        keel = y + 4 - round(31 * (max(0, .2 - k) / .2) ** 1.7 + 9 * max(0, k - .85) * 3)
        rib = .34 < k < .6
        for py in range(top, keel):
            d = py - top
            c = t[2]
            if d < 2:
                c = t[3]
            elif d % 6 == 5:
                c = t[0]
            elif d % 6 == 0:
                c = t[3] if k < .6 else t[2]
            elif (i + d // 6 * 23) % 59 == 0:
                c = t[0]
            elif d > 20 or k > .82:
                c = t[1]
            edge = 7 + (i * 7 % 5)
            if rib and edge < d < 25 - (i * 3 % 4):
                c = t[2] if i % 8 < 2 else t[0]
                if i % 8 == 0:
                    c = t[3]
            l.dot(x + i, py, c)
    # Castelo de popa com janelas, e o gurupés
    for i in range(94, 119):
        top = deck(i) - 13
        for d in range(13):
            l.dot(x + i, top + d, t[3] if d < 1 else t[1] if i > 113 or d % 5 == 4 else t[2])
        if i % 4 < 2:
            l.box(x + i, top - 3, 1, 3, t[2])
        l.dot(x + i, top - 4, t[3])
    for i in (98, 106):
        l.box(x + i, deck(i) - 9, 5, 6, t[0])
        l.box(x + i + 2, deck(i) - 9, 1, 6, t[2])
    wood(l, [(x + 3, deck(3) + 6, 4), (x - 26, deck(0) - 16, 1.6)], t, rnd, False)
    # Âncora caída
    ax, ay = x - 22, y - 1
    l.box(ax, ay - 15, 2, 15, t[2])
    l.box(ax - 3, ay - 13, 8, 1, t[3])
    for i in range(-6, 8):
        l.box(ax + i, ay - round(abs(i) ** 1.5 * .4), 1, 2, t[2])


def whale(l, x, y, t):
    """Baleia ao longe, só dois tons acima da água."""
    for i in range(112):
        k = i / 111
        top = 15 * math.sin(math.pi * min(1, k * 1.02) ** .62) ** .8 if 0 < k < .98 else 0
        low = 13 * math.sin(math.pi * k ** .55) ** .9 if 0 < k < 1 else 0
        c = y - 6 * max(0, k - .7) * 4
        for py in range(round(c - top), round(c + low) + 1):
            belly = py > c + low * .35 and k < .6
            line = belly and (py - round(c)) % 3 == 0
            l.dot(x + i, py, t[0] if line else t[2] if belly else t[1])
    for i in range(17):
        for s in (-1, 1):
            yy = y - 8 - i * .8 + (0 if s < 0 else i * .35)
            l.box(x + 107 + (i if s > 0 else round(i * .35)), round(yy), 5 - i // 5, 2, t[1])
    for i in range(22):
        l.box(x + 34 + round(i * .8), y + 7 + i // 2, 7 - i // 4, 1, t[0])
    l.box(x + 13, y + 1, 2, 2, t[0])


def school(l, x, y, many, c, rnd, side=1):
    """Cardume pequeno e distante."""
    for _ in range(many):
        px, py = round(x + rnd.gauss(0, 26)), round(y + rnd.gauss(0, 9))
        for j, row in enumerate(('#..###..', '##.#####', '.#######', '#..###..')):
            l.rows([row if side > 0 else row[::-1]], px, py + j, {'#': c})


def ocean():
    back = Layer(704)
    bands(back, tones('#14effe', '#2be2fb', '#1fd0f6', '#16bbee', '#12a5e0', '#148fcd'), (24, 48, 76, 106, 138), 17)
    rnd = random.Random(4)
    whale(back, 300, 84, tones('#12a5e0', '#17b0e8', '#4fd6f7'))
    school(back, 90, 92, 16, rgb('#0f97d6'), rnd)
    school(back, 560, 66, 20, rgb('#13aee6'), rnd, -1)

    # Ao longe: montes claros, e mais perto a caravela e o arco de pedra
    far = Layer(704)
    rnd = random.Random(9)
    a = tones('#0f86c6', '#1594d4', '#1ea6e1', '#46bfee')
    line = [150 + v for v in wave(704, 6, [(2, 10), (5, 5), (9, 2)])]
    rocks(far, line, a, rnd, 17, (9, 18))
    for x in range(12, 704, 34):
        x += rnd.randrange(-8, 9)
        y = round(line[x % 704]) + 3
        rnd.choice((lambda: fan(far, x, y, rnd.randrange(9, 14), a, rnd), lambda: kelp(far, x, y, rnd.randrange(22, 44), a, rnd),
                    lambda: staghorn(far, x, y, 15, a, rnd)))()
    b = tones('#0b5c9d', '#0f6fb0', '#1786c4', '#35a5d8')
    line = [178 + v for v in wave(704, 14, [(1, 3), (3, 5), (7, 3)])]
    ship = tones('#2a4377', '#48578a', '#6c7599', '#9da6b3')
    cloth = tones('#8a6f9c', '#4f9cc0', '#7cc0d2', '#a9dde0')
    caravel(far, 416, 178, ship, cloth, rnd)
    # Arco de pedra
    for low in (3, 0):
        arc = [math.pi * i / 14 for i in range(15)]
        foliage(far, [(164 - math.cos(v) * 46, 190 - math.sin(v) * 56 + low, 13 + 5 * abs(math.cos(v)), 9 + 4 * abs(math.cos(v)))
                      for v in arc], [b[0]] * 4 if low else b, rnd, 3.2)
    rocks(far, line, b, rnd, 16, (8, 16))
    foliage(far, [(140, 137, 12, 5), (172, 131, 14, 5), (196, 143, 9, 5)], b, rnd, 3)
    for x, h in ((128, 26), (184, 22), (206, 30)):
        kelp(far, x, 150 if x != 184 else 137, h, b, rnd)
    for x, h in ((20, 64), (34, 82), (48, 56), (262, 70), (276, 92), (292, 60), (590, 76), (604, 58), (690, 50)):
        kelp(far, x, round(line[x]) + 4, h, b, rnd)
    for x, r in ((72, 19), (330, 22), (372, 15), (636, 21)):
        fan(far, x, round(line[x]) + 3, r, b, rnd)
    for x in (100, 246, 664):
        staghorn(far, x, round(line[x]) + 4, 24, b, rnd)
    for x in (308, 396, 570):
        amphora(far, x, round(line[x]) + 4, b)
    foliage(far, [(x + rnd.randrange(-6, 7), line[x] + 2, rnd.randrange(6, 11), rnd.randrange(3, 6)) for x in range(0, 704, 23)], b, rnd, 3)

    # Recife da frente, azul fundo com um toque de violeta
    near = Layer(704)
    rnd = random.Random(31)
    n = tones('#062f63', '#0a3f78', '#105390', '#1c72ab')
    v = tones('#2b2f70', '#3d3f88', '#56549f', '#7a78b8')
    g = tones('#07405f', '#0b5473', '#137088', '#2c93a0')
    line = [197 + w for w in wave(704, 23, [(1, 4), (3, 6), (7, 2)])]
    for x, h in ((14, 74), (26, 100), (40, 62), (232, 84), (246, 58), (438, 66), (452, 104), (466, 80), (640, 70), (654, 52)):
        kelp(near, x, round(line[x]) + 5, h, g, rnd)
    for x in (84, 362, 560):
        staghorn(near, x, round(line[x]) + 5, 34, n, rnd)
    for x, r in ((118, 24), (300, 20), (510, 25), (690, 19)):
        fan(near, x, round(line[x]) + 4, r, v if x in (118, 510) else n, rnd)
    rocks(near, line, n, rnd, 17, (9, 17))
    for x in (160, 408, 606):
        tubes(near, x, round(line[x]) + 6, v if x != 408 else g, rnd)
    for x, r in ((196, 13), (332, 11), (484, 12), (584, 10)):
        brain(near, x, round(line[x]) + 4, r, n if x != 332 else v, rnd)
    amphora(near, 270, round(line[270]) + 5, n)
    foliage(near, [(x + rnd.randrange(-6, 7), line[x] + 5, rnd.randrange(6, 11), rnd.randrange(3, 6)) for x in range(0, 704, 21)], n, rnd, 3)
    fade(near, 216, n[0], rnd)
    return {'bg3_back': back.img, 'bg3_1': far.img, 'bg3': near.img}
