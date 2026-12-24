"""Raia: o manto pelas costas da Julia é uma raia, com os olhos na testa do capuz."""
import math

from corpo import INK, TOP, outline, rgb

COR = {'1': '#24131f', '2': '#3d2030', '3': '#5a2d3f', '4': '#783f4b', '5': '#96555a', 'B': '#f5d3a6', 's': '#dba077', 't': '#a9695f',
       'L': '#fbeedd', 'C': '#dcc0b4', 'c': '#b48f92', 'W': '#e6ecf5', 'G': '#92a1b9', 'k': INK, 'h': '#1b1b1b', 'H': '#3d3d3d'}
SOMBRA = '#8a4836'
# As pernas a nadar: sapato, sola, pele e sombra da pele, na de perto e na de longe
PERTO = {'P': '#b335cc', 'G': '#b4b4b4', 's': '#d3865a', 'm': '#a35b40'}
LONGE = {'P': '#7a09b3', 'G': '#858585', 's': '#a35b40', 'm': '#8a4836'}

# O manto de pé, em três batidas das abas: em cima, abertas e em baixo
ABERTA = [
    '.................534',
    '...............5553344',
    '.............55554543344',
    '............5554445433334',
    '...........554444454333334',
    '..........52222444543322224',
    '..........5GWWk4445433GWWk3',
    '.........54GWkk4445433GWkk34',
    '.........5443344445433322333',
    '.........4444441111111333333',
    '........5B44444HHhhhhh333333',
    '........5B4444HHhhhhhhh33333',
    '.......55B4444hhhhhhhhh333334',
    '......554B4444hhhhhhhhh3333334',
    '.....555444444hhhhhhhhh33333334',
    '....5554444444hhhhhhhhh333333334',
    '...55544444444hhhhhhhhh3333333334',
    '..555444444444hhhhhhhhh33333333334',
    '555544sss44444Hhhhhhhhh333333tt33344',
    '.5544sssss4444Hhhhhhhh333333ttt3332',
    '..3444sss44444hh222223333333tt3332',
    '..334444444444hh443333333333333322',
    '...334444444444h44333333333333322',
    '....334444ss4444443333333tt33322',
    '.....3344sss442LLCC333333ttt322',
    '......333ss442LLLLCC333333tt22',
    '.......333342LLLLLLCC33333222',
    '.........332LLLLLLLLCC332222',
    '...........2LLLLLLLLCC2222',
    '.............LLLLLLLCC22',
]
CIMA = [
    '.................534',
    '...............5553344',
    '.............55554543344',
    '............5554445433334',
    '...........554444454333334',
    '..........52222444543322224',
    '..........5GWWk4445433GWWk3',
    '.........54GWkk4445433GWkk34',
    '.........5443344445433322333',
    '.........4444441111111333333',
    '........5B44444HHhhhhh333333',
    '.......55B4444HHhhhhhhh333334',
    '5.....555B4444hhhhhhhhh3333334.....4',
    '55..55554B4444hhhhhhhhh333333344..42',
    '55555554444444hhhhhhhhh3333333334432',
    '.5555544444444hhhhhhhhh333333333332',
    '.35544sss44444hhhhhhhhh333333tt3332',
    '..344sssss4444hhhhhhhhh33333ttt332',
    '..3444sss44444Hhhhhhhhh33333tt3332',
    '...34444444444Hhhhhhhh33333333332',
    '...34444444444hh22222333333333332',
    '....3444444444hh4433333333333332',
    '....33444444444h4433333333333322',
    '.....33444ss4444443333333tt3322',
    '......334sss442LLCC333333ttt22',
    '.......33ss442LLLLCC333333tt2',
    '........33342LLLLLLCC3333322',
    '.........332LLLLLLLLCC332222',
    '...........2LLLLLLLLCC2222',
    '.............LLLLLLLCC22',
]
BAIXO = [
    '.................534',
    '...............5553344',
    '.............55554543344',
    '............5554445433334',
    '...........554444454333334',
    '..........52222444543322224',
    '..........5GWWk4445433GWWk3',
    '.........54GWkk4445433GWkk34',
    '.........5443344445433322333',
    '.........4444441111111333333',
    '........5B44444HHhhhhh333333',
    '........5B4444HHhhhhhhh33333',
    '.......55B4444hhhhhhhhh333334',
    '......554B4444hhhhhhhhh3333334',
    '......55444444hhhhhhhhh3333333',
    '.....554444444hhhhhhhhh33333334',
    '....5544444444hhhhhhhhh333333334',
    '....5544444444hhhhhhhhh333333333',
    '...55444444444Hhhhhhhhh3333333334',
    '...54444444444Hhhhhhhh33333333333',
    '..5544sss44444hh2222233333333tt334',
    '..544sssss4444hh443333333333ttt333',
    '.55433sss444444h443333333333tt22334',
    '.533333444ss4444443333333tt33222223',
    '5533..334sss442LLCC333333ttt22..2224',
    '53.....33ss442LLLLCC333333tt2.....22',
    '........33342LLLLLLCC3333322',
    '.........332LLLLLLLLCC332222',
    '...........2LLLLLLLLCC2222',
    '.............LLLLLLLCC22',
]
# A nadar, de perfil: o capuz, as costas e a barriga clara
DEITADA = [
    '............55BBBB5555',
    '.........555552222552225',
    '.......5555554GWWk44Wkk443',
    '.....555544444GWkk44Gkk4443',
    '....554444444444444444444443',
    '...3444444444411111111114443',
    '..333444444442HHhhhhhhhh4443',
    '.3334444444442Hhhhhhhhhh4443',
    '.3334444444442hhhhhhhhhh443',
    '33344444444442hhhhhhhhhh443',
    '33344444444442hhhhhhhhhh443',
    '33334444444442hhhhhhhhhh43',
    '33334444444442hhhhhhhhhh43',
    '33333444444442hhhhhhhhhh3',
    '.333333444444Hhhhhhhhhhh3',
    '.33333333HhhhhhCLLLLLLLC',
    '..222hhhhLLLLLLLLLLLLCC',
    '...CLLLLLLLLLLLLLLLCC',
    '.....CCCCCCCCCCCCCC',
    '........cccccccc',
]
# A asa de perto nasce ao longo das costas e dobra para trás; de A, a mais alta, a E, a mais baixa
ASA_A = [
    '444',
    '.44444',
    '..4455544',
    '...L4455554444',
    '....LL4445555544',
    '.....CLL4444555554',
    '......CCL44444444444',
    '.......CCL44ss4444444',
    '........CC44ssss444444',
    '.........C4444444444444',
    '..........333334444444',
]
ASA_B = [
    '.........555555544',
    '.....5555555555544444',
    '.4455554444444444444444',
    '44444444444ss44444444444',
    '.LL4444444ssss4444444444',
    '...CLL444444ss444444444',
    '......CCL4444444444444',
    '.........CC333333444',
]
ASA_C = [
    '..............55555544',
    '..........555555544444',
    '......5555555444444444',
    '..55555544444ss4444444',
    '5555444444ssss44444444',
    'LL444444444ss44444444',
    '..LLCC4444444444ss44',
    '......CCC444444444',
    '.........33333333',
]
ASA_D = [
    '...55555555544',
    '..5555544444444',
    '..5544444444444',
    '..54ss444444444',
    '..5ssss44444444',
    '..54ss44444443',
    '..5444444ss443',
    '..544444sss43',
    '..54444444433',
    '..5444444433',
    '..544444433',
    '.544444433',
    '.L4444433',
    'L444433',
    'LC4433',
    'C333',
]
ASA_E = [
    '...55555555544',
    '..5555544444444',
    '..5544444444444',
    '..54ss444444444',
    '..5ssss44444444',
    '..54ss44444443',
    '...5444444443',
    '...544444ss43',
    '...54444sss43',
    '...5444444433',
    '...544444433',
    '...544444433',
    '..54444443',
    '..5444443',
    '..L444433',
    '.L444433',
    '.L44433',
    'L44433',
    'LC433',
    'LC33',
    'C3',
]
LONGE_ALTA = [
    '.33',
    '.3333',
    '..33333',
    '...333333',
    '....33333',
]
LONGE_BAIXA = [
    '.333',
    '..33333',
    '...3333',
]
# As pernas batem à vez: a de perto para baixo, a de longe para cima
RETA = [
    'PGssssssss',
    'PGssssssss',
    'PGmmmmmmmm',
]
SUBIDA = [
    'PG',
    'PGss',
    '.Gssss',
    '..ssssssss',
    '...mmmmmmm',
]
DESCIDA = [
    '....ssssss',
    '..ssssssss',
    '.Gsssmmmmm',
    'PGsmm',
    'PPGm',
    '.PP',
]

# Cada pose a nadar: a asa de perto e a ponta da de longe, com o canto de cada uma em relação à cara e ao cocuruto
ALTA = (ASA_A, -24, -3), (LONGE_ALTA, -11, -5)
MEIA_ALTA = (ASA_B, -26, -1), (LONGE_BAIXA, -11, -3)
PLANA = (ASA_C, -25, 1), None
MEIA_BAIXA = (ASA_D, -14, 3), None
BAIXA = (ASA_E, -14, 3), None
BATER = [ALTA, MEIA_ALTA, PLANA, MEIA_BAIXA, BAIXA, BAIXA, MEIA_BAIXA, PLANA, MEIA_ALTA, ALTA]
PERNA_PERTO = [DESCIDA, DESCIDA, RETA, RETA, RETA] * 2
PERNA_LONGE = [RETA, RETA, RETA, SUBIDA, SUBIDA] * 2
BOIAR = [1, 1, 1, 0, 0, 0, 0, 0, 0, 1]

# De pé, as abas chegam acima quando o corpo chega abaixo; a bainha conta-se do cocuruto
ABAS = {'player_run': [CIMA, ABERTA, BAIXO, ABERTA, CIMA, ABERTA, BAIXO, ABERTA],
        'player_jump': [ABERTA, BAIXO, BAIXO, BAIXO, ABERTA, ABERTA, CIMA, CIMA, CIMA, ABERTA]}
BAINHA = {'player_run': [21] * 8, 'player_jump': [21, 21, 21, 19, 18, 18, 20, 21, 21, 21]}


def forma(linhas, x, y, cores=COR):
    return {(x + i, y + j): cores[c] for j, l in enumerate(linhas) for i, c in enumerate(l) if c != '.'}


def camada(f, pontos):
    """Pinta por cima do que lá está: contorno preto por fora, sombra escura onde assenta noutra peça."""
    for x, y in pontos:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in pontos and 0 <= q[0] < f.img.width and 0 <= q[1] < f.img.height:
                f.put(*q, COR['1'] if f.px[q][3] and f.px[q][:3] != rgb(INK) else INK)
    for p, c in pontos.items():
        f.put(*p, c)


def despir(f, bainha):
    """Deixa só as pernas e os sapatos que saem do manto; devolve a cara."""
    antes = {p: f.px[p] for p in f.solid}
    cara = {(x, y): antes[x, y] for x in range(f.l, f.r + 1) for y in range(f.t, f.b + 1) if antes[x, y][:3] not in TOP}
    pernas = {p for parte in (f.legs, f.shoes, f.shorts) for p in parte if not f.swim and p[1] > bainha}
    f.img.paste((0, 0, 0, 0), (0, 0, *f.img.size))
    outline(f, pernas)
    for p in pernas:
        f.px[p] = rgb(SOMBRA) + (255,) if p in f.shorts else antes[p]
    return cara


def coser(f, asa, alta):
    """A asa nasce do manto: a dobra não leva linha."""
    corpo = {(x, y): f.px[x, y] for x in range(f.img.width) for y in range(f.img.height) if f.px[x, y][3]}
    camada(f, asa)
    for x, y in asa:
        q = x, y + (1 if alta else -1)
        if q not in asa and q in corpo:
            f.px[q] = corpo[q]


def cauda(f, x, y, comprimento):
    """Fina e mole, sempre em S: a onda corre do corpo para a ponta."""
    fase = f.n * math.tau / len(BATER) if f.move != 'player_run' else f.n * math.tau / 4
    alturas = [round(y + 2.6 * min(1, i / 7) * math.sin(i * .34 - fase)) for i in range(comprimento)]
    # A mediana de três tira os altos e baixos de uma coluna só
    alturas = [sorted(alturas[max(0, i - 1):i + 2])[1] for i in range(comprimento)]
    pontos, antes = {}, alturas[0]
    for i, cy in enumerate(alturas):
        grossura = 2 if i < comprimento - 3 else 1
        topo, fundo = min(cy, antes + grossura), max(cy + grossura, antes)
        for j in range(topo, fundo):
            pontos[x - i, j] = COR['5' if j == topo else '3']
        antes = cy
    camada(f, pontos)


def nadar(f):
    cara = despir(f, 0)
    sobe = BOIAR[f.n]
    perto, longe = BATER[f.n]
    if longe:
        camada(f, forma(longe[0], f.l + longe[1], f.crown + longe[2] + sobe))
    cauda(f, f.l - 14, f.crown + 5 + sobe, 18)
    for perna, x, y, cores in ((PERNA_LONGE[f.n], -23, 10, LONGE), (PERNA_PERTO[f.n], -21, 14, PERTO)):
        y -= 2 if perna is SUBIDA else 0
        camada(f, forma(perna, f.l + x, f.crown + y, cores))
    camada(f, forma(DEITADA, f.l - 15, f.crown - 3 + sobe))
    coser(f, forma(perto[0], f.l + perto[1], f.crown + perto[2] + sobe), perto[0] is ASA_A)
    return {(x, y + sobe): c for (x, y), c in cara.items()}


def de_pe(f):
    bainha = BAINHA[f.move][f.n]
    cara = despir(f, f.crown + bainha)
    cauda(f, f.l - 3, f.crown + bainha - 3, 22)
    # Encolhida, o manto perde linhas acima da curva de baixo
    manto = ABAS[f.move][f.n]
    camada(f, forma(manto[:21] + manto[21 + 21 - bainha:], f.l - 15, f.crown - 8))
    return cara


def vestir(f):
    for p, c in (nadar if f.swim else de_pe)(f).items():
        f.px[p] = c
