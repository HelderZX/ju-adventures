from corpo import HAIR, INK, SHOE, SHORTS, SKIN, TOP, middle, outline

CORES = {
    'k': INK, 'g': '#afbacd',
    '1': '#c64524', '2': '#ed7614', '3': '#ffa214', '4': '#ffc825', '5': '#ffda3f', '6': '#ffeb57', '7': '#ffffff',
    'u': '#8a4836', 'n': '#a25d42', 'm': '#bc724e', 's': '#d3865a', 'q': '#891e2b', 'r': '#c42430', 'R': '#ea323c', 'v': '#ff6b60',
}
LONGE = {**CORES, 'm': '#8a4836', 's': '#a25d42', 'R': '#c42430'}

# A metade de trás do tubo e o buraco, às escuras
TRAS = '''
........445555555444........
.....4455666666555544443....
...4455554444444444444333...
..4455433kkkkkkkkkkk34433...
.445553kkkkkkkkkkkkkk34433..
.44553kkkkkkkkkkkkkkkk33433.
'''
# A metade da frente, que tapa a cintura
FRENTE = '''
.4455................44333..
45776................544433.
4577665............554444333
4567666555555555555554444333
4556666665555555555544443332
.34555555555555555444443332.
.2344555555555444444433332..
...223344444444443333222....
'''
# A última linha funde-se com o tubo, sem contorno
CABECA = '''
...45555
..4567765
.456776555
.45566gk55
.45555kk5533
.3445555533333
.334455552222
..3344445111
.34455554
.344556654
.34556665
.44555665
.44555555
..455555
'''
RABO = '''
55
4565
.45665
.344555
..344455
'''
TRONCO = '''
..uuu
..mmm
.RmssR
.RRssRRm
.vRRRRRr
.vRRRRRr
.RRRRRrq
.RRRRRrq
'''
TRONCO_DEITADO = '''
..........mmsssss
...vvvvvvRssssssss
.RRvvvvRRRRsssssss
RRRRRRRRRRRrmssssm
rRRRRRRRRRRrqmmmm
.rrrrrrrrrrq
'''
BRACO_DEITADO = '''
ssss
.sssssss.
..mssssss
....mmmm
'''
# O fundo do fato de banho, que espreita por baixo da boia
FUNDO = '''
RRRRRRr
RRRRRRr
.RRRRr
'''
# A nadar, as pernas batem à vez
PERNAS_DEITADA = {
    'reta': '''
.Rssssssss
RRsssssssss
.mmmmmmmmmm
''',
    'subindo': '''
RR
Rsss
.ssssss
..msssssss
....mmmmmm
''',
    'cima': '''
.RRR
.sss
.sss
.mssssss
..msssssss
....mmmmmm
''',
    'descendo': '''
...sssssss
.sssssssss
Rssssmmmmm
Rmmm
''',
    'baixo': '''
.....sssss
...sssssss
.Rssssmmmm
Rsssm
Rssm
.R
'''}
# Onde a coxa fica na altura do corpo
COXA = {'reta': 0, 'subindo': 2, 'cima': 3, 'descendo': 0, 'baixo': 0}
BATER = 'reta subindo cima cima subindo reta descendo baixo baixo descendo'.split()

# Os braços de cá e de lá: pousados na boia, abertos, um atrás e outro à frente, a acenar
BRACOS = {
    'pousa': ('''
..sss
.sssm
sssm
msss
.msssss
...mmss
''', '''
mm
nmmm
.nnmmm
....mm
'''),
    'abre': ('''
ss...ss
sssssss
.mssssm
...mmm
''', '''
nn...mm
nmmmmm
.nnnn
'''),
    'solta': ('''
ss...ss
sssssss
.mssssm
...mmm
''', '''
nm
nmmm
.nnmmm
...nnm
'''),
    'alto': ('''
.ss
sss
sssm
..ssm
...ssm
....ssm
.....sssm
....ssssm
.....ssm
''', '''
....mm
nn.mmm
nmmmm
.nnn
''')}
# Onde cada braço encosta ao ombro
OMBROS = {'pousa': ((4, 0), (0, 0)), 'abre': ((6, 1), (0, 1)), 'solta': ((6, 1), (0, 0)), 'alto': ((9, 8), (0, 2))}

GESTO = {'player_run': 'pousa pousa abre solta pousa pousa solta abre'.split(),
         'player_jump': 'pousa pousa abre alto alto alto alto abre abre pousa'.split()}
# O atraso da boia em relação ao corpo e a inclinação (1: cabeça do pato para cima)
BALANCO = {
    'player_run': [(1, 0), (1, 1), (0, 1), (-1, -1)] * 2,
    'player_jump': [(0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0), (-1, -1), (-1, -1), (-1, 0), (0, 0)],
    'player_swim': [(0, 0), (0, 1), (1, 1), (1, 1), (1, 0), (1, 0), (0, -1), (0, -1), (0, -1), (0, 0)],
}


def peca(f, desenho, x, y, incl=0, solta=99, cores=CORES):
    """Uma peça com contorno até à linha solta; incl desce a ponta esquerda e sobe a direita."""
    cor = {}
    for j, r in enumerate(desenho.strip('\n').split('\n')):
        for i, c in enumerate(r):
            if c != '.':
                cor[x + i, y + j + (incl if i < 9 else -incl if i > 18 else 0)] = cores[c]
    outline(f, {p for p in cor if p[1] < y + solta})
    for p, c in cor.items():
        f.put(*p, c)


def pernas(f, antes, zona, dy):
    """As pernas originais, de chinelos e sem calções."""
    for p in zona:
        c = antes[p]
        if c in SHOE:
            c = CORES['ms'[SHOE[c]]]
        elif c in TOP:
            c = CORES['rrRvv'[TOP[c]]]
        elif c in SHORTS:
            c = CORES['nms'[SHORTS[c]]]
        elif c in SKIN:
            c = CORES['nnms'[SKIN[c]]]
        else:
            c = INK
        f.put(p[0], p[1] + dy, c)


def vestir(f):
    x, y = f.l, f.b
    antes = {p: f.px[p][:3] for p in f.solid}
    cabelo = {p for p, c in antes.items() if c in HAIR and p[1] <= y + (0 if f.swim else 3)}
    if f.swim:
        # O contorno dos pés levantados e da manga não é cabelo
        cabelo -= {p for p in cabelo if p[1] > y - 2 and not x - 7 <= p[0] <= x + 8}
    olhos = {p for p in antes if x <= p[0] <= x + 7 and f.t <= p[1] <= y and antes[p] not in TOP}
    f.img.paste((0, 0, 0, 0), (0, 0, *f.img.size))
    dy, incl = BALANCO[f.move][f.n]
    bx, by = (x - 9 if f.swim else x - 11), y - 1 + dy

    if f.swim:
        # A perna de lá vai quatro quadros atrás da de cá
        for atraso, d, cores in ((4, 2, LONGE), (0, 0, CORES)):
            perna = BATER[f.n - atraso]
            peca(f, PERNAS_DEITADA[perna], x - 18 + d, y + 3 + d - COXA[perna], cores=cores)
        peca(f, TRONCO_DEITADO, x - 9, y + 1)
    else:
        peca(f, RABO, bx - 4, by + 3 + incl)
        peca(f, TRAS, bx, by, incl)
        # Encolhidas, as pernas ficavam escondidas atrás da boia
        encolhe = f.move == 'player_jump' and 3 <= f.n <= 5
        pernas(f, antes, {p for p in antes if p[1] > y + 8}, 2 * encolhe)
        anca = middle(f.shorts)[0]
        peca(f, FUNDO, anca - 3, by + 11, solta=2)
        peca(f, TRONCO, x - 1, y + 1)
    for p in cabelo | olhos | f.face:
        f.px[p] = antes[p] + (255,)
    peca(f, FRENTE, bx, by + 4, incl)
    peca(f, CABECA, bx + 19, by - 4 - incl, solta=10)
    if f.swim:
        peca(f, BRACO_DEITADO, x + 3, y + 3)
    else:
        gesto = GESTO[f.move][f.n]
        for braco, (ox, oy), ombro in zip(BRACOS[gesto], OMBROS[gesto], (x - 1, x + 6)):
            peca(f, braco, ombro - ox, y + 4 - oy)
