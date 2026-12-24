"""Fatos da Julia, feitos por cima dos desenhos originais de correr, saltar e nadar.

    python3 tools/skins.py

Escreve origem/fatos/<fato>_<movimento>.png: uma tira por movimento, com os quadros na mesma ordem do original.
Cada quadro tem a margem PAD à volta do desenho original, para caberem chapéus e capas; a origem do sprite
passa a ser a original mais PAD. A cara e o tom de pele nunca mudam.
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

def around_face(f, gap=0):
    """O cabelo sem os olhos nem o contorno do corpo; gap deixa uma franja à volta da cara."""
    inside = lambda p: f.l - gap <= p[0] <= f.r + gap and f.t - gap <= p[1] <= f.b
    limit = f.b + (3 if f.swim else 6)
    return {p: s for p, s in f.hair.items() if not inside(p) and p not in f.edge and p[1] <= limit and (f.swim or f.l - 5 <= p[0] <= f.r + 4)}


def middle(part):
    xs, ys = [x for x, _ in part], [y for _, y in part]
    return round(sum(xs) / len(xs)), round(sum(ys) / len(ys))


def grow(points, n):
    out = set(points)
    for _ in range(n):
        out |= {q for x, y in out for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))}
    return out


def outline(f, points):
    for x, y in points:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in points:
                f.put(*q, INK)


# ---------- Fatos: a Julia mascarada do que encontra pelo caminho ----------

def cacto(f):
    green = ['#1e6f50', '#29834d', '#33984b', '#47af4d', '#5ac54f']
    hood = around_face(f)
    for part in (f.top, f.shorts, f.legs, hood):
        f.paint(part, green)
        # As nervuras e os picos do cacto do deserto
        for (x, y) in part:
            along, across = (x, y) if f.swim and part is not hood else (y, x - f.l)
            if across % 4 == 1:
                f.put(x, y, '#1e6f50')
            elif across % 4 == 3 and along % 4 == across // 4 % 2 * 2:
                f.put(x, y, '#d9f2a0')
    f.paint(f.shoes, ['#c8743c', '#e9914c', '#e9914c', '#edab50', '#fac67d'])
    # Um braço de cacto a sair do capuz e a flor
    x, y = (f.l - 9, f.t - 2)
    f.stamp(['.kkk..', 'kLGk..', 'kGGk..', 'kGGGkk', '.kGGGD', '..kkkk'], x, y - 1, {'k': INK, 'G': '#33984b', 'L': '#5ac54f', 'D': '#29834d'})
    f.stamp(['.kkk.', 'kPWPk', 'kWYWk', 'kPWPk', '.kkk.'], f.l + 1, f.crown - 3, {'k': INK, 'P': '#e0407b', 'W': '#ff8fb8', 'Y': '#ffeb57'})


def pombo(f):
    grey = ['#3d3d3d', '#4d4d4d', '#5d5d5d', '#707070', '#858585']
    # Asas por trás, a bater
    up = math.sin(f.n * math.tau / (10 if f.swim else 8))
    x0, y0 = middle(f.top)
    shape = {}
    for i in range(18):
        rise = round(up * i * .5)
        tall = (9, 9, 9, 9, 9, 9, 9, 9, 8, 8, 8, 7, 7, 6, 5, 5, 4, 2)[i]
        for j in range(tall):
            # As duas barras escuras que os pombos têm na asa
            bar = i in (8, 9, 12) and j > 1
            shape[(x0 - 1 - i, y0 - 4 - rise + j)] = '#b4b4b4' if j == 0 else '#3d3d3d' if bar else '#707070' if j >= tall - 2 else '#858585'
    f.behind(shape)
    f.paint(f.top, grey)
    f.paint(f.shorts, grey)
    f.paint(f.legs, ['#c64524', '#c64524', '#ed7614', '#ffa214'])
    f.paint(f.shoes, ['#c64524', '#ed7614', '#c64524', '#ed7614', '#ed7614'])
    f.paint(around_face(f), ['#4d4d4d', '#5d5d5d', '#707070', '#858585'])
    # A gola furta-cores
    for i in range(-3, 10):
        for j, c in ((1, '#1e6f50'), (2, '#33984b' if i % 2 else '#7a09b3'), (3, '#8627e6')):
            p = (f.l + i, f.b + j)
            if p in f.solid and p not in f.edge:
                f.put(*p, c)
    # Os olhos e o bico do pombo, na testa
    f.stamp(['.kkkk...', 'kWWkk...', 'kWkkBBkk', 'kWWkBBBBk', '.kkkkkkk.'], f.l + 1, f.t - 6, {'k': INK, 'W': '#ffffff', 'B': '#c7cfdd'})


def lanterna(f):
    pink = ['#622461', '#93388f', '#bc3ccd', '#db3ffd', '#e661fa']
    f.paint(f.top, pink)
    for p in f.top:
        if (p[0] if f.swim else p[1]) % 4 == 0:
            f.put(*p, '#93388f')
    f.paint(f.shorts, pink[:3])
    f.paint(f.legs, ['#3b1443', '#622461', '#622461', '#93388f'])
    f.paint(f.shoes, pink)
    f.paint(around_face(f), pink[1:])
    # A cara da Julia espreita pela boca do peixe
    for x in range(f.l - 1, f.r + 2):
        f.put(x, f.t - 1, '#ffffff' if x % 2 else '#3b1443')
        f.put(x, f.b + 1, '#ffffff' if x % 2 else '#3b1443')
        if x % 4 == 1:
            f.put(x, f.t, '#c7cfdd')
    f.stamp(['.kkkk.', 'kWWWWk', 'kWWkkk', 'kWWkkk', '.kkkk.'], f.l + 1, f.t - 6, {'k': INK, 'W': '#c7cfdd'})
    # A lanterna
    rod = [(f.l - 1, f.crown), (f.l - 2, f.crown - 1), (f.l - 2, f.crown - 2), (f.l - 1, f.crown - 3), (f.l, f.crown - 4), (f.l + 1, f.crown - 5)]
    rod += [(f.l + i, f.crown - 6) for i in range(2, 9)] + [(f.l + 9, f.crown - 5), (f.l + 10, f.crown - 4)]
    outline(f, set(rod))
    for p in rod:
        f.put(*p, '#e661fa')
    x, y = f.l + 9, f.crown - 3
    for i in range(-2, 5):
        for j in range(-2, 5):
            d = (i - 1) ** 2 + (j - 1) ** 2
            if d <= 10 and 0 <= y + j and f.px[x + i, y + j][3] == 0:
                f.put(x + i, y + j, '#ffeb57', 90)
    f.stamp(['.kkk.', 'kWYYk', 'kYYOk', '.kkk.'], x - 1, y - 1, {'k': INK, 'W': '#ffffff', 'Y': '#ffeb57', 'O': '#ffc825'})


def raia(f):
    # A raia inteira às costas: a capa é ela, a cauda vai atrás
    shape = {}
    phase = f.n * math.tau / (10 if f.swim else 8)
    x0, y0 = (f.l - 3, f.b + 1) if f.swim else (f.l + 1, f.b + 2)
    for i in range(24):
        wave = math.sin(i / 3 - phase) * i / 10
        cy = y0 + (-i * .12 if f.swim else i * .45) + wave
        half = min(i + 3, 7) if i < 8 else 7 - (i - 8) * 1.1 if i < 14 else 0
        for j in range(round(cy - half), round(cy + half) + 1):
            far = abs(j - cy) >= half - 1
            spot = (i * 5 + j * 3) % 13 < 2
            shape[(x0 - i, j)] = '#e69c69' if far else '#743a2f' if spot else '#bf6f4a' if j < cy else '#a45b3f'
    f.behind({p: c for p, c in shape.items() if 0 < p[0]})
    f.paint(around_face(f, 1), ['#743a2f', '#a45b3f', '#bf6f4a', '#e69c69'])
    f.paint(f.top, ['#f0c9a0', '#f9e6cf', '#fff6e6', '#fff6e6', '#ffffff'])
    f.paint(f.shorts, ['#5d2c28', '#743a2f', '#8a4836'])
    f.paint(f.shoes, ['#5d2c28', '#743a2f', '#743a2f', '#a45b3f', '#a45b3f'])
    # Os olhos da raia em cima do capuz
    for i in (-2, 6):
        f.stamp(['.kk.', 'kBBk', 'kWDk', 'kBBk'], f.l + i, f.crown - 1, {'k': INK, 'B': '#bf6f4a', 'W': '#ffffff', 'D': INK})


def uvas(f):
    body = grow({p for p in (*f.top, *f.shorts)}, 2)
    keep = set(f.face) | set(f.shoes) | {p for p in f.hair if p[1] <= f.b + 1}
    # Deixa ver as pernas e as mãos
    body = {p for p in body - keep if p[1] > f.b and (p not in f.legs or p in grow(f.shorts, 1))}
    hands = {p for p in f.arms if any(q not in f.top for q in grow([p], 1))}
    outline(f, body - hands)
    bag = {'h': '#f389f5', 'l': '#db3ffd', 'b': '#b63cc4', 'd': '#782d76', 'k': '#4f1c52'}
    ball = ['khlk', 'klbd', 'kbdd', 'kkkk']
    for x, y in body - hands:
        row = (y - f.b) // 3
        f.put(x, y, bag[ball[(y - f.b) % 3][(x - f.l + row % 2 * 2) % 4]])
    for p in hands:
        f.put(*p, '#d3865a')
    f.paint(f.shoes, ['#1e6f50', '#33984b', '#1e6f50', '#33984b', '#5ac54f'])
    # O pé do cacho e as folhas
    f.stamp(['.......kk......', '......kBBk.....', '.kkk..kBk..kkk.', 'kLLLkkkBkkkLLGk', 'kLGGLLkBkLLGGGk', '.kGGDGGGGGGDGk.', '..kGkkGGGkkGk..', '...k..kGk..k...', '.......k.......'],
            (f.l + f.r) // 2 - 7, f.t - 8, {'k': INK, 'B': '#8a4836', 'L': '#5ac54f', 'G': '#46ae4d', 'D': '#1e6f50'})


def boia(f):
    # A boia é o pato do Flappy Duck
    duck = ['.....kkkkk....', '....kLLYYYk...', '...kLLYYYYYk..', '...kLYYYWkYk..', '...kYYYYkkYk..', '...kYYYYYYOkkk', '...kYYYYYOoook', '...kOYYYYOrrk.', '....kYYYYkkk..', '....kYYYYk....', '....kYYYYk....']
    colors = {'k': INK, 'L': '#fbf1a5', 'Y': '#ffda3f', 'O': '#ffa214', 'o': '#ed7614', 'r': '#c64524', 'W': '#ffffff'}
    f.paint(f.top, ['#0069aa', '#0098dc', '#ffffff', '#ffffff', '#ffffff'])
    for p in f.top:
        if (p[0] if f.swim else p[1]) % 3 == 0:
            f.put(*p, '#0098dc')
    f.paint(f.shorts, ['#891e2b', '#c42430', '#ea323c'])
    f.paint(f.shoes, ['#ed7614', '#ffa214', '#ffa214', '#ffc825', '#ffc825'])
    cx, cy = middle(f.top) if f.swim else middle(f.shorts)
    cy += 4 if f.swim else -2
    wide, high = (15, 4.5) if f.swim else (12.5, 5)
    ring = {}
    for y in range(cy - 7, cy + 8):
        for x in range(cx - 17, cx + 18):
            d = ((x + .5 - cx) / wide) ** 2 + ((y + .5 - cy) / high) ** 2
            hole = ((x + .5 - cx) / (wide - 5)) ** 2 + ((y + 1.5 - cy) / (high - 3)) ** 2
            if d <= 1 and hole > 1:
                ring[x, y] = '#fbf1a5' if d > .55 and y < cy - 1 and x < cx else '#ffa214' if y > cy + 2 or d > .85 and y > cy else '#ffeb57' if y == cy + 1 and x < cx else '#ffda3f'
    back = {p: c for p, c in ring.items() if p[1] < cy}
    front = {p: c for p, c in ring.items() if p[1] >= cy}
    f.behind(back)
    hands = {p: f.px[p] for p in f.arms} if f.swim else {}
    for x, y in front:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1)):
            if q not in ring:
                f.put(*q, INK)
        if (x, y - 1) not in ring:
            f.put(x, y - 1, INK)
    for p, c in front.items():
        f.put(*p, c)
    # A cauda e a cabeça
    x = cx - round(wide) - 2
    f.stamp(['kk...', 'kYkk.', 'kYYYk', '.kYYY', '..kYY'], x, cy - 4, colors)
    f.stamp(duck, cx + round(wide) - 8, cy - 9, colors)
    for p, c in hands.items():
        f.px[p] = c


SKINS = [cacto, pombo, lanterna, raia, uvas, boia]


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
