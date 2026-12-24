"""A Julia em partes: cada pixel dos desenhos originais atribuído à cara, à roupa ou às pernas."""
from PIL import Image

from gm import frames

PAD = 16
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
        self.top, self.shoes = {}, pick(SHOE)
        self.shoes = {p: s for p, s in self.shoes.items() if beyond(p)}
        for blob in blobs(pick(TOP)):
            cx, cy = sum(x for x, _ in blob) / len(blob), sum(y for _, y in blob) / len(blob)
            into = self.shoes if beyond((cx, cy)) and (self.swim or cy > sy + 1) else self.top
            for p in blob:
                into[p] = TOP[px[p]]
        self.crown = min(y for _, y in self.solid)

    def put(self, x, y, c, a=255):
        if 0 <= x < self.img.width and 0 <= y < self.img.height:
            self.px[x, y] = rgb(c) + (a,)

    def stamp(self, rows, x, y, colors):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != '.':
                    self.put(x + i, y + j, colors[c])


def middle(part):
    xs, ys = [x for x, _ in part], [y for _, y in part]
    return round(sum(xs) / len(xs)), round(sum(ys) / len(ys))


def outline(f, points):
    for x, y in points:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in points:
                f.put(*q, INK)


def dressed(skin, move):
    """Os quadros de um movimento, com o fato vestido (skin=None: a Julia como ela é)."""
    out = []
    for n, img in enumerate(frames(move)):
        f = Frame(img, move, n)
        f.move = move
        if skin:
            skin(f)
        out.append(f.img)
    return out
