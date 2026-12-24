"""O fundo do deserto, em camadas: sol baixo, dunas com um lado à sombra, pirâmides, um oásis e o colosso do pombo.

A luz vem da esquerda. A areia junto ao chão fica clara e calma, para os catos, os pombos e as uvas se lerem bem.
"""
import math
import random

from gm import rgb
from scenery import H, Layer, ball, bands, tones, wave, wood


def dunes(l, line, peaks, t, rnd):
    """Areia: a encosta da esquerda ao sol, a da direita à sombra, com a crista a serpentear até à base."""
    w = l.w
    top = list(line)
    for px, up, wide in peaks:
        for d in range(-wide, round(wide * .8)):
            k = 1 + d / wide if d < 0 else 1 - d / (wide * .8)
            top[(px + d) % w] = min(top[(px + d) % w], line[px % w] - up * k ** 1.25)
    for x in range(w):
        l.box(x, round(top[x]), 1, H, t[1])
    for px, up, wide in sorted(peaks, key=lambda p: p[1]):
        y0, deep = round(top[px % w]), round(up * 1.25)
        a, ph = rnd.uniform(3, 6), rnd.random() * 6
        for j in range(deep):
            k = j / deep
            crest = px + k * wide * .12 + a * k * math.sin(j * .19 + ph)
            far = px + wide * .8 * min(1, k * 1.3) ** .85
            cut = rnd.randrange(0, 4) + max(0, k - .55) * wide * 1.1
            for x in range(round(crest), round(far - cut)):
                if y0 + j >= round(top[x % w]):
                    l.dot(x, y0 + j, t[0])
            # Luz mais forte junto à crista, a desfazer-se em riscos
            long = (1 - k) * wide * .5 + rnd.randrange(0, 5)
            for x in range(round(crest - long), round(crest)):
                if y0 + j >= round(top[x % w]) and (k < .5 or (y0 + j) % 3):
                    l.dot(x, y0 + j, t[2])
            if j % 4 == 2 and k > .12:
                x = round(crest + (far - crest) * rnd.uniform(.1, .5))
                for i in range(rnd.randrange(4, 12)):
                    if x + i < far - cut:
                        l.dot(x + i, y0 + j + (i > 4), t[1])
    for x in range(w):
        if l.get(x, top[x]) == t[1]:
            l.dot(x, round(top[x]), t[2])
    return [round(v) for v in top]


def ripples(l, y0, y1, dark, light, many, rnd):
    """Riscos do vento na areia: curvas compridas e finas."""
    for _ in range(many):
        x, y, long = rnd.randrange(l.w), rnd.randrange(y0, y1), rnd.randrange(10, 34)
        c, bow = rnd.choice((dark, light)), rnd.uniform(1, 3)
        for i in range(long):
            if l.get(x + i, y)[3]:
                l.dot(x + i, round(y - bow * math.sin(math.pi * i / long)), c)


def pyramid(l, x, base, h, t, rnd, door=False):
    """Pirâmide de blocos: face da esquerda ao sol, face da direita à sombra, com pedras que já caíram."""
    for j in range(h):
        row = j // 5
        half = round((row * 5 + 5) * .98)
        edge = x + round(row * 5 * .22)
        y = base - h + j
        for i in range(-half, half + 1):
            lit = x + i < edge
            c = t[3] if lit else t[1]
            joint = (i + (row % 2) * 5 + 200) % 10 == 0
            if j % 5 == 4 or joint:
                c = t[2] if lit else t[0]
            elif j % 5 == 0 and lit:
                c = t[4]
            elif ((i + (row % 2) * 5 + 200) // 10 * 7 + row * 5) % 11 == 0:
                c = t[2] if lit else t[0]
            if (row * 7 + (1 if i > 0 else 0)) % 9 == 4 and half - abs(i) < 4 and j % 5 < 3:
                continue
            l.dot(x + i, y, c)
    if door:
        for j in range(11):
            l.box(x - 16 - min(3, j), base - 25 + j, 7 + 2 * min(3, j), 1, t[0])
        l.box(x - 17, base - 22, 9, 16, rgb('#5d3a3a'))
        l.box(x - 17, base - 22, 2, 16, rgb('#7d4a3c'))


def palm(l, x, y, h, bend, bark, leaf, rnd):
    top = (x + bend, y - h)
    wood(l, [(x, y + 1, 3.4), (x + bend * .25, y - h * .5, 2.4), (*top, 2)], bark, rnd, False)
    for j in range(2, h, 3):
        k = j / h
        l.dot(round(x + bend * (k * .3 if k < .5 else k * k)), y - j, bark[0])
    for a, long, lift in ((-1, 13, 3), (1, 13, 3), (-.9, 10, 8), (.9, 10, 8), (-.5, 9, 11), (.45, 9, 11), (-.75, 11, -1), (.75, 11, -1)):
        long = round(long * h / 26)
        for i in range(long):
            k = i / long
            px, py = round(top[0] + a * i), round(top[1] - lift * h / 26 * 2.2 * k * (1 - k) * 1.5 + 9 * h / 26 * k * k)
            c = leaf[3] if a < 0 and lift > 0 else leaf[2]
            l.dot(px, py, c)
            for d in range(1, max(1, round(3.4 * (1 - abs(k - .45) * 1.6)))):
                l.dot(px, py + d, leaf[1] if d < 2 else leaf[0])
    l.box(round(top[0]) - 1, round(top[1]) + 1, 3, 2, bark[0])


CAMEL = ['...........hh.', '..........hhhh', '...bb....bh...', '..bbbb..bb....', '.bbrrbbbbb....', 'bbbrrbbbb.....',
         'b.bbbbbb......', '..b.b.b.......', '..b.b.b.......', '..b.b.b.......']


def tent(l, x, y, rnd):
    """Tenda às riscas, com a entrada aberta."""
    a, b, d, dark = tones('#c97b5f', '#f3dfae', '#a35a4e', '#5d3a3a')
    for j in range(18):
        half = round(2 + j * .95 + (j / 18) ** 3 * 3)
        for i in range(-half, half + 1):
            u = i / max(1, half)
            c = (a if int((u + 1) * 3.49) % 2 else b)
            if u > .3 and c == a:
                c = d
            elif u > .3:
                c = rgb('#d9bd8c')
            l.dot(x + i, y - 18 + j, c)
        if j > 6:
            m = round((j - 6) * .42)
            l.box(x - 3 - m // 2, y - 18 + j, m, 1, dark)
    l.box(x, y - 22, 1, 5, dark)
    l.box(x + 1, y - 22, 4, 2, a)


def oasis(l, x, y, bark, leaf, rnd):
    water, deep, shine, edge = tones('#4fb3a8', '#35918f', '#b9ecc9', '#c98a4a')
    for j in range(-6, 7):
        half = round(44 * math.sqrt(1 - (j / 7) ** 2)) + (j * 5) % 4
        l.box(x - half - 2, y + j, 2 * half + 5, 1, edge if j < 0 else rgb('#fbdc95'))
        for i in range(-half, half + 1):
            c = deep if j < -3 else water
            if (i // 6 + j * 3) % 8 == 0 and j > -4:
                c = shine
            l.dot(x + i, y + j, c)
    for px in list(range(-44, -30, 2)) + list(range(28, 46, 2)):
        h = rnd.randrange(4, 9)
        l.box(x + px, y - h, 1, h + 2, leaf[1] if px % 4 else leaf[2])
        l.dot(x + px + 1, y - h - 1, leaf[3])
    palm(l, x - 38, y - 1, 30, -7, bark, leaf, rnd)
    palm(l, x - 29, y - 4, 22, 6, bark, leaf, rnd)
    palm(l, x + 40, y + 1, 34, 8, bark, leaf, rnd)
    palm(l, x + 50, y - 2, 21, 9, bark, leaf, rnd)


def colossus(l, x, base, t, rnd):
    """Um pombo com toucado de faraó, talhado na rocha e meio enterrado: os pombos do jogo já mandaram aqui."""
    blue, blue_d, gold, gold_d = tones('#5f9a92', '#477a7a', '#f4c766', '#cf8f45')
    dark, s = rgb('#5d3a3a'), t[:4]
    # Cauda em leque, atrás, a descair
    for n, (dy, long) in enumerate(((0, 40), (6, 37), (12, 32))):
        for i in range(long):
            y = base - 35 + dy + round(i * .42)
            l.box(x + 44 + i, y, 1, 6, t[2] if n == 0 else t[1])
            l.dot(x + 44 + i, y, t[4] if n == 0 else t[3])
            l.dot(x + 44 + i, y + 5, t[0])
    # Corpo gordo e peito para a frente
    ball(l, x + 27, base - 22, 35, 25, s, rnd)
    ball(l, x + 2, base - 24, 25, 27, s, rnd)
    # Asa fechada: contorno, três filas de penas e as compridas a apontar à cauda
    for i in range(62):
        k = i / 61
        a, b = base - 42 + round(20 * k), base - 42 + round(20 * k + 27 * math.sin(math.pi * k ** .75) ** .7)
        for y in range(a, b):
            row = (y - a) // 7
            u = (i + row * 4) % 9
            c = t[3] if row == 0 else t[2] if row < 3 else t[1]
            if (y - a) % 7 == 6 - (u > 5) or u == 8 and (y - a) % 7 > 1:
                c = t[0]
            elif (y - a) % 7 == 0:
                c = t[4] if k < .7 else t[3]
            l.dot(x + 15 + i, y, c)
        l.dot(x + 15 + i, a - 1, t[4])
        l.dot(x + 15 + i, b, t[0])
    # Pescoço e toucado às riscas, a cair para trás do ombro
    for j in range(44):
        a = round(x - 8 - min(7, max(0, j - 16) * .35) + max(0, 8 - j) * 1.2)
        b = round(x + 17 + min(13, j * .45) - max(0, 9 - j) ** 1.3)
        for px in range(a, b):
            stripe = (j + round((px - x) * .35)) // 4 % 2
            shade = px > x + 14 + j * .15
            l.dot(px, base - 86 + j, (blue_d if shade else blue) if stripe else (gold_d if shade else gold))
        if a < b:
            l.dot(b, base - 86 + j, t[0])
            l.dot(a, base - 86 + j, t[0])
    # Cabeça redonda, bico curto com a carúncula, e o olho espantado dos pombos
    ball(l, x - 5, base - 70, 15, 15, s, rnd)
    l.box(x - 15, base - 84, 23, 3, gold)
    l.box(x - 16, base - 81, 24, 1, gold_d)
    for j, (a, n) in enumerate(((-15, 2), (-16, 4), (-16, 5), (-15, 4))):
        l.box(x + a, base - 92 + j * 2, n, 2, gold if j < 3 else gold_d)
    for j, (a, n) in enumerate(((-24, 6), (-26, 9), (-28, 11), (-29, 12), (-29, 5), (-28, 3), (-25, 7), (-23, 5))):
        l.box(x + a, base - 72 + j, n, 1, gold if j < 3 else gold_d if j < 6 else t[0])
    ball(l, x - 19, base - 73, 4.5, 3.5, [t[2], t[3], t[4], t[4]], rnd)
    for r, c in ((5.4, t[0]), (4.4, t[4]), (2, dark)):
        for y in range(-6, 7):
            for i in range(-6, 7):
                if math.hypot(i, y) <= r:
                    l.dot(x - 7 + i, base - 72 + y, c)
    l.dot(x - 8, base - 73, t[4])
    # Colar largo de pedras
    for i in range(-25, 12):
        y = base - 37 + round(9 * math.sqrt(max(0, 1 - ((i + 7) / 19) ** 2)))
        if l.get(x + i, y) in t:
            for d, c in ((0, gold), (1, gold), (2, blue if i % 5 < 3 else gold_d), (3, blue_d if i % 5 < 3 else gold_d), (4, t[0])):
                l.dot(x + i, y + d, c)
    # Rachas
    for cx, cy, long, d in ((x - 9, base - 22, 12, 1), (x - 16, base - 30, 8, 1), (x + 3, base - 66, 7, -1)):
        for i in range(long):
            l.dot(cx + (i // 2) * d + (i % 3 == 0), cy + i, t[0])
    # A areia que o vento amontoou à volta
    sand, light = tones('#f7c274', '#fddc97')
    for px in range(x - 44, x + 96):
        y = base - 6 - round(5 * math.sin((px - x) * .05 + 1.2) + 2 * math.sin(px * .16))
        l.box(px, y, 1, base + 8 - y, sand)
        l.box(px, y, 1, 2 if px % 5 else 1, light)


def cloud(l, x, y, size, t, rnd):
    """Nuvem com a base direita, clara no topo e com sombra fria por baixo."""
    puffs = [(0, 0, 1), (-.95, .25, .62), (.95, .2, .7), (-1.65, .5, .4), (1.75, .48, .45), (.42, -.28, .75), (-.45, -.12, .7)]
    for dx, dy, k in puffs:
        ball(l, x + dx * size, y + dy * size, size * k * 1.15, size * k * .85, t, rnd, flat=y + size * .55)
    base = round(y + size * .55)
    for i in range(round(size * 5)):
        px = round(x - size * 2.5 + i)
        if l.get(px, base)[3] and i % 9 < 7:
            l.box(px, base - 1, 1, 2, t[0])


def desert():
    back = Layer(704)
    bands(back, tones('#2b7585', '#3d9294', '#62b09f', '#9accaa', '#d5deac', '#fbe7a8'), (26, 50, 74, 94, 112), 5)
    sx, sy = 372, 103
    glow, sun, core = tones('#f1e5a9', '#ffe9a0', '#fff8d2')
    for r, c in ((38, glow), (25, sun), (20, core)):
        for j in range(-r, r + 1):
            half = round(math.sqrt(r * r - j * j))
            if r == 38 and (j % 4 == 0 or abs(j) > 27 and j % 2 == 0):
                continue
            back.box(sx - half, sy + j, 2 * half + 1, 1, c)

    # Mesas e dunas muito longe, rosadas pelo ar quente
    far = Layer(704)
    rnd = random.Random(12)
    mesa = tones('#cf7f62', '#dc9470', '#eaaa7c', '#f5c08a')
    for x, w, h in ((40, 58, 30), (92, 26, 20), (318, 34, 24), (470, 74, 34), (534, 30, 22), (640, 40, 26)):
        for j in range(h + 30):
            slope = max(0, j - h * .55) * .9
            a, b = round(x - w / 2 - slope + (j // 6 % 2)), round(x + w / 2 + slope - (j // 7 % 2))
            for px in range(a, b):
                k = (px - a) / (b - a)
                c = mesa[2] if k < .55 else mesa[0] if k > .72 else mesa[1]
                if j < 2 or k < .06:
                    c = mesa[3]
                elif j % 8 in (5, 6) and (px // 7 + j // 8) % 4:
                    c = mesa[1] if k < .55 else mesa[0]
                elif (px * 5 + (j // 9) * 3) % 13 == 0 and j < h:
                    c = mesa[0]
                far.dot(px, 128 - h + j, c)
    d = tones('#d9794f', '#ea9a5c', '#f6b873')
    line = [138 + v for v in wave(704, 3, [(2, 3), (5, 2)])]
    dunes(far, line, [(20, 20, 60), (130, 24, 70), (232, 17, 50), (345, 13, 50), (425, 24, 66), (520, 15, 50), (612, 26, 72)], d, rnd)

    # Dunas do meio com as coisas que o olho apanha
    mid = Layer(704)
    rnd = random.Random(7)
    s = tones('#e79a53', '#f5b768', '#fdd58c')
    stone = tones('#b4683f', '#cf8450', '#e09a5c', '#f0b872', '#fbd792')
    line = [164 + v for v in wave(704, 8, [(1, 3), (3, 3)])]
    pyramid(mid, 246, 168, 50, stone, rnd)
    pyramid(mid, 168, 172, 75, stone, rnd, True)
    pyramid(mid, 104, 170, 30, stone, rnd)
    sand = dunes(mid, line, [(40, 38, 82), (330, 34, 76), (455, 24, 60), (676, 26, 66)], s, rnd)
    ripples(mid, 172, 206, s[0], s[2], 46, rnd)
    # Caravana na crista
    for k in range(4):
        mid.rows(CAMEL, 392 + k * 20, max(sand[394 + k * 20:402 + k * 20]) - 9, dict(b=rgb('#a86444'), h=rgb('#a86444'), r=rgb('#5f9a92' if k % 2 else '#c25a52')))
    colossus(mid, 556, 172, stone, rnd)
    # Areia da frente, clara, com o carreiro
    front, front_d, front_l = tones('#fbcf86', '#eeb065', '#fee3a6')
    path = [177 + v for v in wave(704, 21, [(2, 4), (5, 2)])]
    for x in range(704):
        y = round(path[x])
        mid.box(x, y, 1, H, front)
        mid.box(x, y, 1, 2, front_l)
        mid.box(x, y - 2, 1, 2, front_d)
        if x % 11 < 7:
            mid.dot(x, y - 3, front_d)
    ripples(mid, 183, 228, front_d, front_l, 70, rnd)
    bark = tones('#8a5038', '#a86a42', '#c98a4f', '#e6ae68')
    leaf = tones('#2d6b56', '#3b8762', '#57a368', '#8dc274')
    oasis(mid, 356, 184, bark, leaf, rnd)
    tent(mid, 428, 186, rnd)
    for x, h, b in ((58, 27, -7), (72, 19, 6), (268, 24, -6), (488, 21, 5), (650, 29, -7), (664, 20, 6)):
        palm(mid, x, round(path[x]) + 6, h, b, bark, leaf, rnd)
    # Colunas partidas de um templo
    for x, h in ((206, 17), (219, 26), (232, 11)):
        y = round(path[x]) + 5
        mid.box(x - 4, y - 2, 10, 3, stone[2])
        mid.box(x - 4, y - 2, 10, 1, stone[4])
        for i, n in enumerate((3, 4, 2, 3, 2, 1, 0)):
            mid.box(x - 2 + i, y - h + (i * 3 % 4 if h != 26 else 0), 1, h - 2 - (i * 3 % 4 if h != 26 else 0), stone[n])
        if h == 26:
            mid.box(x - 5, y - h - 3, 12, 3, stone[3])
            mid.box(x - 5, y - h - 3, 12, 1, stone[4])
            mid.box(x - 4, y - h, 10, 1, stone[0])

    cover = Layer(704)
    rnd = random.Random(2)
    c = tones('#5fa9a3', '#8ccbb5', '#c3e4c2', '#f3f5d2')
    for x, y, size in ((60, 18, 17), (170, 44, 9), (262, 14, 21), (352, 50, 8), (420, 20, 15), (520, 8, 23), (610, 46, 10), (668, 14, 13)):
        cloud(cover, x, y, size, c, rnd)
    return {'bg2_back': back.img, 'bg2_1': far.img, 'bg2': mid.img, 'bg2_cover': cover.img}
