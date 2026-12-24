"""Uvas: a Julia no meio de um cacho, com um pé e folhas na cabeça. Cada bago é posto à mão e a ponta balança."""
from corpo import INK, blobs, rgb
from fatos.comum import around, draw, pinholes, undress

RIM = '#4f1c52'
RAMPS = [
    {'o': RIM, 'l': '#f389f5', 'b': '#db3ffd', 'c': '#b63cc4', 'a': '#93388f'},
    {'o': RIM, 'l': '#db3ffd', 'b': '#b63cc4', 'c': '#93388f', 'a': '#782d76'},
    dict.fromkeys('olbca', RIM),
]
GRAPE = [
    '..ooo..',
    '.obbbo.',
    'obllbco',
    'oblbbco',
    'obbbcao',
    '.occao.',
    '..ooo..',
]
COLORS = {
    'k': INK, 'h': '#1b1b1b', 'H': '#3d3d3d',
    'g': '#1e6f50', 'e': '#33984b', 'f': '#46ae4d', 'd': '#5ac54f', 'l': '#99e65f',
    's': '#5d2c28', 't': '#8a4836', 'T': '#bf6f4a',
}
# A sombra do meio do cacho, por trás dos bagos
CORE = [
    '.....ooooooo.....',
    '...ooooooooooo...',
    '..ooooooooooooo..',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '.ooooooooooooooo.',
    '..ooooooooooooo..',
    '...ooooooooooo...',
    '.....ooooooo.....',
]
# A franja, o cabelo aos lados e a madeixa da esquerda, por cima dos bagos
HAIR = [
    '..HHhhhhh..',
    '.HHhhhhhhh.',
    'hHhhhhhhhhh',
    'hHhhhhhhhhh',
    'hHhhhhhhhhh',
    'hHhhhhhhhhh',
    'hHhhhhhhhhh',
    'hHhhhhhhhh.',
    'hHhhhhhhhh.',
    '.Hhh...hh..',
    '.hHh....h..',
    '..Hh.......',
    '..h........',
]
STEM_TOP = [
    '.kkk.',
    'kTTtk',
    '.kTsk',
    '.kTsk',
    '.kTsk',
]
STEM_BASE = [
    '.kTsk',
    '.kTsk',
    '.kttk',
]
LYING_STEM = [
    '......kkk.',
    '.....kTTtk',
    '.....kTtsk',
    '....kTtsk.',
    '...kTtsk..',
    '..kTtsk...',
    '.kTtsk....',
    'kTtsk.....',
    'ktsk......',
]
BIG_LEAF = [
    '......kkkk...',
    '..kkkkdddfk..',
    '.kddkdlddffk.',
    'kdldddddfggfk',
    'kdddddfggfffk',
    '.kddfggffffk.',
    'kddfffffffek.',
    'kffffffkeek..',
    '.kkffek.kk...',
    '...kkk.......',
]
SMALL_LEAF = [
    '...kkkk.',
    '.kkdddfk',
    'kdddggfk',
    'kfggffek',
    '.kffeek.',
    '..kkkk..',
]

# Centro de cada bago em relação à cara, a cor (2 é só sombra), e o grupo que balança junto. Os de baixo primeiro, para os de cima os taparem.
STANDING = [
    (1, 11, 1, 'tip'),
    (-6, 7, 0, 'belly'), (6, 7, 1, 'belly'), (0, 7, 0, 'belly'),
    (-9, 2, 0, ''), (9, 2, 1, ''), (-3, 3, 0, ''), (3, 3, 1, ''),
    (-9, -4, 0, ''), (9, -4, 1, ''),
    (-6, -10, 0, ''), (6, -10, 1, ''), (0, -12, 0, ''),
]
# Agachada: o cacho encolhido, com menos bagos
CROUCHED = [
    (-3, 5, 0, 'belly'), (3, 5, 1, 'belly'),
    (-8, 2, 0, ''), (8, 2, 1, ''),
    (-9, -4, 0, ''), (9, -4, 1, ''),
    (-6, -10, 0, ''), (6, -10, 1, ''), (0, -12, 0, ''),
]
LYING = [
    (-18, 1, 0, 'tip'), (-13, 0, 2, 'belly'),
    (-14, -4, 0, 'belly'), (-12, 4, 1, 'belly'),
    (-6, 6, 1, ''), (0, 5, 1, ''), (6, 5, 1, ''), (-8, -1, 0, ''),
    (-9, -7, 0, ''), (8, -1, 1, ''), (6, -7, 1, ''), (-3, -11, 0, ''),
]

# O balanço por quadro: a fila de baixo segue o corpo com um quadro de atraso, a ponta com dois
STILL = [(0, 0)] * 10
SWING = {
    'player_run': {
        'belly': [(x, 0) for x in (0, 1, 1, 0, 0, -1, -1, 0)],
        'tip': [(x, 0) for x in (-1, 0, 1, 1, 1, 0, -1, -1)],
    },
    'player_jump': {'tip': [(x, 0) for x in (0, 0, -1, 0, 0, 0, 0, -1, -1, 0)]},
    'player_swim': {
        'belly': [(0, y) for y in (0, 0, 1, 1, 1, 0, 0, 0, 0, 0)],
        'tip': [(0, y) for y in (0, 0, 0, 1, 1, 1, 0, -1, -1, 0)],
    },
}
LEAF_Y = {'player_run': [-1, 0, 1, 0] * 2, 'player_jump': [0, 0, 1, 1, 1, 0, 0, -1, -1, 0], 'player_swim': [0, 0, 1, 1, 1, 0, 0, 0, 0, 0]}
STEM_X = {'player_run': [0, -1, -1, 0] * 2, 'player_jump': [0, 0, -1, -1, -1, 0, 0, 0, 0, 0]}


def hang(f, grapes, x, y):
    f.stamp(CORE, x - 8, y - 10, RAMPS[0])
    for dx, dy, ramp, group in grapes:
        sx, sy = SWING[f.move].get(group, STILL)[f.n]
        f.stamp(GRAPE, x + dx + sx - 3, y + dy + sy - 3, RAMPS[ramp])


def close(f, legs):
    """Tapa os buracos entre bagos com o roxo do contorno interior, e faz preto o contorno de fora."""
    spots = [(i, j) for i in range(1, f.img.width - 1) for j in range(1, f.img.height - 1)]
    holes = sorted(blobs([p for p in spots if not f.px[p][3]]), key=len)[:-1]
    for p in (p for hole in holes for p in hole if not any(q in legs for q in around(p))):
        f.put(*p, RIM)
    edge = [p for p in spots if f.px[p][:3] == rgb(RIM) and any(not f.px[q][3] or q in legs for q in around(p))]
    for p in edge:
        f.put(*p, INK)


def vestir(f):
    leaf = LEAF_Y[f.move][f.n]
    if f.swim:
        face, legs = undress(f, lambda x, y: x > 28 or (x, y) in f.top, 7, 3)
        x, y = f.l + 4, f.b
        draw(f, legs, line=True)
        hang(f, LYING, x, y)
        f.stamp(BIG_LEAF, x + 2, y - 17 + leaf, COLORS)
        f.stamp(LYING_STEM, x + 8, y - 13, COLORS)
    else:
        crouched = f.move == 'player_jump' and 3 <= f.n <= 6
        hem = f.b + (7 if crouched else 9)
        face, legs = undress(f, lambda x, y: y < hem or (x, y) in f.top and y < hem + 3)
        x, y = f.l + 3, f.b
        draw(f, legs, line=True)
        hang(f, CROUCHED if crouched else STANDING, x, y)
        f.stamp(SMALL_LEAF, x + 2, y - 20 + leaf, COLORS)
        f.stamp(STEM_BASE, x - 1, y - 18, COLORS)
        f.stamp(STEM_TOP, x - 1 + STEM_X[f.move][f.n], y - 23, COLORS)
        f.stamp(BIG_LEAF, x - 13, y - 20 + leaf, COLORS)
    close(f, legs)
    f.stamp(HAIR, f.l - 2, f.b - 9, COLORS)
    draw(f, face)
    pinholes(f)
