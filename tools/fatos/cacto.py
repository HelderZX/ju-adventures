"""Cacto: a Julia dentro de um cacto do deserto, com um braço, uma flor e as pernas a sair por baixo."""
from corpo import INK
from fatos.comum import draw, pinholes, undress

COLORS = {
    'k': INK, 'g': '#103e49', 'b': '#1e6f50', 'e': '#29834d', 'a': '#33984b', 'c': '#47af4d', 'd': '#5ac54f', 'l': '#99e65f',
    'h': '#1b1b1b', 'H': '#3d3d3d',
    'r': '#a3246b', 'p': '#e0407b', 'q': '#ff8fb8', 'y': '#ffeb57', 'o': '#edab50',
}

# De pé, do topo ao queixo. 'h' e 'H' são o cabelo dentro da abertura da cara, com duas madeixas por cima da borda.
HEAD = [
    '.....kkkkkkk.....',
    '...kkddddddckk...',
    '..kcdllldddcaak..',
    '.kcdllddddccaaek.',
    '.kcddddddcccaaek.',
    'kcdddddccccaaaaek',
    'kcddcbHHhhhhhbaek',
    'kcddcHhhhhhhhhaek',
    'kcddchhhhhhhhhaek',
    'kcddchhhhhhhhhaek',
    'kcddchhhhhhhhhaek',
    'kcddchhhhhhhhhaek',
    'kcddchhhhhhhhhaek',
    'kcddchHhhhhhhhaek',
    'kcddchHhhhhhhhaek',
    'kcddchHhhhhhHhaek',
    'kcdddhHhdddchhaek',
    'kcddcbhhbbbbhbaek',
    'kcddcbhccbcaabaek',
]
TRUNK = 'kcddcbdccbcaabaek'
HEM = [
    'kcddcbdccbcaabaek',
    'kccccbcccbaaebeek',
    '.kbabeebeebeebbk.',
    '..kkkbeebkbeekk..',
    '.....kkkk.kkk....',
]
ARM = [
    '..kkk.....',
    '.kcddk....',
    'kcdldck...',
    'kcdldak...',
    'kcddcak...',
    'kcddcak...',
    'kcddcekkkk',
    'kcddddccaa',
    '.kcdddccaa',
    '.kbccccaae',
    '..kbbeeebb',
    '...kkkkkkk',
]
FLOWER = [
    '...kkk...',
    '.kkqqqkk.',
    'kqqpqpqqk',
    'kqpyyypqk',
    '.kpyoypk.',
    '.kkrrrkk.',
]

STUB = [
    '.kk.',
    'kddk',
    'cdck',
    'ccak',
    'aaek',
    'bbk.',
    'kk..',
]

# Deitada, com o topo do cacto para a frente. A boca escura da base fica atrás das pernas.
MOUTH = [
    '...',
    '...',
    '...',
    '.kk',
    '.kg',
    'kgg',
    'kgg',
    'kgg',
    'kgg',
    'kgg',
    'kgg',
    'kgg',
    'kgg',
    'kgg',
    '.kg',
    '.kk',
]
LYING = [
    '..........kkkkkkkkkkkkk......',
    '....kkkkkkddddddddddddkkk....',
    '..kkddddddllllllllldddddckk..',
    '..kcddddddddhhhhhhhhddddddck.',
    '...ccccccccHHhhhhhhhhccdddck.',
    '...cdbbbbbbHhhhhhhhhhbbbcddck',
    '...cdddddddHhhhhhhhhhdddcccck',
    '...cdddccccHhhhhhhhhhdccccack',
    '...cdccccccHhhhhhhhhhccccccck',
    '...cdbbbbbbHhhhhhhhhhbbbccaak',
    '...cdccccccHhhhhhhhhhccccaaak',
    '...cdccccccHHhhhhhhhhccaaaaak',
    '...cdcccccchHhdddddddcaaaaek.',
    '...cdbbbbbbbhbbbbbbbbbbbaaek.',
    '...caaaaaaaaaaaaaaaaaaaaaek..',
    '..kcaaaaaaaaaaaaaaaaaaaaekk..',
    '...kkbbbbbbbbbbbbbbbbbekkk...',
    '.....kkkkkkkkkkkkkkkkkk......',
]
LYING_STUB = [
    'keeeeee..',
    'kaaaaaakk',
    'keaaaaack',
    '.kbeeeek.',
    '..kkkkk..',
]
LYING_ARM = [
    '...kkkkkkkk..',
    '.kkcdddddddk.',
    '.kcddllllddck',
    'kcdddddddddck',
    'kcddddddddcak',
    'kcddddccccak.',
    'kcddccakkkk..',
    'kcddccak.....',
    'kcddccak.....',
    'kcddccak.....',
    'kcddcccac....',
]
LYING_FLOWER = [''.join(row) for row in zip(*FLOWER[::-1])]

# A última linha do fato em cada quadro, e o balanço do braço (a nadar, para trás) e da flor, um quadro atrás do corpo
HEM_Y = {'player_run': [41, 40, 37, 39, 41, 40, 38, 39], 'player_jump': [41, 41, 40, 37, 37, 37, 38, 39, 40, 40]}
ARM_Y = {
    'player_run': [0, 0, 1, 1, 0, 0, 1, 1],
    'player_jump': [0, 0, 1, 1, 1, 0, -1, -2, -2, -1],
    'player_swim': [0, 0, -1, -1, -1, -1, 0, 0, 0, 0],
}
FLOWER_Y = {
    'player_run': [-1, 0, 1, 0, -1, 0, 1, 0],
    'player_jump': [0, -1, 1, 1, 1, 0, 0, -1, -1, 0],
    'player_swim': [0, 0, 0, 0, 1, 1, 1, 1, 0, 0],
}


def vestir(f):
    arm, flower = ARM_Y[f.move][f.n], FLOWER_Y[f.move][f.n]
    if f.swim:
        face, legs = undress(f, lambda x, y: x > 28 or (x, y) in f.top, 3, 4)
        x, y = f.l - 12, f.t - 5
        f.stamp(MOUTH, x, y, COLORS)
        draw(f, legs, line=True)
        f.stamp(LYING, x, y, COLORS)
        f.stamp(LYING_ARM, x + 4 + arm, y - 8, COLORS)
        f.stamp(LYING_STUB, x + 9 + arm, y + 15, COLORS)
        f.stamp(LYING_FLOWER, x + 28, y + 3 + flower, COLORS)
    else:
        hem = HEM_Y[f.move][f.n]
        face, legs = undress(f, lambda x, y: y < hem)
        x, y = f.l - 6, f.b - 15
        first, last = y + len(HEAD), hem - len(HEM) + 2
        draw(f, legs, line=True)
        f.stamp(HEAD, x, y, COLORS)
        f.stamp([TRUNK] * (last - first), x, first, COLORS)
        f.stamp(HEM, x, last, COLORS)
        f.stamp(ARM, x - 9, f.b - 5 + arm, COLORS)
        f.stamp(STUB, x + 16, f.b - 1 + arm, COLORS)
        f.stamp(FLOWER, x + 4, y - 5 + flower, COLORS)
    draw(f, face)
    pinholes(f)
