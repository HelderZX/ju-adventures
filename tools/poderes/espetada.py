"""Espetada: o espadarte que a Julia monta e os peixinhos que ficam enfiados no bico."""
from math import pi, sin

from PIL import Image

W, H = 104, 60
CORES = {
    '#': '#131313',
    # espadarte, do escuro para o claro
    '1': '#8e251d', '2': '#c64524', '3': '#d35c2e', '4': '#e07438', '5': '#e68e43', '6': '#edab50',
    'W': '#c7cfdd', 'V': '#aebacc', 'w': '#92a1b9',
    # Julia
    'x': '#1b1b1b', 'y': '#272727', 'z': '#3d3d3d',
    'S': '#d3865a', 'T': '#bc724e', 'U': '#a25d42', 'o': '#060f05', 'J': '#b4b4b4', 'j': '#858585',
    'I': '#f389f5', 'P': '#e765f9', 'F': '#db3ffd', 'H': '#9f3a9b',
    'L': '#0098dc', 'K': '#007fc2', 'N': '#0069aa',
    # peixinhos: tamboril, raia e peixe-balão
    'e': '#e661fa', 'a': '#db3ffd', 'b': '#bc3ccd', 'c': '#93388f', 'd': '#622461', 'm': '#3b1443',
    't': '#e69c69', 'r': '#bf6f4a', 'p': '#a45b3f', 'q': '#8a4836', 's': '#743a2f', 'u': '#5d2c28',
    'k': '#99e65f', 'l': '#5ac54f', 'G': '#33984b', 'D': '#29854d', 'g': '#1e6f50', 'E': '#134c4c',
}
CORES = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, v in CORES.items()}


def grelha(texto):
    return [linha.strip() for linha in texto.strip().splitlines()]


def por(tela, linhas, x0, y0, desvio=None):
    """Põe uma grelha na tela (dicionário de píxeis); `desvio(x)` sobe ou desce cada coluna."""
    for y, linha in enumerate(linhas):
        for x, c in enumerate(linha):
            if c != '.':
                tela[x0 + x, y0 + y + (desvio(x0 + x) if desvio else 0)] = CORES[c]


def contornar(tela):
    """Contorno de 1 px por fora da silhueta, com os cantos em diagonal como no jogo."""
    for x, y in list(tela):
        for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            tela.setdefault(p, CORES['#'])


def alisar(tela, xs):
    """Tira ao dorso e à barriga as mossas de 1 ou 2 px que o degrau da ondulação deixa."""
    for lado in (min, max):
        borda = {x: lado(y for a, y in tela if a == x) for x in xs}
        for largo in (1, 2):
            for x in xs[1:-largo]:
                fora, y = borda[x - 1], borda[x]
                if y != fora == borda[x + largo] and all(borda[x + i] == y for i in range(largo)):
                    for i in range(x, x + largo):
                        if (y < fora) == (lado is min):
                            del tela[i, y]
                        else:
                            tela[i, fora] = tela[i, y]
                        borda[i] = fora


def tapar(corpo, fundo, topo):
    """Fecha a tinta as nesgas de água entre o corpo e o peixe, abaixo da linha `topo`, e os píxeis soltos."""
    cheio = set(corpo) | set(fundo)
    vistos = set()
    for x, y in corpo:
        for semente in ((x, y + 1), (x + 1, y), (x - 1, y)):
            if semente in cheio or semente in vistos:
                continue
            bolsa, pilha = {semente}, [semente]
            while pilha and len(bolsa) < 200:
                a, b = pilha.pop()
                for v in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)):
                    if v not in cheio and v not in bolsa:
                        bolsa.add(v)
                        pilha.append(v)
            vistos |= bolsa
            if len(bolsa) < (30 if min(b for _, b in bolsa) >= topo else 3):
                fundo.update(dict.fromkeys(bolsa, CORES['#']))


def imagem(camadas, w=W, h=H):
    im = Image.new('RGBA', (w, h))
    for tela in camadas:
        for p, cor in tela.items():
            assert 0 <= p[0] < w and 0 <= p[1] < h, p
            im.putpixel(p, cor)
    return im


# --- espadarte -------------------------------------------------------------------------------
PX, PY = 2, 16          # canto do espadarte no quadro

CORPO = grelha("""
    ...........................55555555555555553555555............
    .......................5555555555555555555524455555...........
    ..................5555545554444444444444444244441155..........
    .........5....5555444444424442444244424444424444WW115.........
    .........455554442444244442224222422244444424444WW##115.......
    .........444444444222422244444444444444444432444wW##44455.....
    .........3344432333234423332333233323332333324444ww44444455...
    .........23333332223222322232223222322233333244444414444444555
    .........22222333333333333333333333333333333244444441111111111
    ...........2222222222133313333333333333333332344443333322.....
    ..............22222222111311112331333133313323334333332.......
    ..................2222222222221112111211122223333322..........
    .....................22222222222222222222222223322............
    ........................222222222222222222222222..............
    ...............................22222222222222.................
""")                    # linhas 13 a 27, tronco e cabeça

CAUDA = grelha("""
    .65.......
    .655......
    ..654.....
    ..6543....
    ..65432...
    ...6543...
    ...65432..
    ...65432..
    ....65432.
    ....654323
    ....655432
    ....655443
    ....654443
    ....554433
    ....544332
    ...5544332
    ...5443221
    ...5432...
    ..5543....
    ..5432....
    ..542.....
    .553......
    .543......
    .43.......
""")                    # linhas 6 a 29

DORSAL = grelha("""
    ..6543.......
    ...6543......
    ...6543......
    ...65432.....
    ..654432.....
    ..654432.....
    .65443432....
    .654434323...
    65443443233..
""")                    # linhas 4 a 12
PONTA = {               # linhas 1 a 3: tombada para trás, em repouso, direita
    -1: ['65', '6655', '.6654'],
    0: ['.66', '.6655', '..654'],
    1: ['..66', '..655', '..6543'],
}

VENTRAL = {             # por linha: recuo e cores
    'atras': [(0, '5432'), (-1, '5432'), (-2, '543'), (-4, '5543'), (-5, '543')],
    'recua': [(0, '5432'), (0, '5432'), (-1, '543'), (-2, '543'), (-3, '543')],
    'meio': [(0, '5432'), (0, '5432'), (0, '543'), (0, '543'), (-1, '543'), (-2, '54')],
    'baixo': [(0, '5432'), (0, '5432'), (0, '543'), (1, '543'), (1, '54'), (1, '54')],
}
BICO = ['5555566666666666666666666666666666666', '3333333333333322']
BICO_X, BICO_Y = 62, 20


def onda(x, t):
    """Subida (px) da coluna x do espadarte no tempo t (0 a 1): cresce e atrasa-se até à cauda."""
    d = max(0, 48 - x) / 48
    return round((1 + 2 * d) * sin(2 * pi * (t - .62 * d)))


def esticar(linhas, n, fim=31):
    """Alonga (n > 0) ou encolhe (n < 0) uma grelha n colunas, repartidas para trás da coluna `fim`."""
    cols = list(range(len(linhas[0])))
    for i in range(abs(n)):
        x = fim - 4 * i
        cols[x:x + 1] = [x, x] if n > 0 else []
    return [''.join(linha[x] for x in cols) for linha in linhas]


def espadarte(desvio, ventral='meio', ponta=0, dx=0, estica=0):
    """Os píxeis do espadarte. `ponta` é o alto da barbatana dorsal; `estica` alonga-o para trás."""
    tela, tronco = {}, {}
    x0, y0 = PX + dx, PY
    f = lambda x: desvio(x - x0)
    for i, (r, cores) in enumerate(VENTRAL[ventral]):
        por(tela, [cores], x0 + 36 + r, y0 + 27 + i + desvio(37))
    por(tela, PONTA[ponta] + DORSAL, x0 + 36, y0 + 1 + desvio(40))
    por(tronco, esticar(CORPO, estica), x0 - estica, y0 + 13, f)
    alisar(tronco, range(x0 + 10 - estica, x0 + 54))
    por(tela, CAUDA, x0 - estica, y0 + 6, f)
    tela.update(tronco)
    for x, y in list(tela):         # tapa a fenda entre peças que ondulam em degraus diferentes
        if (x, y + 2) in tela:
            tela.setdefault((x, y + 1), tela[x, y])
    por(tela, BICO, x0 + BICO_X, y0 + BICO_Y + desvio(BICO_X))
    contornar(tela)
    return tela


NADO_VENTRAL = ['meio', 'baixo', 'baixo', 'meio', 'recua', 'atras', 'atras', 'recua']
NADO_PONTA = [0, 1, 1, 0, 0, -1, -1, 0]


def nado(i):
    return espadarte(lambda x: onda(x, i / 8), NADO_VENTRAL[i], NADO_PONTA[i])


def mount():
    return [imagem([nado(i)]) for i in range(8)]


# --- Julia -----------------------------------------------------------------------------------
CARA = grelha("""
    ......yzzzyz....
    ....zzyxzzzyz...
    ..yyxxyyxyyxy...
    .yzzyxxxxxxxyx..
    yzzyyxUTTTTTxx..
    yzyyxUTyySSyyx..
    xxyyxTyJoSSJo...
    zyxxxTSJoSSJo...
    yyyyxTSSSSSST...
    yyyyxxTUWWUS....
    yyyxxxxTTTT.....
""")
MADEIXA = grelha("""
    ........zzyzzyyy
    ....zzzzyyzzyyyy
    .zzzyyyzzyyyyxyy
    zyyzzyyyyyxyyyyy
    .yyyyyxyyyyyxxyy
    ..xyyyyyxxyyyyxx
    ...xx.yyyyyyxxxx
    ......xxyyyxxxxx
    .........xxxxxxx
""")
TRONCO = grelha("""
    ........FPPPP
    .......FIIPPP
    ......FPIPPPF
    .....FPIPPPFF
    ....FPPPPPFFH
    ...FFPPPPFFH.
    ..HFFPPFFFH..
    ..HHFFFFHH...
""")
PERNA = {
    'meio': grelha("""
        .KLLLLK........
        KLLLLLKTS......
        KKLLLLKSSSS....
        NKKLLKTSSSSS...
        .NNNN.UTTSSS...
        .......UTSSS...
        .......TSST....
        ......TSST.....
        ......JJJ......
        .....JJJJJ.....
        .....HHHHH.....
    """),
    'atras': grelha("""
        .KLLLLK........
        KLLLLLKTS......
        KKLLLLKSSSS....
        NKKLLKTSSSSS...
        .NNNN.UTTSSS...
        ......UTSSS....
        ....UTSSST.....
        ..HJJTSST......
        .HJJJJT........
        .HJJJ..........
        ..HJ...........
    """),
    'frente': grelha("""
        .KLLLLK........
        KLLLLLKSSS.....
        KKLLLLSSSSSS...
        NKKLLKTSSSSSS..
        .NNNN.UTTSSSS..
        ........UTSSS..
        .........TSST..
        .........TSST..
        .........JJJ...
        ........JJJJJJ.
        ........HHHHHH.
    """),
}
BRACO = {               # do ombro à mão, conforme a mão está abaixo do ombro
    1: grelha("""
        PPPPPP......
        FPPPPPPPSS..
        .HHFFFFFSSS.
        ....HHH.TT..
    """),
    2: grelha("""
        PPP.........
        FPPPPPP.....
        .HFPPPPPSS..
        ...HHFFFSSS.
        .....HH.TT..
    """),
    3: grelha("""
        PPP.........
        FPPPP.......
        .FPPPPP.....
        .HFFPPPPSS..
        ...HHFFFSSS.
        .....HH.TT..
    """),
    4: grelha("""
        PPP.........
        FPPP........
        FPPPP.......
        .FPPPPP.....
        .HFPPPPPSS..
        ..HHFFFFSSS.
        .....HH.TT..
    """),
}

SOMBRA = str.maketrans('IPFST', 'FFHTU')         # o braço de lá, à sombra do tronco
BRACO_ALTO = {          # só na estocada: o braço de cá, do ombro para cima, e o seu canto no tronco
    'tras': ((-1, -9), grelha("""
        .SSS.........
        SSSSS........
        SSSST........
        .TSPPF.......
        ..FPPPF......
        ...FPPPF.....
        ....FPPPF....
        .....FPPPP...
        ......FPPPPP.
        .......FPPPPP
        ........FPPPP
        .........HFPP
        ..........HF.
    """)),
    'alto': ((3, -14), grelha("""
        ..SSS...
        .SSSSS..
        .SSSST..
        ..TSS...
        ..PPPF..
        ..IPPF..
        ..IPPF..
        ..IPPF..
        ..PPPF..
        ..FPPPF.
        ..FPPPP.
        ..HFPPPP
        ..HFPPPP
        ...FPPPP
        ...HFPPP
        ....HFPP
        .....HF.
    """)),
    'desce': ((0, -9), grelha("""
        .SSS........
        SSSSS.......
        SSSST.......
        .TSPF.......
        .FPPP.......
        .FPPPF......
        .FPPPPP.....
        ..FPPPPPP...
        ..HFPPPPPPP.
        ...HHFPPPPPP
        .....HHFPPPP
        .......HFPP.
        .........HF.
    """)),
}
MADEIXA_CURTA = grelha("""
    ..zzy
    .zzyy
    zzyyy
    zyyxy
    xyyyy
    .xyyx
    ...xx
""")
MADEIXA_MEIA = grelha("""
    ....zzyzzyyy
    ..zzyyzzyyyy
    .zyyzzyyyyxy
    zyyyyyyxyyyy
    .xyyyyxyyxxy
    ..xxyyyxyyxx
    ....xyyyyxxx
    .....xxyyxxx
    ......xxxxxx
""")


def cabeca_de(cx, cy, madeixa, cabelo):
    """Cara e cabelo; `cabelo(d)` é a subida da madeixa à distância d (0 a 1) da nuca."""
    rosto = {}
    esquerda = cx + 3 - len(madeixa[0])
    por(rosto, madeixa, esquerda, cy + 3, lambda x: round(cabelo((cx + 3 - x) / 16)))
    alisar(rosto, range(esquerda, cx + 3))
    por(rosto, CARA, cx, cy)
    contornar(rosto)
    return rosto


def julia(x0, y0, mao, perna, cabeca, cabelo, baixa=0, alto=None, madeixa=MADEIXA):
    """As camadas da Julia sentada: corpo, cabeça e, na estocada, o braço no ar. (x0, y0) é o canto do
    tronco, `mao` a altura da mão na barbatana, `cabeca` o desvio da cabeça e `baixa` as linhas que o
    tronco encolhe com o peso."""
    corpo, erguido = {}, {}
    por(corpo, PERNA[perna], x0 + 1, y0 + 8)
    y0 += baixa
    braco = BRACO[max(1, min(4, mao - y0 - 2))]
    if alto:
        por(corpo, [linha.translate(SOMBRA) for linha in braco], x0 + 9, y0 + 2)
        (bx, by), linhas = BRACO_ALTO[alto]
        por(erguido, linhas, x0 + bx, y0 + by)
        contornar(erguido)
    por(corpo, TRONCO[:5 - baixa] + TRONCO[5:], x0, y0)
    if alto:                        # o ombro nasce do tronco, sem contorno pelo meio
        erguido = {p: c for p, c in erguido.items() if c != CORES['#'] or p not in corpo}
    else:
        por(corpo, braco, x0 + 9, y0 + 2)
    contornar(corpo)
    rosto = cabeca_de(x0 + 4 + cabeca[0], y0 - 11 + cabeca[1], madeixa, cabelo)
    return [corpo, rosto, erguido]


def montada(peixe, menina):
    corpo, rosto = menina[:2]
    tapar({**corpo, **rosto}, peixe, min(y for _, y in corpo) + 5)
    return imagem([peixe, *menina])


ASSENTO = [-2, -3, -2, 0, 2, 2, 1, -1]      # ela flutua quando o dorso desce e aterra um quadro depois
ENCOLHE = [0, 0, 0, 0, 1, 1, 1, 0]
CABECA = [(0, 0), (0, 0), (-1, 0), (-1, -1), (0, -1), (1, 0), (1, 0), (0, 0)]
PERNAS = ['atras', 'meio', 'frente', 'frente', 'meio', 'meio', 'atras', 'atras']


def ride():
    q = []
    for i in range(8):
        cabelo = lambda d: 3 * max(0, d) * sin(2 * pi * (i / 8 - .6 - .4 * d))
        q.append(montada(nado(i), julia(19, 20 + ASSENTO[i], 24 + onda(40, i / 8), PERNAS[i],
                                         CABECA[i], cabelo, ENCOLHE[i])))
    return q


PERNA['passa'] = grelha("""
    .KLLLLK..........
    KLLLLLSSSST......
    KKLLLSSSSSSST....
    NKKLLTSSSSSSSST..
    .NNNNUUUTSSSSSJJ.
    ........UUTTSJJJH
    ............JJJJH
    .............JJH.
""")
DEITADA = grelha("""
    ..........FFFFFFF..........
    .JJJ...FHFFFFPPIIIIIIIPPSS.
    .SSSSNNLFHFFPPPIIIPPPPPPSSS
    jjSSSNNLPHPPPPPPPPPPPPFFTT.
    jUSSKKKLHPPPPPPPP..........
    jUUUUNNNFHFFFFFF...........
    ........FHFF...............
""")
AGACHADA = grelha("""
    ..........FPPPP.......
    .......FFPIIPPPPP.....
    .....FFPPIPPPPPPPPPSS.
    ....FPPPPPPFHHFFFFFSSS
    ..KFFPPPPFFH....HH.TT.
    .KLLHFFFFHHSST........
    KLLLLHHHSSSSSST.......
    KLLLLKTSSSSSSSU.......
    NKLLKTTUUTSSSU........
    .NNNUTTTSSSU..........
    JJJJTSSSST............
    HJJJJ.................
""")


def ride_mount():
    """Da Julia a nadar à Julia sentada: agarra-se, puxa os joelhos, passa a perna, senta-se."""
    def inteira(linhas, x0, y0, cx, cy, cabelo):
        corpo = {}
        por(corpo, linhas, x0, y0)
        contornar(corpo)
        return [corpo, cabeca_de(cx, cy, MADEIXA_CURTA, cabelo)]

    poses = [
        inteira(DEITADA, 14, 23, 24, 12, lambda d: 0),
        inteira(AGACHADA, 19, 21, 25, 10, lambda d: 0),
        julia(19, 16, 24 + onda(40, 2 / 8), 'passa', (0, 0), lambda d: 2 * d, madeixa=MADEIXA_MEIA),
        julia(19, 19, 24 + onda(40, 3 / 8), 'frente', (-1, 0), lambda d: -4 * d, madeixa=esticar(MADEIXA, -2, 11)),
    ]
    return [montada(nado(i), pose) for i, pose in enumerate(poses)]


# A estocada: o recuo (antes do contacto), o esticão (no contacto), a travagem e dois de regresso a ride.
ESTOCADA = [
    dict(t=.95, forca=1, dx=-5, estica=-4, ventral='baixo', ponta=1, x=13, y=19, perna='frente',
         cabeca=(-2, 1), baixa=1, cabelo=lambda d: -2 * d),
    dict(t=.5, forca=.35, dx=2, estica=3, ventral='atras', ponta=-1, x=21, y=19, perna='atras',
         cabeca=(2, 1), baixa=1, cabelo=lambda d: -.5 * d, alto='tras', madeixa=esticar(MADEIXA, 3, 11)),
    dict(t=.55, forca=1, dx=2, estica=-2, ventral='baixo', ponta=1, x=22, y=20, perna='frente',
         cabeca=(1, 0), baixa=1, cabelo=lambda d: -5 * d * d, alto='alto'),
    dict(t=.75, forca=.8, dx=1, estica=0, ventral='meio', ponta=1, x=20, y=20, perna='meio',
         cabeca=(1, 0), baixa=0, cabelo=lambda d: -4 * d, alto='desce'),
    dict(t=.9, forca=1, dx=0, estica=0, ventral='recua', ponta=0, x=19, y=18, perna='atras',
         cabeca=(0, 0), baixa=0, cabelo=lambda d: 1 * d),
]


def ride_stab():
    q = []
    for e in ESTOCADA:
        desvio = lambda x: round(e['forca'] * onda(x, e['t']))
        bicho = espadarte(desvio, e['ventral'], e['ponta'], e['dx'], e['estica'])
        q.append(montada(bicho, julia(e['x'], e['y'], 24 + desvio(40), e['perna'], e['cabeca'], e['cabelo'],
                                      e['baixa'], e.get('alto'), e.get('madeixa', MADEIXA))))
    return q


# --- peixinhos enfiados ----------------------------------------------------------------------
PEIXES = {              # dois quadros cada; o furo é o centro do quadro
    'skewer_fish1': [((1, 2), """
        ..........55........
        .........655........
        ........6554........
        ........6544.......4
        665...5555544.....44
        ..665555#W#444...443
        .....555W#W4444.443.
        .....511#W#4444443..
        ......444444333343..
        ......3444433332.443
        .......33333322...43
        .........2222......3
    """), ((1, 2), """
        .........55.........
        ........655......4..
        5.......6554.....44.
        5.......6544.....443
        .5....5555544....443
        ..665555#W#444..443.
        .....555W#W4444443..
        .....511#W#4444443..
        ......444444333.443.
        ......3444433332.43.
        .......33333322..3..
        .........2222.......
    """)],
    'skewer_fish2': [((2, 1), """
        .WW.............
        .WWe............
        ....e...........
        .....ee.........
        ......eeaab.....
        ....eeaaaaabcb..
        ...e#W#aaabcb.ee
        ...aW#Waaabcbeea
        ...a#W#aaabcbabb
        ...aaaaaaabcbbcb
        ..WmWmWmcabcb.cb
        ...mmmmmcabcb...
        ..W.WmWmcabc....
        ...cbbbbbbcc....
        ....ccccccc.....
    """), ((2, 1), """
        ................
        ................
        WWee............
        WW..ee..........
        ......eeaab.....
        ....eeaaaaabcb..
        ...e#W#aaabcb...
        ...aW#Waaabcb...
        ...a#W#aaabcb.ee
        ...aaaaaaabcbeab
        ...WmWmWcabcbabb
        ...WmWmWcabcbbcb
        ...cbbbbbbcc..cc
        ....ccccccc.....
    """)],
    'skewer_fish3': [((4, 2), """
        ......tt.......
        .....trrt......
        ....trpprt.....
        ...trppqprt....
        ..trppqppprt...
        .tr#W#pqpprt...
        .rpW#Wppqppr...
        tpp#W#ppppprttt
        rrrrrrrrrrrrrrrt
        qpp#W#ppppps..t
        .qpW#Wppqpps...
        .sq#W#pqppq....
        ..sqppqppqs....
        ...sqppqqs.....
        ....sqqqs......
        .....sss.......
    """), ((4, 3), """
        .....ttt.......
        ...ttrrrt......
        ..trpppprt.....
        .trppqqpprt....
        .tr#W#pqpprt...
        .rpW#Wppqppr...
        tpp#W#pppppr..t
        rrrrrrrrrrrrrrt
        qpp#W#pppppsrr.
        .qpW#Wppqpps...
        .sq#W#pqqpps...
        .sqppqqpppq....
        ..sqpppppq.....
        ...ssqqqs......
        .....sss.......
    """)],
    'skewer_fish4': [((4, 4), """
        ....lkkkl.....
        ..lklGGGGl..lk
        .lGGGGlGGGl.lG
        .G#W#GGGGGGlGg
        lGW#WGklGGGGDg
        GG#W#GGlGGGDg.
        gEEEGGGGGGDDDg
        VWWWWWEGGGDg.D
        VWwWwWEGGDg...
        .VVVVEGDDg....
        ...ggggg......
    """), ((4, 3), """
        ....lkkkl.....
        ..lklGGGGl....
        .lGGGGlGGGl...
        .G#W#GGGGGG...
        lGW#WGklGGGG..
        GG#W#GGlGGGG.l
        gEEEEGGGGGGDlG
        WWWWWWEGGGDDGG
        EEEEEEEGGGDgDg
        VWVWVWEGGDg.gD
        .VVVVEGDDg...g
        ...ggggg......
    """)],
}


def peixe(nome):
    q = []
    for (x, y), linhas in PEIXES[nome]:
        tela = {}
        por(tela, grelha(linhas), x, y)
        contornar(tela)
        q.append(imagem([tela], 24, 20))
    return q


def desenhos():
    return {'mount': mount(), 'ride': ride(), 'ride_stab': ride_stab(), 'ride_mount': ride_mount(),
            **{n: peixe(n) for n in PEIXES}}
