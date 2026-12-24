"""Botões dos três poderes, a segunda volta da barra de uvas e o sumo a rebentar."""
import math

from PIL import Image

from gm import frames, rgb
from interface import touch

INK = rgb('#131313')
PAL = {k: rgb(v) for k, v in {
    '1': '#131313', 'w': '#ffffff',
    # pombo, um tom acima do do jogo para se ver em fundos escuros
    'a': '#7a7a7a', 'b': '#a0a0a0', 'c': '#d0d0d0', 'd': '#5d5d5d', 'e': '#858585', 'f': '#4d4d4d', 'k': '#c7cfdd', 'K': '#92a1b9',
    'g': '#1e6f50', 'G': '#33984b', 'v': '#7a09fa', 'V': '#b027fb', 'o': '#e07438', 'O': '#c64524',
    # camisola da Julia
    'l': '#dc54e1', 'm': '#b335cc', 'n': '#971dbf', 'N': '#7a09b3',
    # espadarte
    'A': '#edab50', 'B': '#e68e43', 'C': '#e07438', 'F': '#d35c2e', 'E': '#c64524', 'R': '#8e251d',
    # folha
    'h': '#99e65f', 'i': '#5ac54f', 'j': '#33984b', 'q': '#1e6f50', 'Q': '#134c4c',
    # uvas
    'p': '#ec88f5', 'P': '#db3ffd', 'r': '#b63cc4', 's': '#93388f', 'z': '#782d76', 'S': '#4f1c52', 'L': '#e661fa', 'Y': '#3b1443',
}.items()}


def drawn(rows):
    img = Image.new('RGBA', (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                img.putpixel((x, y), PAL[c])
    return img


def outlined(img, down=0):
    """Contorno de 1 px por fora; down junta a sombra que o botão solto tem por baixo do ícone."""
    w, h = img.size
    out = Image.new('RGBA', (w + 2, h + 2 + down))
    near = [(1, 0), (0, 1), (2, 1), (1, 2)] + [(1, 2 + i) for i in range(1, down + 1)]
    for y in range(h):
        for x in range(w):
            if img.getpixel((x, y))[3]:
                for i, j in near:
                    out.putpixel((x + i, y + j), INK)
    out.alpha_composite(img, (1, 1))
    return out


# ---------- Botões ----------

PIDGEON = [
    '......ccc.......................',
    '.....cbbbc......................',
    '.....cbbbbc.....................',
    '..cc1ebbbbb.....................',
    '..cbb1ebbbbc....................',
    '..cbbb1ebbbbc...................',
    '..eebbb1ebbbbc.......bccb.......',
    '.cb1ebbb1ebbbbc.....ccbbbb......',
    '.cbb1ebbb1bbbbbc...ecbbbbbb.....',
    '..ebbb1ebbbbbbbbc..ebbbww1b.....',
    '...eebbbbbbbbbbbb..ebbbw11bkk...',
    '....feebbbbbbbbbb..eebbbbbbKkkk.',
    '.....feeebbbbbbbb.deeebbbeKKK...',
    '......ffeeebbbbbbGGdeeeeed......',
    'cc.......feeeebbeGGGGGGdd.......',
    'cbbb...aaafeeeebegGGGGgg........',
    'ebbbbaaaaaaffeeefvgggggv........',
    '.febbbaaaaaaaffffvVVVVv.........',
    'cbbffaaaaaaaaaaaaavvvva.........',
    'ebbb.ddaaaaaaaaaaaaaaaa.........',
    '.f.....ddaaaaaaaaaaaaad.........',
    '.........fddaaaaaaadff..........',
    '...........ffdddddff............',
    '..........oo......oo............',
    '..........oO......oO............',
    '.........oooO....oooO...........',
    '........oOlmoO..oOlmoO..........',
    '..........lm......lm............',
    '.........llm......lmm...........',
    '.........lmmm....lmmm...........',
    '........lmmmmn..lmmmmn..........',
    '.......lmmmmmmNNmmmmmmn.........',
    '......lmmmnmmmnnmmmnmmmn........',
    '.....lmmn1lmnmmmmmnmn1mmn.......',
    '.....lmn.1lmmmmmmmmmn1.mmn......',
    '....lmmn.1lmmmmmmmmmn1.mmn......',
    '....lmn..1lmmmmmmmmnn1..mmn.....',
    '....mnn..1mmmmmmmmmnn1..mnn.....',
    '.........1nnnnnnnnnnN1..........',
]

# A cabeça do espadarte entra no aro pela esquerda; o bico atravessa-o todo
SWORDFISH = [
    'BBBBAA...........',
    'CCCCBBBA.........',
    'CCCCCCCBBA.......',
    'CCCCCCCCBBA......',
    'CCCECCCCCCBA.....',
    'CCCCECCwkkCBA....',
    'CCCCECCwk11CB....',
    'CCCCECCKk11CBA...',
    'CCCCECCCCCCCBBA..',
    'CCCCECCCCCCCCBBBB',
    'CCCCECCCCCCCCCCCC',
    'CCCCECCCFRRRRREEE',
    'CCFFECFFFFFFF....',
    'CFFFECFFFFFFE....',
    'FFFECFFFFFFE.....',
    'FFFEFFFFFFE......',
    'FFEFFFFFEE.......',
    'FEFFFFEE.........',
    'EEEEEE...........',
]
BILL = ['A' * 28 + '....', 'B' * 32, 'E' * 28 + '....']
# Os dois peixes do jogo, de lado e com os olhos em cruz
ANGLER = [
    '....LLL.......',
    '..LL...LP.....',
    'kk......LP...L',
    'kk.....LPP..LP',
    '....LLLPPPrsPr',
    '...L1k1PPPrsrr',
    '...Pk1kPPPrs.r',
    '...P1k1PPPrs..',
    '...PPPPPPPrs..',
    '...PPPPPPPrs..',
    '..kYkYkPPPrs..',
    '..YYYYYYPPrs..',
    '..kYkYkPPrs...',
    '...PPPPPrs....',
    '....rrrss.....',
]
PUFFER = [
    '.....hhh......',
    '...hhiiij....h',
    '..iiiiihij..hi',
    '.i1k1ihiijj.ij',
    '.ik1kiiijjjjj.',
    'ii1k1iiijjjjj.',
    'iiiiihijjjj.jq',
    'iiiiiijjjjq...',
    'iiiiijjjjjq...',
    'qqqqqqjjjq....',
    'kkkkkkQjjq....',
    'KkKkKkQjq.....',
    '.kkkkQjqq.....',
    '..qqqqqq......',
]

LEAF = [
    '.............hi..............',
    '............hiii.............',
    '...........hiiiij............',
    '...........iiijij............',
    '..........iiiijijj...........',
    '....h....hiiiijijj....i......',
    '...hii...iiiiijijjj..iij.....',
    '..hiiii.iiiiiijijjj.iiijj....',
    '..iiijjiiiiiiijjjjjiqijjj....',
    '.hiiiiijjiiiiijijjiiqjjjjj...',
    '.iiiiiiiijiiiijijjiqjjjjjj...',
    '..iiiiiiiijiiijijiiqjjjjj....',
    '...iiiiiiiijiijijiqjjjjj.....',
    '..hiiiiiiiijiijiqqjjjjjj.....',
    '.hiiiiiiiiiijijqjjjjjjjjj....',
    'hiiiiiiiiiiijjjjjqqqjjjjqj...',
    'iiiiiiiiijjjjjjqqjjjqqjjqj...',
    '.jiiiiijjiiijjjjjjjjjjqqj....',
    '..iiiijiiiiiqjqjjjjjjjqj.....',
    '..jiijiiiiiq.qqjjjjjqqq......',
    '...jjiiiijq..qq.jjjjj........',
    '.....jjjj....qq..............',
]
TENDRIL = [
    '......iiii...',
    '....iii..ij..',
    '...ij.....ij.',
    '..ij......ij.',
    '..i..ii...ij.',
    '..i...ij.ij..',
    '.ij....iij...',
    '.i...........',
    'ij...........',
    'ij...........',
    'jj...........',
    'jq...........',
    'qq...........',
    'qq...........',
]
BERRY = ['.PPr.', 'PpPrr', 'PPrrs', 'rrrss', '.sss.']


def cluster():
    """O cacho: bagos de trás para a frente, cada um com a sua orla escura."""
    img = Image.new('RGBA', (22, 26))
    berry = drawn(BERRY)
    for x, y in [(8, 18), (5, 13), (11, 13), (2, 8), (8, 9), (14, 8), (4, 3), (11, 3)]:
        for i in range(5):
            for j in range(5):
                if berry.getpixel((i, j))[3]:
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        img.putpixel((x + i + a, y + j + b), PAL['S'])
        img.alpha_composite(berry, (x, y))
    return img


def icon(kind):
    """O desenho de cada poder, já no sítio que ocupa nos 56x56 do botão."""
    img = Image.new('RGBA', (56, 56))
    if kind == 'pidgeon':
        img.alpha_composite(drawn(PIDGEON), (12, 8))
    elif kind == 'skewer':
        img.alpha_composite(drawn(SWORDFISH), (3, 17))
        img.alpha_composite(drawn(BILL), (20, 26))
        img.alpha_composite(outlined(drawn(ANGLER)), (19, 18))
        img.alpha_composite(outlined(drawn(PUFFER)), (35, 19))
    else:
        img.alpha_composite(drawn(LEAF), (7, 9))
        img.alpha_composite(drawn(TENDRIL), (34, 11))
        img.alpha_composite(cluster(), (25, 23))
    return img


def button(kind):
    """O aro da bolha com o ícone; carregado, o ícone desce um pixel e perde a sombra."""
    out = []
    for sunk, base in enumerate(touch('bubble')):
        art = outlined(icon(kind), 0 if sunk else 1).crop((1, 1, 57, 57))
        for y in range(56):
            for x in range(56):
                p = art.getpixel((x, y - sunk)) if y >= sunk else (0, 0, 0, 0)
                if p[3] and math.hypot(x - 27.5, y - 27.5) <= 24.4:
                    base.putpixel((x, y), p)
        out.append(base)
    return out


# ---------- Barra ----------

GOLD = [rgb(c) for c in ('#ed7614', '#f38514', '#f99414', '#ffa214', '#ffc825', '#ffd93e', '#ffeb57', '#fff29a', '#fffbdc')]


def second_lap():
    """O enchimento da primeira volta em ouro: começo escuro, meio liso, ponta clara. A coluna escura à frente separa-o do roxo."""
    out = []
    for n in range(13):
        if n < 3:  # curto demais para o degradê inteiro
            columns = [[], [0, 4, 8], [0, 2, 4, 4, 6, 8]][n]
        else:
            columns = [0, 1, 2, 3] + [4] * (3 * n - 8) + [5, 6, 7, 8]
        columns = [GOLD[c] for c in columns[:3 * n]] + [PAL['v']] * (0 < n < 12)
        img = Image.new('RGBA', (112, 59))
        for x, color in enumerate(columns):
            img.paste(color, (32 + x, 26, 33 + x, 33))
        out.append(img)
    return out


STRIPES = [rgb(c) for c in ('#ffeb57', '#ffeb57', '#ffc825', '#ffc825', '#ffc825', '#ffa214', '#ed7614',
                            '#ec88f5', '#ec88f5', '#db3ffd', '#db3ffd', '#db3ffd', '#aa24fb')]


def second_lap_full():
    """As duas voltas juntas: riscas de ouro e uva a correr, numa moldura dourada com dois clarões a dar a volta."""
    edge = ([(x, 25) for x in range(32, 68)] + [(68, y) for y in range(26, 33)]
            + [(x, 33) for x in range(67, 31, -1)] + [(31, y) for y in range(32, 25, -1)])
    half = len(edge) / 2
    shine = frames('scoreboard_bar_full')
    out = []
    for n in range(13):
        img = Image.new('RGBA', (112, 59))
        for y in range(26, 33):
            for x in range(32, 68):
                img.putpixel((x, y), STRIPES[(x + y - 26 - n) % 13])
                if shine[n].getpixel((x, y))[:3] == (230, 230, 230):
                    img.putpixel((x, y), PAL['w'])
        for i, at in enumerate(edge):
            behind = (n * half / 13 - i) % half
            img.putpixel(at, PAL['w'] if behind < 6 else rgb('#ffeb57') if behind < 14 else rgb('#ffc825') if at[1] < 33 else rgb('#ffa214'))
        out.append(img)
    return out


# ---------- Sumo a rebentar ----------

# Desenhado atrás da Julia, que avança para a direita: os jatos fortes vão para cima e para trás.
# Cada quadro é feito de pinceladas de sumo; cada pincelada é uma linha de pontos (x, y, raio).
SPLASH = [
    [  # mancha esmagada, baixa e larga
        [(13, 51, 2.5), (24, 49, 6), (38, 47, 9), (52, 50, 7), (65, 53, 3)],
        [(30, 44, 5), (26, 36, 3.2)], [(44, 44, 6), (51, 37, 2.8)], [(22, 53, 4), (11, 58, 1.8)], [(42, 53, 6), (49, 60, 3)],
    ],
    [  # quatro jatos arrancam, cada um com a sua força
        [(19, 48, 5), (30, 44, 8), (42, 45, 9), (54, 48, 6), (60, 50, 3.5)],
        [(32, 40, 8), (25, 26, 5.2), (21, 15, 4)], [(24, 46, 6), (13, 40, 3.5), (7, 37, 2.8)],
        [(46, 40, 7), (53, 27, 3.2), (56, 21, 2.6)], [(54, 48, 5), (65, 43, 2.4), (70, 42, 2)],
        [(28, 52, 5), (19, 59, 2.4)], [(46, 52, 5), (53, 61, 2.4)],
    ],
    [  # a coroa abre, mais grossa atrás
        [(17, 48, 3.5), (21, 36, 5), (31, 27, 4.8), (44, 26, 3.6), (55, 32, 3.4), (61, 45, 2.8)],
        [(17, 48, 3.5), (21, 57, 3), (30, 63, 1.4), (37, 64, .8)], [(61, 45, 2.8), (61, 54, 1.7), (57, 60, .9)],
        [(27, 31, 6), (19, 17, 3.6), (15, 7, 3.9)], [(19, 42, 4.5), (9, 35, 2.5), (5, 32, 2.8)],
        [(50, 30, 4.2), (59, 17, 2.2), (62, 11, 2.6)], [(59, 41, 3), (70, 37, 1.7), (74, 36, 2)],
        [(39, 26, 3.6), (40, 18, 1.9), (40, 15, 2.1)], [(21, 57, 2.8), (15, 66, 1.9)], [(48, 66, 1.7)],
    ],
    [  # o lençol rasga, os jatos afinam e as gotas grandes estão a sair
        [(14, 50, 1), (16, 41, 2.4), (22, 31, 3.4), (31, 24, 2.6), (39, 22, .9)],
        [(50, 24, .9), (58, 30, 2.3), (63, 40, 1.6), (65, 47, .8)], [(22, 62, .8), (29, 66, 1.7), (37, 68, .8)],
        [(22, 30, 3.2), (15, 17, 1.7), (12, 11, 1.1), (10, 6, 3.9)], [(16, 41, 2.2), (9, 34, 1), (5, 32, 3)],
        [(57, 30, 2.2), (62, 19, 1)], [(64, 15, .7), (66, 9, 3)], [(70, 37, .6), (75, 36, 2.3)], [(40, 17, .6), (41, 11, 2.4)],
        [(13, 69, 1.8)], [(49, 70, 1.5)],
    ],
    [  # só farrapos, e gotas com cauda
        [(13, 45, .7), (16, 34, 2.3), (24, 26, 1.2)], [(60, 30, .7), (65, 38, 1.6), (67, 45, .6)], [(28, 70, .7), (33, 71, 1.3)],
        [(17, 23, .7), (14, 17, 2.1), (12, 13, .6)], [(12, 12, .7), (8, 6, 3.9)], [(11, 31, .7), (5, 34, 3)],
        [(62, 20, 1.8)], [(66, 14, .7), (69, 9, 3)], [(72, 36, .6), (76, 38, 2.2)], [(41, 15, .6), (42, 10, 2.3)],
    ],
    [  # caem em arco, as de baixo já desapareceram
        [(8, 3, .8), (7, 8, 3.7)], [(14, 16, .5), (14, 19, 2)], [(6, 33, .6), (5, 37, 2.7)], [(15, 36, 2)], [(24, 28, 1.4)],
        [(43, 8, .5), (43, 12, 2.1)], [(70, 7, .6), (70, 11, 2.9)], [(62, 23, 1.6)], [(66, 41, 1.6)], [(76, 38, .5), (76, 41, 2)],
    ],
    [
        [(7, 6, .7), (7, 11, 3.2)], [(14, 19, .5), (14, 22, 1.6)], [(5, 38, .5), (5, 41, 2)], [(15.5, 39.5, 1)],
        [(43, 12, .5), (43, 15, 1.6)], [(71, 10, .6), (71, 14, 2.4)], [(62.5, 26.5, 1)], [(76.5, 45.5, 1)],
    ],
    [[(7, 11, .6), (7, 15, 2.3)], [(14.5, 25.5, 1)], [(43.5, 19.5, 1)], [(71, 14, .5), (71, 18, 1.7)]],
]
# Onde a coroa está aberta no quadro 2
GAP = [(37, 44, 13), (43, 47, 14.5)]

# Bagos e folhinhas que saltam: a posição do quadro 1 em diante, até desaparecerem
BERRIES = [
    [(35, 21), (31, 9), (29, 5), (27, 5), (26, 8), (26, 12)],
    [(64, 33), (70, 26), (73, 23), (75, 24), (75, 27), (75, 31)],
    [(9, 49), (6, 51), (4, 55), (4, 60)],
]
LEAFLETS = [
    [(10, 28), (7, 22), (5, 19), (5, 20), (6, 23), (8, 27)],
    [(63, 23), (71, 15), (74, 15), (74, 16), (73, 19), (71, 23)],
]

# Mais escuros do que o sumo, como no cacho do jogo, para se distinguirem das gotas
BERRY_LOOSE = ['.rrs.', 'rPrss', 'rrssz', 'ssszz', '.zzz.']
BERRY_SMALL = ['.rs', 'rsz', 'sz.']
LEAFLET = [
    ['....ii', '..iiij', '.iiqj.', 'hiqjj.', 'iqjj..', 'q.....'],
    ['.hi...', '.iij..', '.iqj..', '.iqjj.', '..qjj.', '...q..'],
    ['ii....', 'jiii..', '.jqii.', '.jjqih', '..jjqi', '.....q'],
    ['......', '.hiii.', 'iiqqjq', '.jjjj.', '......', '......'],
]


def blend(a, b, k):
    """União de duas distâncias com a junta arredondada, como um líquido."""
    h = max(k - abs(a - b), 0) / k
    return min(a, b) - h * h * k / 4


def limb(x, y, a, b, ra, rb):
    """Distância a um dedo de sumo, de raio ra no começo e rb na ponta."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * vx + (y - a[1]) * vy) / (vx * vx + vy * vy)))
    return math.hypot(x - a[0] - vx * t, y - a[1] - vy * t) - ra - (rb - ra) * t


def juice(n, x, y):
    """Distância de um ponto à superfície do sumo no quadro n."""
    d = 99
    for stroke in SPLASH[n]:
        for a, b in zip(stroke, stroke[1:] or [(stroke[0][0] + .1, *stroke[0][1:])]):
            d = blend(d, limb(x, y, a, b, a[2], b[2]), 3.5 if n < 3 else 1.2)
    if n == 2:
        d = max(d, -limb(x, y, *GAP, GAP[0][2], GAP[1][2]))
    return d


def spill(n):
    """Pinta o sumo em três tons chapados, com a luz de cima à esquerda."""
    tones = {}
    grid = [[juice(n, x, y) for x in range(80)] for y in range(80)]
    img = Image.new('RGBA', (80, 80))
    for y in range(1, 79):
        for x in range(1, 79):
            d = grid[y][x]
            if d < 0:
                lit = ((grid[y][x - 1] - grid[y][x + 1]) + (grid[y - 1][x] - grid[y + 1][x])) * .5
                tone = 'r'
                if d > -2.2:
                    tone = 'p' if lit > 1.1 and d < -1.2 else 'P' if lit > .55 else 's' if lit < -.65 else 'r'
                tones[x, y] = tone
    for (x, y), tone in tones.items():  # um tom sem dois vizinhos iguais é ruído: passa ao tom de base
        same = sum(tones.get((x + i, y + j)) == tone for i in (-1, 0, 1) for j in (-1, 0, 1)) - 1
        img.putpixel((x, y), PAL[tone if same > 1 else 'r'])
    return img


def burst():
    out = []
    for n in range(8):
        img = outlined(spill(n)).crop((1, 1, 81, 81))
        for paths, art in ((LEAFLETS, LEAFLET[n % 4]), (BERRIES, BERRY_LOOSE if n < 6 else BERRY_SMALL)):
            for path in paths:
                if 0 < n <= len(path):
                    piece = outlined(drawn(art))
                    x, y = path[n - 1]
                    img.alpha_composite(piece, (x - piece.width // 2, y - piece.height // 2))
        out.append(img)
    return out


def desenhos():
    return {
        'touch_pidgeon': button('pidgeon'),
        'touch_skewer': button('skewer'),
        'touch_vine': button('vine'),
        'scoreboard_more': second_lap(),
        'scoreboard_more_full': second_lap_full(),
        'power_burst': burst(),
    }
