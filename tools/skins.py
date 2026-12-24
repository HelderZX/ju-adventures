"""Fatos da Julia, feitos por cima dos desenhos originais de correr, saltar e nadar.

    python3 tools/skins.py

Escreve origem/fatos/<fato>_<movimento>.png: uma tira por movimento, com os quadros na mesma ordem do original.
Cada quadro tem a margem PAD à volta do desenho original, para caberem chapéus e capas; a origem do sprite
passa a ser a original mais PAD. O tom de pele nunca muda; só a máscara de mergulho e a mascarilha tapam a cara.
"""
import math
import os

from PIL import Image

from gm import ROOT, frames

OUT = os.path.join(ROOT, 'origem/fatos')
PAD = 12
MOVES = ['player_run', 'player_jump', 'player_swim']
INK = '#131313'


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def lookup(groups):
    return {rgb(c): n for n, cs in enumerate(groups) for c in cs.split()}


# Do mais escuro ao mais claro
TOP = lookup(['#7a09b3', '#971dbf #93388f #9f3a9b', '#b335cc #8627e6', '#db3ffd #dc54e1', '#e765f9 #f389f5'])
SHORTS = lookup(['#0069aa', '#007fc2', '#0098dc'])
SKIN = lookup(['#8a4836', '#a25d42 #a35b40', '#bc724e #bf6f4a', '#d3865a'])
HAIR = lookup(['#131313', '#1b1b1b', '#272727', '#3d3d3d'])
SHOE = lookup(['#858585', '#b4b4b4'])


def blobs(points):
    left, out = set(points), []
    while left:
        todo, blob = [left.pop()], set()
        while todo:
            x, y = todo.pop()
            blob.add((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1), (x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1)):
                if q in left:
                    left.remove(q)
                    todo.append(q)
        out.append(blob)
    return out


class Frame:
    """Um quadro, com cada pixel atribuído a uma parte do corpo."""

    def __init__(self, img, move, n):
        self.n, self.swim = n, move == 'player_swim'
        self.img = Image.new('RGBA', (img.width + 2 * PAD, img.height + 2 * PAD))
        self.img.paste(img, (PAD, PAD))
        self.px = self.img.load()
        px = {(x, y): self.px[x, y][:3] for y in range(self.img.height) for x in range(self.img.width) if self.px[x, y][3]}
        self.solid = set(px)
        pick = lambda table: {p: table[c] for p, c in px.items() if c in table}
        self.shorts = pick(SHORTS)
        sx = sum(x for x, _ in self.shorts) / len(self.shorts)
        sy = sum(y for _, y in self.shorts) / len(self.shorts)
        # A cara é a mancha de pele que está mais acima (a nadar, a que está mais à direita e acima)
        skin = pick(SKIN)
        face = min((b for b in blobs(skin) if len(b) > 14), key=lambda b: min(y for _, y in b))
        top_y = min(y for _, y in face)
        self.face = {p for p in face if p[1] < top_y + 10}
        self.l, self.r = min(x for x, _ in self.face), max(x for x, _ in self.face)
        self.t, self.b = top_y, max(y for _, y in self.face)
        beyond = (lambda p: p[0] < sx) if self.swim else (lambda p: p[1] > sy)
        self.legs = {p: s for p, s in skin.items() if p not in self.face and beyond(p)}
        self.arms = {p: s for p, s in skin.items() if p not in self.face and p not in self.legs}
        self.top, self.shoes = {}, pick(SHOE)
        self.shoes = {p: s for p, s in self.shoes.items() if beyond(p)}
        for blob in blobs(pick(TOP)):
            cx, cy = sum(x for x, _ in blob) / len(blob), sum(y for _, y in blob) / len(blob)
            into = self.shoes if beyond((cx, cy)) and (self.swim or cy > sy + 1) else self.top
            for p in blob:
                into[p] = TOP[px[p]]
        # O cabelo confunde-se com o contorno do corpo: conta só o que fica à altura da cabeça
        self.hair = {p: s for p, s in pick(HAIR).items() if p[1] <= self.b + (3 if self.swim else 8) and p not in self.face}
        self.edge = {p for p in self.solid if any(q not in self.solid for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)))}
        self.crown = min(y for _, y in self.solid)

    def put(self, x, y, c, a=255):
        if 0 <= x < self.img.width and 0 <= y < self.img.height:
            self.px[x, y] = rgb(c) + (a,)

    def paint(self, part, ramp, keep=()):
        """Troca a cor de uma parte, mantendo a luz e a sombra do original."""
        for p, s in part.items():
            if p not in keep:
                self.put(*p, ramp[min(s, len(ramp) - 1)])

    def stamp(self, rows, x, y, colors):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != '.':
                    self.put(x + i, y + j, colors[c])

    def behind(self, shape):
        """Pinta {ponto: cor} por trás do corpo, com contorno."""
        for (x, y) in shape:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in shape and q not in self.solid:
                    self.put(*q, INK)
        for p, c in shape.items():
            if p not in self.solid:
                self.put(*p, c)



# ---------- Peças ----------

SAFARI = ['......kkkkkkk......',
          '....kkLLLBBBSkk....',
          '....kLLBBBBBBSk....',
          '....kLBBBBBBBSk....',
          '....kRRRRRRRRRk....',
          '.kkkkrrrrrrrrrkkkk.',
          'kLLLLBBBBBBBBBBSSSk',
          '.kkkkkkkkkkkkkkkkk.']

PIRATE = ['.......kkkkkk......',
          '..kk..kBBBBBBk..kk.',
          '.kGBkkBBWWWWBBkkBGk',
          '.kGBBBBBWkWkBBBBBGk',
          '..kGBBBBWWWWBBBBGk.',
          '...kGGBBBWWBBBGGk..',
          '....kkGGGGGGGGkk...',
          '......kkkkkkkk.....']

WITCH = ['...kkk.............',
         '..kLBBkk...........',
         '..kkkBBBk..........',
         '.....kLBBk.........',
         '.....kLBBBk........',
         '....kLBBYBBk.......',
         '....kLBYYYBBk......',
         '...kLBBBYBBBSk.....',
         '...kGGGGGGGGGk.....',
         '.kkkggggggggggkkk..',
         'kLLLBBBBBBBBBBBSSk.',
         '.kkkkkkkkkkkkkkkk..']

BOLT = ['.YY', 'YY.', '.YY', '.Y.']


def hat(f, rows, colors, drop=0, dx=0):
    """Assenta um chapéu com a aba logo acima dos olhos."""
    f.stamp(rows, (f.l + f.r) // 2 - 9 + dx, f.t + 2 - len(rows) + drop, {'k': INK, **colors})


def around_face(f):
    """O cabelo sem os olhos nem o contorno do corpo."""
    inside = lambda p: f.l <= p[0] <= f.r and f.t <= p[1] <= f.b
    limit = f.b + (3 if f.swim else 6)
    return {p: s for p, s in f.hair.items() if not inside(p) and p not in f.edge and p[1] <= limit and (f.swim or f.l - 5 <= p[0] <= f.r + 4)}


def middle(part):
    xs, ys = [x for x, _ in part], [y for _, y in part]
    return round(sum(xs) / len(xs)), round(sum(ys) / len(ys))


# Fatos inteiros: as pernas e as mangas levam a cor do tecido
def suit(f, ramp):
    f.paint(f.top, ramp)
    f.paint(f.shorts, ramp[1:])
    f.paint(f.legs, ramp[:4])


def exploradora(f):
    f.paint(f.top, ['#8f563b', '#bf8a54', '#d9b172', '#e8c98c', '#f6e2ae'])
    f.paint(f.shorts, ['#1e4a3c', '#33663f', '#4a8048'])
    f.paint(f.shoes, ['#4a2f1f', '#6b442b', '#6b442b', '#8a5a38', '#8a5a38'])
    # Lenço ao pescoço
    for i in range(5):
        f.put(f.l + 1 + i, f.b + 1, '#ea323c')
    f.put(f.l + 2, f.b + 2, '#c42430'), f.put(f.l + 3, f.b + 2, '#c42430')
    hat(f, SAFARI, {'L': '#f6e2ae', 'B': '#e0be82', 'S': '#bf8a54', 'R': '#ea323c', 'r': '#891e2b'})


def mergulhadora(f):
    suit(f, ['#0c2e44', '#134c5c', '#1b6a7a', '#1b6a7a', '#2a8c99'])
    # Faixa laranja a meio do fato
    cx, cy = middle(f.top)
    for p in f.top:
        if (p[0] in (cx, cx + 1)) if f.swim else (p[1] == cy):
            f.put(*p, '#ffa214')
    f.paint(f.shoes, ['#ed7614', '#ffa214', '#ffc825', '#ffc825', '#ffeb57'])
    # Máscara e tubo
    y = f.t + 2
    for x in range(f.l - 5, f.l):
        if (x, y + 1) in f.solid:
            f.put(x, y + 1, '#ed7614')
    for x in range(f.l, f.r + 2):
        for j in range(5):
            border = x in (f.l, f.r + 1) or j in (0, 4)
            if border:
                f.put(x, y - 1 + j, '#ffa214' if j < 4 else '#ed7614')
            elif (x + j) % 6 == 1:
                f.put(x, y - 1 + j, '#d5fdff')
            elif rgb(INK) != f.px[x, y - 1 + j][:3]:
                f.put(x, y - 1 + j, '#6fe3f2')
    x = f.l - 4
    for j in range(-9, 5):
        f.put(x - 1, y + j, INK), f.put(x + 2, y + j, INK)
        f.put(x, y + j, '#ffeb57' if j < -5 else '#ffa214'), f.put(x + 1, y + j, '#ffc825' if j < -5 else '#ed7614')
    f.put(x, y - 10, INK), f.put(x + 1, y - 10, INK)
    f.put(x, y + 5, INK), f.put(x + 1, y + 5, INK)


def capuchinho(f):
    f.paint(f.top, ['#92a1b9', '#c7cfdd', '#ffffff', '#ffffff', '#ffffff'])
    f.paint(f.shorts, ['#571c27', '#891e2b', '#c42430'])
    f.paint(f.shoes, ['#272727', '#5d2c28', '#5d2c28', '#8a4836', '#8a4836'])
    near = lambda p: any((p[0] + i, p[1] + j) in f.face for i in (-1, 0, 1) for j in (-1, 0, 1))
    hood = {p: s for p, s in around_face(f).items() if not near(p)}
    f.paint(hood, ['#891e2b', '#c42430', '#ea323c', '#ff5a5a'])
    # Fivela do capuz
    f.put(f.l + 3, f.b + 1, '#ffeb57'), f.put(f.l + 4, f.b + 1, '#ffa214')
    # O bico do capuz
    x, y = f.l - 2, f.crown
    f.stamp(['kkk..', 'kRRkk', '.kRRR'] if not f.swim else ['.kk.', 'kRRk', 'kRRk'], x, y - 2, {'k': INK, 'R': '#ea323c'})


def astronauta(f):
    suit(f, ['#92a1b9', '#b4bfd2', '#dfe6f0', '#f4f7fb', '#ffffff'])
    f.paint({p: s for p, s in f.arms.items()}, ['#92a1b9', '#b4bfd2', '#dfe6f0', '#ffffff'])
    f.paint(f.shoes, ['#ed7614', '#ffa214', '#ed7614', '#ffa214', '#ffa214'])
    f.paint(f.shorts, ['#ed7614', '#ffa214', '#ffa214'])
    cx, cy = middle(f.top)
    f.stamp(['ab', 'cd'], cx, cy, {'a': '#ea323c', 'b': '#0098dc', 'c': '#ffc825', 'd': '#33984b'})
    # Capacete: o cabelo que ficava de fora apanha-se lá dentro
    ox, oy, r = (f.l + f.r) / 2 - .5, (f.t + f.b) / 2 - .5, 9.6
    for p in list(f.hair):
        if (p[0] - ox) ** 2 + (p[1] - oy) ** 2 > r * r and p not in f.top and (p[0] < f.l - 5 or p[0] > f.r + 3 or p[1] < f.b):
            f.px[p] = (0, 0, 0, 0)
    for y in range(int(oy - 13), int(oy + 14)):
        for x in range(int(ox - 13), int(ox + 14)):
            d = ((x - ox) ** 2 + (y - oy) ** 2) ** .5
            if d <= r:
                if f.px[x, y][3] == 0:
                    f.put(x, y, '#7fd3ee', 150)
            elif d <= r + 1:
                f.put(x, y, '#ffffff' if x + y < ox + oy else '#c7cfdd')
            elif d <= r + 2:
                f.put(x, y, INK)
    for q in ((-6, -5), (-5, -6), (-6, -4), (-4, -7), (-7, -3)):
        f.put(round(ox + q[0]), round(oy + q[1]), '#ffffff')


def pirata(f):
    # Riscas ao longo do corpo: deitadas a correr, em pé a nadar
    for p, s in f.top.items():
        red = (p[0] if f.swim else p[1]) // 2 % 2
        f.put(*p, (['#571c27', '#891e2b', '#c42430', '#ea323c', '#ea323c'] if red else ['#92a1b9', '#c7cfdd', '#ffffff', '#ffffff', '#ffffff'])[s])
    f.paint(f.shorts, ['#1a1932', '#2a2f4e', '#424c6e'])
    f.paint(f.shoes, ['#3a2218', '#5d2c28', '#5d2c28', '#8a4836', '#8a4836'])
    hat(f, PIRATE, {'B': '#2a2f4e', 'G': '#ffc825', 'W': '#ffffff'})


def feiticeira(f):
    f.paint(f.top, ['#1a1932', '#2a2f4e', '#3b3f77', '#4b52a0', '#6b74cf'])
    f.paint(f.shorts, ['#1a1932', '#2a2f4e', '#3b3f77'])
    for p, s in f.legs.items():
        f.put(*p, ('#ffa214' if s > 1 else '#ed7614') if (p[0] if f.swim else p[1]) % 2 else '#1a1932')
    f.paint(f.shoes, ['#131313', '#272727', '#272727', '#3d3d3d', '#3d3d3d'])
    cx, cy = middle(f.top)
    f.put(cx, cy, '#ffeb57'), f.put(cx + 1, cy + 1, '#ffc825')
    hat(f, WITCH, {'L': '#6b74cf', 'B': '#3b3f77', 'S': '#2a2f4e', 'Y': '#ffeb57', 'G': '#ffc825', 'g': '#ed7614'})


def minhota(f):
    f.paint(f.top, ['#92a1b9', '#c7cfdd', '#ffffff', '#ffffff', '#ffffff'])
    # Colete preto e vermelho, com o ouro ao peito
    cx, cy = middle(f.top)
    for p in f.top:
        if abs(p[0] - cx) <= (3 if f.swim else 2) and p[1] > f.b + 1:
            f.put(*p, '#272727' if (p[0] + p[1]) % 3 else '#c42430')
    for i, j in ((1, 1), (2, 2), (3, 2), (4, 2), (5, 1), (3, 3), (3, 4)):
        f.put(f.l + i, f.b + j, '#ffc825' if j < 4 else '#ffeb57')
    # Saia de riscas: um pouco mais comprida do que os calções
    skirt = dict(f.shorts)
    for (x, y) in f.shorts:
        for q in (((x - 1, y), (x - 2, y)) if f.swim else ((x, y + 1), (x, y + 2))):
            if q in f.legs:
                skirt[q] = 1
    for p, s in skirt.items():
        k = (p[1] if f.swim else p[0]) % 4
        f.put(*p, '#ffc825' if k == 0 else '#33984b' if k == 2 else ('#c42430' if s else '#891e2b'))
    f.paint(f.shoes, ['#131313', '#3d3d3d', '#272727', '#3d3d3d', '#3d3d3d'])
    # Lenço de flores
    scarf = {p: s for p, s in around_face(f).items() if p[1] <= f.t + 1 + max(0, f.l - 1 - p[0]) // 2}
    f.paint(scarf, ['#891e2b', '#c42430', '#c42430', '#ea323c'])
    for p in scarf:
        i, j = p[0] - f.l, p[1] - f.t
        if (i * 2 + j * 3) % 11 == 0:
            f.put(*p, '#ffeb57')
        elif (i * 2 + j * 3) % 11 == 2:
            f.put(*p, '#5ac54f')


def heroina(f):
    f.paint(f.top, ['#0c2e6e', '#0f4aa0', '#1a63cc', '#2f7ee6', '#58a0ff'])
    f.paint(f.legs, ['#0c2e6e', '#0f4aa0', '#1a63cc', '#1a63cc'])
    f.paint(f.shorts, ['#ed7614', '#ffa214', '#ffc825'])
    f.paint(f.shoes, ['#ed7614', '#ffa214', '#ffa214', '#ffc825', '#ffc825'])
    cx, cy = middle(f.top)
    f.stamp(BOLT, cx - 1, cy - 2, {'Y': '#ffeb57'})
    # Mascarilha
    for x in range(f.l, f.r + 1):
        for y in (f.t + 1, f.t + 2, f.t + 3, f.t + 4):
            if (x, y) in f.face and not (y == f.t + 4 and x in (f.l + 2, f.l + 3)):
                f.put(x, y, '#ffc825' if y < f.t + 4 else '#ffa214')
    # Capa ao vento, a ondular de quadro para quadro
    shape = {}
    if f.swim:
        x0, y0, size = f.l - 4, f.b + 1, 19
        for i in range(size):
            wave = math.sin(i / 3.2 - f.n * math.tau / 10) * i / 9
            for j in range(4 + i // 5):
                shape[(x0 - i, round(y0 - 3 - i / 5 + wave) + j)] = '#ffa214' if j > 2 + i // 7 or (i + f.n) % 7 == 0 else '#ffc825'
    else:
        x0, y0 = f.l - 1, f.b + 2
        for i in range(15):
            wave = math.sin(i / 2.6 - f.n * math.tau / 8) * i / 8
            for j in range(6 + i // 2):
                shape[(x0 - i, round(y0 + i / 4 + wave) + j)] = '#ed7614' if (i + f.n) % 6 == 0 else '#ffa214' if j > 3 + i // 3 else '#ffc825'
    f.behind(shape)


SKINS = [exploradora, mergulhadora, capuchinho, astronauta, pirata, feiticeira, minhota, heroina]


def dressed(skin, move):
    out = []
    for n, img in enumerate(frames(move)):
        f = Frame(img, move, n)
        if skin:
            skin(f)
        out.append(f.img)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for skin in SKINS:
        for move in MOVES:
            imgs = dressed(skin, move)
            w, h = imgs[0].size
            strip = Image.new('RGBA', (w * len(imgs), h))
            for n, img in enumerate(imgs):
                strip.paste(img, (n * w, 0))
            strip.save(f'{OUT}/{skin.__name__}_{move[7:]}.png', optimize=True)


if __name__ == '__main__':
    main()
