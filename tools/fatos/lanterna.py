"""Peixe-lanterna: a Julia espreita de dentro da boca do peixe do fundo do mar."""
from corpo import INK, TOP, outline, rgb

COR = {'1': '#1f1147', '2': '#3b1f7a', '3': '#5a2fb0', '4': '#7444d8', '5': '#8f62f5', '6': '#ab86ff', '7': '#cdb5ff',
       'L': '#f3cdf0', 'M': '#d39adf', 'r': '#c2456f', 'W': '#e6ecf5', 'G': '#92a1b9', 'k': INK, 'h': '#1b1b1b', 'H': '#3d3d3d',
       'w': '#ffffff', 'Y': '#ffeb57', 'O': '#ffc825'}
SOMBRA = '#8a4836'
# A cauda fica um tom abaixo do corpo
ATRAS = {'3': COR['2'], '4': COR['3'], '5': COR['4'], '6': COR['5']}

CABECA = [
    '.......566666.........',
    '.....5667777666.......',
    '....56677777666555....',
    '...456677222226655....',
    '..45566772WWWk22255...',
    '.445566672WWkkk222555.',
    '.344556662GWkkk255555.',
    '34455566666222225555554',
    '34455556655444444444443',
    '34445552111111111WWGWWG',
    '34445552HHhhhhhhh1WG.WG',
    '34445552Hhhhhhhhh1W..W.',
    '34445552hhhhhhhhh1',
    '34445552hhhhhhhhh1',
    '34445552hhhhhhhhh1',
    '33444552hhhhhhhhh1',
    '33444552hhhhhhhhh1',
    '33444552hhhhhhhhh1',
    '33444552Hhhhhhhhh1W..W.',
    '.334445hHhhhhhhhh1WG.WG',
    '.33344hHhrrrrrrrrWWGWWG',
    '..3334Hh444455555555554',
    '...333hh44444444444443',
    '.....23h333333333333',
]
# O corpo, da guelra à bainha: a segunda linha repete-se até lhe chegar
CORPO = [
    '..222222222222',
    '.34455554444LLM',
    '344555554444LLLM',
    '.3445555444MLLLM',
    '.3344444433MLLM',
    '..33333333MMMM',
]
# A nadar o fato fecha-se à volta dela e é o peixe inteiro, com os pés de fora
PEIXE = [
    '....................5666666655',
    '................4456777777766655',
    '..............4256777777776666555',
    '.............442566777777766665555',
    '............44425667777222226665555',
    '...........445442667772WWWk22255555',
    '...........345442566772WWkkk22255554',
    '..........3456544256672GWkkk25555554',
    '..........345664425666622222555555544',
    '.........34566644256665554444444444443',
    '.........345666442566211111111111WWGWWG',
    '.........3456664425662HHhhhhhhhhh1WG.WG',
    '.........3456664425662Hhhhhhhhhhh1W..W.',
    '........33456664425662hhhhhhhhhhh1',
    '........33456664425662hhhhhhhhhhh1',
    '........33445664425562hhhhhhhhhhh1',
    '........33445664425562hhhhhhhhhhh1',
    '........33445564425562hhhhhhhhhhh1',
    '........33345544255652hhhhhhhhhhh1W..W.',
    '.........3334444255552Hhhhhhhhhhh1WG.WG',
    '..........3334425HhhhhhhrrrrrrrrrWWGWWG',
    '...........3332hhh55555555555555555554',
    '............332444LLLLLLLLLLLLLLLLLM4',
    '..............2233LLLLLLLLLLLLLLMMM3',
    '.................3MMMMMMMMMMMMM33',
]
DORSAL = [
    '....666..',
    '..667765.',
    '.66773655',
    '.56336655',
    '..5533655',
    '...555555',
    '...555555',
]
NADADEIRA = [
    '....6666',
    '..667766',
    '.6776636',
    '66633665',
    '6336655.',
    '.66555..',
    '..55....',
]
CAUDA = [
    '..555.......',
    '.566655.....',
    '56666555....',
    '555335555...',
    '.555533555..',
    '..5555333444',
    '...444444444',
    '..4555333344',
    '.55553344443',
    '5555334444..',
    '44555444....',
    '.444433.....',
    '...33.......',
]
# A haste pela altura da ponta
HASTES = {-2: [
    '.......5667776.....',
    '.....55.......6....',
    '....5..........6...',
    '...5............5..',
    '..5................',
    '..4................',
    '.4.................',
    '.4.................',
], -1: [
    '......56677766.....',
    '....55........6....',
    '...5...........6...',
    '..5.............5..',
    '..5.............4..',
    '.4.................',
    '.4.................',
    '.4.................',
], 0: [
    '.....566777766.....',
    '...55.........6....',
    '..5............6...',
    '..5.............5..',
    '.4..............5..',
    '.4..............4..',
    '.4.................',
    '.4.................',
], 1: [
    '.....56677766......',
    '...55........6.....',
    '..5...........6....',
    '..5............5...',
    '.4..............5..',
    '.4..............4..',
    '.4..............4..',
    '.4.................',
], 2: [
    '.....56677.........',
    '...55.....76.......',
    '..5.........6......',
    '..5..........6.....',
    '.4............5....',
    '.4.............5...',
    '.4..............4..',
    '.4..............4..',
]}
LUZ = ['.YYY.', 'YwwYO', 'YwYYO', 'YYYOO', '.OOO.']
# A barbatana do lado, em folha: para a frente e para trás
FRENTE = ['55...', '666..', '6366.', '66366', '.6636', '..66.']
TRAS = ['...66', '..676', '.6736', '67366', '7366.', '.66..']

# Por quadro: a última linha do fato, contada do cocuruto; a barbatana; o balanço da cauda e da lanterna
BAINHA = {'player_run': [22, 22, 20, 21, 21, 22, 21, 21], 'player_jump': [22, 21, 21, 19, 19, 19, 20, 21, 22, 22]}
FOLHA = {'player_run': [FRENTE, FRENTE, TRAS, TRAS, FRENTE, FRENTE, TRAS, TRAS], 'player_jump': [FRENTE] * 6 + [TRAS] * 4}
BALANCO = {'player_run': [-2, 0, 2, 1, -2, 0, 2, 1], 'player_jump': [0, 1, 2, 2, 1, 0, -1, -2, -2, -1],
           'player_swim': [0, 1, 2, 2, 1, 0, -1, -2, -2, -1]}
BOIAR = [0, 0, 1, 1, 1, 1, 1, 0, 0, 0]


def forma(linhas, x, y, cores=COR):
    return {(x + i, y + j): cores[c] for j, l in enumerate(linhas) for i, c in enumerate(l) if c != '.'}


def dobrar(pontos, eixo, alcance, desvio):
    """Verga uma peça mole: quanto mais longe do eixo, mais a coluna sobe ou desce."""
    return {(x, y + round(desvio * min(1, max(0, (x - eixo) / alcance)))): c for (x, y), c in pontos.items()}


def limar(pontos):
    """Tira os bicos de um píxel que o vergar deixa na borda."""
    return {(x, y): c for (x, y), c in pontos.items()
            if sum(q in pontos for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))) > 1}


def camada(f, pontos):
    """Pinta por cima do que lá está: contorno preto por fora, sombra escura onde assenta noutra peça."""
    for x, y in pontos:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in pontos and 0 <= q[0] < f.img.width and 0 <= q[1] < f.img.height:
                f.put(*q, COR['1'] if f.px[q][3] and f.px[q][:3] != rgb(INK) else INK)
    for p, c in pontos.items():
        f.put(*p, c)


def despir(f, bainha, recuo=0):
    """Deixa só as pernas e os sapatos que saem do fato; devolve a cara."""
    antes = {p: f.px[p] for p in f.solid}
    cara = {(x, y): antes[x, y] for x in range(f.l, f.r + 1) for y in range(f.t, f.b + 1) if antes[x, y][:3] not in TOP}
    pernas = {p for parte in (f.legs, f.shoes, f.shorts) for p in parte if (p[0] < bainha if f.swim else p[1] > bainha)}
    f.img.paste((0, 0, 0, 0), (0, 0, *f.img.size))
    outline(f, {(x - recuo, y) for x, y in pernas})
    for x, y in pernas:
        f.px[x - recuo, y] = rgb(SOMBRA) + (255,) if (x, y) in f.shorts else antes[x, y]
    return cara


def lanterna(f, x, y, b, atraso):
    """A haste nasce em (x, y); a luz balança um quadro atrás dela."""
    camada(f, forma(HASTES[b], x - 1, y - 6))
    camada(f, forma(LUZ, x + 14 + (atraso > 0) - (atraso < 0), y - 5 + b))


def nadar(f, b, atraso):
    cara = despir(f, 28, 4)
    sobe, rabo = BOIAR[f.n], round(b / 2)
    x, y = f.l - 24, f.crown - 8 + sobe
    camada(f, limar(dobrar(forma(CAUDA, x - 2, y + 6 + rabo, ATRAS), x + 7, -8, atraso)))
    camada(f, forma(DORSAL, x + 8, y - 1))
    camada(f, forma(PEIXE, x, y))
    camada(f, limar(dobrar(forma(NADADEIRA, x + 10, y + 13), x + 17, -6, -b)))
    lanterna(f, x + 21, y, b, atraso)
    return {(x, y + sobe): c for (x, y), c in cara.items()}


def de_pe(f, b, atraso):
    bainha = f.crown + BAINHA[f.move][f.n]
    cara = despir(f, bainha)
    x, y = f.l - 9, f.crown - 8
    camada(f, limar(dobrar(forma(CAUDA, x - 7, bainha - 11, ATRAS), x + 2, -9, b)))
    meio = bainha - f.crown - 15 - len(CORPO) + 1
    camada(f, forma(CORPO[:2] + [CORPO[2]] * (meio + 1) + CORPO[3:], x + 2, f.crown + 15))
    camada(f, forma(FOLHA[f.move][f.n], x + (6 if FOLHA[f.move][f.n] is FRENTE else 2), f.crown + 16))
    lanterna(f, x + 6, y, b, atraso)
    camada(f, forma(CABECA, x, y))
    return cara


def vestir(f):
    balanco = BALANCO[f.move]
    cara = (nadar if f.swim else de_pe)(f, balanco[f.n], balanco[f.n - 1])
    for p, c in cara.items():
        f.px[p] = c
