"""Bando de pombos: o pombo que carrega, a meia-volta do inimigo, a Julia pendurada pela camisola e a pena."""
from PIL import Image

from gm import frames, rgb

CORES = {k: rgb('#' + v) for k, v in {
    '#': '131313', 'k': '1b1b1b', 'h': '272727', 'H': '3d3d3d',                       # contorno e cabelo
    '7': '4d4d4d', '5': '5d5d5d', '6': '707070', 'G': '858585', 'A': '9a9a9a', 'W': 'b4b4b4',  # penas
    't': '1e6f50', 'q': '28834e', 'T': '33984b', 'p': '7a09fa', 'P': 'b027fb',        # pescoço
    'o': 'c64524', 'O': 'e07438', 'l': '92a1b9', 'L': 'c7cfdd',                       # patas e bico
    'n': '060f05', 'S': 'd3865a', 's': 'bc724e', 'y': 'a25d42', 'z': '8a4836',        # pele
    'a': '7a09b3', 'b': '971dbf', 'c': 'b335cc', 'd': 'dc54e1',                       # camisola
    'u': '0069aa', 'v': '007fc2', 'U': '0098dc',                                      # calções
}.items()}


def poe(img, grelha, x, y, troca=None):
    """Pinta uma grelha de caracteres; '.' não pinta e '_' apaga."""
    px = img.load()
    for j, linha in enumerate(grelha.strip('\n').split('\n')):
        for i, c in enumerate(linha):
            if c in '. ' or not (0 <= x + i < img.width and 0 <= y + j < img.height):
                continue
            px[x + i, y + j] = (0, 0, 0, 0) if c == '_' else CORES[(troca or {}).get(c, c)]


def contorno(img):
    """Contorno de 1 px por fora, sem fechar os cantos (como nos originais)."""
    a, px = img.getchannel('A').load(), img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if not a[x, y] and any(0 <= i < w and 0 <= j < h and a[i, j]
                                   for i, j in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                px[x, y] = CORES['#']


# --- pombo que carrega ---------------------------------------------------------------------------
CABECA = '''
....6GG6......
...66L#55.....
...65##55.....
..tT5555......
.ttTT555......
PtttTT5.......
'''
CORPO = '''
...............tT55........
..............ttTT55.......
............7PtttTT5.......
...........77PPttTTp.......
..........7777PPPpp........
........55557755Ppp........
......555555555557.........
....7755555555557..........
....7555555555577..........
....H75555555577...........
.....H75555577.............
.......H777H...............
'''
CAUDA = '''
....77.
..GG75.
.6GGH75
GGHH6GH
HH6GG#H
.G6#...
'''
BICO = '''
lL.
lhh
hh.
'''
PERNA = '.O..o.\n'
GARRA = '''
.O..o.
.OOoo.
..Oo..
'''


# Por quadro: altura do corpo, da cabeça (que se atrasa) e da cauda, comprimento das pernas, e a asa de cá
# com o seu canto em relação ao corpo. 0 em cima, 1-3 batida, 4 em baixo, 5-7 recuperação.
BATER = [
    (14, 0, 0, 1, 3, -13, '''
...GG........
..GG6.66.....
..WG66G6.HH..
.WGG66G6.HHh.
.WGG6GG6hHHh.
.WGG6GG6hHH..
.WAG6GG66HH..
.WAGG6GG6HH..
..WAG6GG67H..
..WAGG6G67H..
...WAG6GG67..
...WAGG6G67..
....WAGGG67..
....WWAGG66..
.....WAAGG67.
......WAAG6..
.......WAG7..
'''),
    (14, 0, 0, 1, -1, -10, '''
..WW..............
.WGGWWW...........
.GG66GGWWW........
.GGG66GG66WW......
..GGGG66GG66WW....
..6GGGGG66GG66.HH.
...6GGGGGGGG66GHHh
....6GAGGGGGGG66Hh
.....6GAAGGGGGG66h
......66GAAAGGGG67
........66GAAAGG67
..........66GAAG7.
............6GG7..
'''),
    (13, 1, 1, 2, -2, -2, '''
GG................
6GGG.WWWWW........
66GGGAAAAAWWW.....
.66GGGAAAAAAAWW...
.766GGGAAAAAAAAW..
..766GGGAAAAAAAAA.
...7766GGGAAAAAAA.
.....77666GGAAAA7.
.........777777...
'''),
    (12, 1, 1, 2, 6, 3, '''
....WWW........
..WWAAAA.......
.WAAAAAAA......
WAAAAAAAAA.....
GAAAAAAAAAA....
7GAAAAAAAAAA...
.7GGAAAAAAAAA..
...7GGAAAAAAAG.
.....7GGAAAAGG6
......77GGAGG66
........76GG66.
..........766..
'''),
    (11, 1, 1, 3, 6, 4, '''
...WWA.........
..WAAAA........
.WAAAAAA.......
.WAAAAAAA......
.GAAAAAAA......
.7GAAAAAAA.....
..7GAAAAAAA....
...7GAAAAAAA...
....7GAAAAAAG..
.....7GGAAAGG6.
......76GGAGG6.
.......76GGAG66
........76GG6G6
.........766G6.
...........66..
'''),
    (11, 1, 0, 3, 1, 2, '''
......WWWA...
....WWAAAAA..
...WAAAAAAA7.
..WAAAAAAAG7.
.WAAAAAAGG7..
.WAAAAAGG7...
WAAAAAGG7....
GAAAAGG7.....
GGAAGG7......
6GG6G7.......
.6G67........
..6..........
'''),
    (12, 0, 0, 2, -2, 0, '''
..........WWWWW...
......WWWWAAAAAA..
...WWWAAAAAAAAAA..
.GGGAAAAAAAAAAAA..
GGGGGGAAAAAAAAG7..
.666GGGGGGAAAG7...
...7766666GG77....
'''),
    (13, 0, 0, 2, 0, -8, '''
......WW..........
....WWGGWW........
...WGGGG66GW......
..WGGGG66GGGW.....
..WGG66GGGG66..H..
.WGG6GGGG66GG6HHh.
.WG6GGG66GGGG66Hh.
.G6GG6.6GGGGGG66h.
GG6G....6GAAGGG66.
G6G......6GAAGG67.
.G........66GAG7..
...........6GG7...
'''),
]


def pombo(corpo, cabeca, cauda, pernas, ax, ay, asa):
    img = Image.new('RGBA', (32, 32))
    poe(img, PERNA * pernas, 12, corpo + 14)
    poe(img, GARRA, 12, corpo + 13 + pernas)
    poe(img, CAUDA, 3, corpo + 10 + cauda)
    poe(img, CORPO, 3, corpo + 3)
    poe(img, CABECA, 16, corpo + cabeca)
    poe(img, asa, 3 + ax, corpo + ay)
    contorno(img)
    poe(img, BICO, 25, corpo + cabeca + 1)
    return img


def flock():
    return [pombo(*q) for q in BATER]


# --- pombo solto -----------------------------------------------------------------------------------
CORPO_LIVRE = '''
...........777...........
.........77777PPttTT.....
......777555577PPPpp.....
...77555555555557pp......
..755555555555557........
.5555555555555577........
.H55555555555777.........
...H75555557HH...........
.....HHHooH..............
.........Oo..............
'''
CAUDA_LIVRE = '''
..GG6..
GGHH66G
6GGHHGG
GHH6GGH
.GG6...
'''
ASA_DESCE = '''
..WWWWWA...
.WAAAAAAA..
WAAAAAAAAA.
GAAAAAAAAA7
.GAAAAAAAA7
.7GAAAAAAG7
..7GAAAAGG.
...7GGAAG6.
....7G6GG6.
.....66.6..
'''
ASA_FUNDO = '''
..WWWA...
.WAAAAA..
.WAAAAA7.
.GAAAAAA7
.GAAAAAA7
.7GAAAAA7
..GAAAAA7
..7GAAAG6
...GGAAG6
...6GGAG6
...7G6GG.
....66.6.
'''
# Por quadro: altura do corpo, da cabeça e da cauda, e a asa com o seu canto; as de cima são as do pombo que carrega.
SOLTO = [
    (14, 0, 0, BATER[0][4:]),
    (14, 0, -1, BATER[1][4:]),
    (13, 0, 0, BATER[2][4:]),
    (12, 1, 1, (6, 4, ASA_DESCE)),
    (12, 0, 1, (7, 4, ASA_FUNDO)),
    (12, 0, 1, (2, 2, BATER[5][6])),
    (13, 0, 0, BATER[6][4:]),
    (13, 0, 0, BATER[7][4:]),
]


def flock_free():
    fs = []
    for corpo, cabeca, cauda, (ax, ay, asa) in SOLTO:
        img = Image.new('RGBA', (32, 32))
        poe(img, CAUDA_LIVRE, 1, corpo + 8 + cauda)
        poe(img, CORPO_LIVRE, 3, corpo + 5)
        poe(img, CABECA, 16, corpo + cabeca)
        poe(img, asa, 3 + ax, corpo + ay)
        contorno(img)
        poe(img, BICO, 25, corpo + cabeca + 1)
        fs.append(img)
    return fs


# --- Julia pendurada -----------------------------------------------------------------------------
# A cara e o cocuruto são os do player_run (quadro 3), sem lhes mexer.
ROSTO = '''
......hhHHkh.....
....HhkhhHHkH....
....HhhkkkkkhH...
...hkhkssssskh...
...HhkshhSShhkh..
...HhkhWnSSWnkh..
..hkhksWnSSWnhk..
..hhkkSSSSSSSkh..
..HhhksSSSSSshh..
...HhhksSSSskhh..
...hHhhkssskkh...
....hkkkkbakk....
'''
CABELO = '''
............hhhhhh
.........hhHHhhhkk
.....hhHHHhhhkkhhh
...hHHhhhkkkhhhhkk
.hHhhkkkkhhHHHhhhh
hhkk..hhHHhhhkkkhh
.k..hHHhhhkkkhhhkk
...hHhhkkkhhHHhhkh
..hhkk..hHHhhhkkhh
...k...hHhhkkkhhkk
......hhhkk.hhhkkh
.......kk..hhkkkhh
...........hk.hhkk
'''
PEITO = '''
....cbaccb.....
..cccbaccccc...
..cccbbcccccc..
'''
MEIO = '''
..ccbaccdccb...
..dccbccdcb....
..dcccbccbb....
'''
BARRIGA = '''
..dccccbcbb....
...dccccbcb....
...dccccbcb....
...cccccbbb....
'''
# Bicos da camisola: a linha marcada com '=' é o tecido que estica, repetida até chegar ao ombro.
BICO_A = '''
.dcb..............
.dccb.............
..ccb.............
=..dccb............
...dcccb..........
....dcccbb........
.....dcccbccbb....
......dccbcccccc..
.......dccbcccccc.
'''
BICO_B = '''
....dcb.
...dccb.
....cb..
=...dcb.
...dccb.
..ddccb.
ddccbcb.
ccccbcb.
cccbbcc.
'''
# O da gola nasce entre os ombros, sobe rente à nuca e acaba por cima da cabeça.
BICO_C = '''
.........dcb
........dccb
.........cb.
=.......dcb..
.......dccb.
.....dcccb..
....dccab...
...dccab....
.dcccab.....
.dccab......
.dccab......
.dccab......
.dcccab.....
.dcccabb....
.dccccabb...
.ddccccabbb.
..dccccccccc
'''
# Os antebraços pendem: 0 atirado para fora, 1 a cair, 2 junto ao corpo.
BRACO_A = ['''
...dccccccc
..dcccccccb
..dcccccbb.
..dcccbb...
.dccbb.....
.SSs.......
SSSs.......
.Ss........
''', '''
...dccccccc
...dccccccb
...dccccbb.
...dcccb...
...dccb....
...dccb....
...SSs.....
...SSs.....
....S......
''', '''
...dccccccc
...dccccccb
....dcccbb.
....dcccb..
....dccb...
....dccb...
.....dcb...
.....SSs...
.....SSs...
......S....
''']
BRACO_B = ['''
cccccccc...
bcccccccd..
bbccccccd..
..bbbcccd..
.....bccd..
......SSs..
......SSSs.
.......Ss..
''', '''
cccccccc...
bcccccccd..
bbccccccd..
...bccccd..
....bcccd..
....bccd...
....SSs....
....SSSs...
.....Ss....
''', '''
cccccccc...
bcccccccd..
bbccccccd..
...bbcccd..
.....bccd..
.....bccd..
......SSs..
......SSSs.
.......Ss..
''']
CALCOES = '''
.vvvvvuuu.
.vUUUUvvu.
.UUUUUvvu.
'''
PERNAS = ['''
.....UUUUv...
.....UUUUUS..
......vSSSSS.
........sSSS.
........sSSS.
........sSS..
........sSS..
........WWWW.
........cccc.
''', '''
.....UUUU....
.....UUUUU...
.....vUUSSS..
.......sSSSS.
........sSSSS
.........sSSWc
..........WWcc
...........cc.
''', '''
.....UUUU....
.....UUUU....
.....vUUUS...
......sSSS...
......sSSSS..
.......sSSS..
.......sSSS..
........WWWW.
........cccc.
''', '''
.....UUUU
.....UUUU
.....vUUU
.....sSSS
.....sSSS
.....sSSS
.....sSS.
.....sSS.
.....WWWW
.....cccc
''', '''
.....UUUU
....vUUUU
....vUUU.
....sSSS.
....sSSS.
...sSSS..
...sSS...
...sSS...
...WWW...
...cccc..
''', '''
.....UUUU
....vUUUU
....vUUU
...sSSSS
..sSSSS
.sSSS
cWSS
cWW
.cc
''', '''
.....UUUU
.....UUUU
....vUUUU
cWSSSSSS.
cWSSSSS..
cWsss....
''', '''
.....UUUU
.....vUUUU
.....vUUSS
...sSSSSS
..WSSSss.
.cWWss...
.ccW.....
''']
SOMBRA = dict(zip('USsWcv', 'uyzGau'))  # a perna de lá


def camada(img, *pecas):
    """Junta grelhas numa só mancha, com um contorno à volta, por cima do que já lá está."""
    nova = Image.new('RGBA', img.size)
    for peca in pecas:
        poe(nova, *peca)
    contorno(nova)
    img.alpha_composite(nova)


def bico(grelha, x, ponta, fim):
    """Peça de um bico esticado entre a altura da pata e a do ombro."""
    linhas = grelha.strip('\n').split('\n')
    n = next(k for k, l in enumerate(linhas) if l[0] == '=')
    linhas[n:n + 1] = [linhas[n][1:]] * max(0, fim - ponta - len(linhas) + 2)
    return '\n'.join(linhas), x, ponta


# Onde as patas pegam: costas, ombro da frente e gola. Cada ponta sobe quando o seu pombo bate.
FASE = (0, 3, 5)
PUXAO = (1, 1, 0, 0, -1, -1, 0, 0)
PEGA = [[(x, y + PUXAO[(i + f) % 8]) for (x, y), f in zip(((4, 16), (31, 15), (18, 3)), FASE)] for i in range(8)]
# Ordem: B atrás da Julia (os dedos somem-se no tecido), depois a Julia, C e A.
PATA = [(14, 30), (14, 30), (14, 30), (14, 29), (14, 29), (14, 29), (14, 29), (14, 30)]

# Julia por quadro: o peso desce e sobe no peito e o tronco inclina-se; ancas, pernas, cabeça e cabelo chegam depois.
DESCE = (0, 1, 1, 1, 0, -1, -1, -1)
CABECA_DESCE = (-1, 0, 1, 1, 1, 0, -1, -1)
INCLINA = (0, 1, 1, 1, 0, -1, -1, 0)
ANCAS = (0, 0, -1, -1, 0, 0, 1, 1)
PERNAS_X = (1, 0, -1, -1, -1, 0, 1, 1)
POSE_A = (1, 0, 0, 1, 1, 2, 2, 1)
POSE_B = (2, 1, 1, 1, 2, 0, 0, 0)
OLHA_PARA_BAIXO = (3, 4)
# A onda corre da nuca para as pontas: desvio de cada troço de 3 colunas, da ponta à raiz.
ONDA = (
    (1, 0, 0, -1, 0, 0), (2, 1, 0, 0, 0, 0), (1, 1, 1, 0, 0, 0), (0, 1, 1, 1, 0, 0),
    (-1, 0, 0, 1, 0, 0), (-2, -1, 0, 0, 0, 0), (-1, -1, -1, 0, 0, 0), (0, -1, -1, -1, 0, 0),
)


def onda(grelha, desvios):
    linhas = grelha.strip('\n').split('\n')
    w, h = len(linhas[0]), len(linhas)

    def cor(x, y):
        y -= 2 + (desvios[x // 3] if x < w else 0)
        return linhas[y][x] if 0 <= y < h and 0 <= x < w else '.'

    def fio(x, y):  # um píxel preso só por um lado, deixado pelo degrau entre troços
        return x < w - 1 and sum(cor(*p) != '.' for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))) < 2

    return '\n'.join(''.join('.' if fio(x, y) else cor(x, y) for x in range(w)) for y in range(h + 4))


def julia(i):
    img = Image.new('RGBA', (40, 44))
    y, yc, x, xp = 20 + DESCE[i], 8 + CABECA_DESCE[i], 13 + INCLINA[i], PERNAS_X[i]
    (xa, ya), (xb, yb), (xc, ygola) = PEGA[i]
    camada(img, (onda(CABELO, ONDA[i]), 0, yc - 1))
    camada(img, (PERNAS[(i + 4) % 8], 14 + xp, y + 12, SOMBRA))
    camada(img, (PERNAS[i], 11 + xp, y + 12), (BRACO_B[POSE_B[i]], 25, y + 2), (BRACO_A[POSE_A[i]], 5, y + 2),
           (CALCOES, 14 + ANCAS[i], y + 10), (BARRIGA, 13 + ANCAS[i], y + 6),
           (MEIO, 13, y + 3), (PEITO, x, y),
           bico(BICO_A, xa - 2, ya - 1, y + 2), bico(BICO_B, xb - 5, yb + 1, y + 2),
           bico(BICO_C, xc - 9, ygola - 1, y + 1))
    camada(img, (ROSTO.replace('WnSSWn', 'WWSSWW', 1) if i in OLHA_PARA_BAIXO else ROSTO, 12, yc))
    return img


def player_fly():
    return [julia(i) for i in range(8)]


# --- meia-volta do inimigo -----------------------------------------------------------------------
PEITO_FRENTE = '''
...tTTTt...
..ttTTTtt..
.PPtttttpp.
.PPPPtpppp.
775PPPPp557
75555555557
75555555557
75555555557
77555555577
.7755555777
..77755777.
....HHHHh..
'''
LEQUE = '''
.HGHGHGHGH.
.HGHGHGHGH.
.6G6G6G6G6.
..G6.G6.G..
'''
PES = '''
O...o
O...o
OO.oo
'''
ASA_ABERTA = '''
.......GG...
...WWW.6GG..
..WGGGW66GG.
.WGGGGGG66GG
WGGGG6GGG66G
AGGGG66GGG66
AAGGGG66GGG.
GAAGGGG66G6.
.GAAGGGG66..
..6GGGGG6...
....6666....
'''
ASA_CAIDA = '''
..WWWA......
.WAAAAAA....
WAAAAAAAAA..
AAAAAAAAAAG.
GAAAAAAAAAGG
.GGAAAAAAGGG
...GGAAAAGG6
.....GGAGG66
......6GG66G
.......66G66
........6.6.
'''
# Primeiro tempo da travagem, ainda do tamanho do inimigo: levanta o peito e abre a asa.
TRAVA = '''
..........WWGG...........
.........WGG66G..........
.........WGG66GG.........
........HWGG66GG6........
........HWGGG66GG........
.......hHWGGG66GG........
..6GG6.hHGGGG66G.........
.5#L56.hH6GGG66G.........
.5##55tHH6GGGG6..........
.5555TtthH6GGG67.........
..77TTttPp6GG6757........
...TqttPp755555557.......
....PPpp75555555557......
.....pp75555555555756....
......7555555555557HGG6..
.......H755555555H7GGHHG.
.........H77557HH..HGG6G.
............HooH....G6...
.............oO..........
.............Oo..........
'''


def espelho(grelha):
    return '\n'.join(l[::-1] for l in grelha.strip('\n').split('\n'))


def de_frente(cabeca, asa, y_asa, corpo):
    """O pombo aprumado, de peito para nós; a cabeça olha para a esquerda ou já para a direita."""
    img = Image.new('RGBA', (32, 32))
    y = corpo
    camada(img, (LEQUE, 10, y + 15))
    camada(img, (espelho(asa), 1, y + y_asa), (asa, 19, y + y_asa))
    camada(img, (PES, 13, y + 15))
    if cabeca == 'esquerda':
        camada(img, (PEITO_FRENTE, 10, y + 4), (espelho(CABECA), 6, y))
        poe(img, espelho(BICO), 8, y + 1)
    else:
        camada(img, (PEITO_FRENTE, 10, y + 4), (CABECA, 11, y))
        poe(img, BICO, 20, y + 1)
    return img


def flock_turn():
    inimigo = Image.new('RGBA', (32, 32))
    inimigo.alpha_composite(frames('pidgeon')[0], (3, 10))
    trava = Image.new('RGBA', (32, 32))
    camada(trava, (TRAVA, 4, 7))
    poe(trava, espelho(BICO), 2, 14)
    return [inimigo, trava, de_frente('esquerda', ASA_ABERTA, 3, 8), de_frente('direita', ASA_CAIDA, 5, 7),
            pombo(*BATER[5]), pombo(*BATER[7])]


# --- pena ------------------------------------------------------------------------------------------
# A pena embala à volta do meio, com o cálamo (só a linha escura) sempre à esquerda; as pontas atrasam-se.
PENAS = [('''
......W..
.....WA..
....WA6..
...WA6...
..WA6....
..66.....
''', ((1, 7), (0, 8))), ('''
.........
.....WWW.
...WWAA..
..WAA66..
..666....
''', ((1, 6), (0, 7))), ('''
.........
.........
.WWWW....
.6AAAWW..
..666AAA.
''', ((0, 4),)), ('''
.........
..W......
..AWW....
..6AAW...
...6AAW..
....6AAW.
.....66..
''', ((1, 1), (0, 0))), ('''
.........
.........
.WWW.....
.AAAWWW..
..66AAAW.
....666..
''', ((0, 2),)), ('''
.........
.........
......WW.
..WWWWAA.
.WAAA66..
..66.....
''', ((0, 6),))]


def feather():
    fs = []
    for barbas, calamo in PENAS:
        img = Image.new('RGBA', (9, 9))
        camada(img, (barbas, 0, 1))
        for ponto in calamo:
            img.putpixel(ponto, CORES['#'])
        fs.append(img)
    return fs


def desenhos():
    return {'flock': flock(), 'flock_turn': flock_turn(), 'flock_free': flock_free(), 'player_fly': player_fly(), 'feather': feather()}
