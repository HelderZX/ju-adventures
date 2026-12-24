"""A parreira: o caule por onde a Julia corre, folhas, cachos, a ponta que avança, a raiz e a folha seca."""
import math

from PIL import Image

from gm import rgb

CONTORNO = rgb('#131313')
CORES = {k: rgb(c) for k, c in {
    'o': '#131313',
    '0': '#391f21', '1': '#5d2c28', '2': '#8a4836', '3': '#bf6f4a', '4': '#e69c69',  # casca
    '5': '#733a2f',  # terra
    'v': '#332a29', 'w': '#5e4f4b', 'x': '#857268', 'y': '#a89788', 'z': '#cbbda9',  # casca seca
    'a': '#fac67d', 'b': '#edab50',  # folha amarelada
    'd': '#1e6f50', 'm': '#33984b', 'g': '#46ae4d', 'l': '#5ac54f', 'h': '#99e65f',  # folha
    'D': '#4f1c52', 'E': '#782d76', 'A': '#93388f', 'C': '#b63cc4', 'B': '#db3ffd',  # uva
}.items()}


def contornar(img):
    """Fecha o desenho com 1 px de contorno por fora."""
    a = img.getchannel('A').load()
    out = img.copy()
    px = out.load()
    for y in range(img.height):
        for x in range(img.width):
            if not a[x, y] and any(0 <= i < img.width and 0 <= j < img.height and a[i, j]
                                   for i, j in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                px[x, y] = CONTORNO
    return out


def carimbar(img, linhas, x0, y0):
    for j, linha in enumerate(linhas):
        for i, k in enumerate(linha):
            if k != '.' and 0 <= x0 + i < img.width and 0 <= y0 + j < img.height:
                img.putpixel((x0 + i, y0 + j), CORES[k])


# ---------- Caule ----------
# As colunas das pontas são iguais nos quatro troços. O contorno de cima está em y=3, a linha de pisar.

CAULE = ['''
................
................
................
oooooooooooooooo
3344331133444333
3333444111223333
1122333332111111
2211112233322222
1111110001121111
oooooooooooooooo
................
................''', '''
................
................
.....ooooo......
ooooo34443oooooo
3332234444321333
3321330033321133
1112231132221211
2221222222211222
1111011222110111
oooo011111100ooo
....oooooooo....
................''', '''
................
................
................
oooooooooooooooo
3333334443322333
3344433332111333
1112222211133111
2221111122222222
1112211112211111
ooo11100111ooooo
...oooooooo.....
................''', '''
................
........oooo....
.......o4443o...
oooooooo2332oooo
3333443322321133
3443333321321333
1111123222211111
2222111222112222
1111101112211111
oooooo0111100ooo
......ooooooo...
................''']

# Os mesmos quatro, secos: menos uma linha por baixo, gretas em vez das tiras da casca.
SECO = ['''
................
................
................
oooooooooooooooo
yyzzyyvwyyzzyyyy
xxyyyvvxxxyyvwyx
vvwxxvwwxxwvvwvv
wwwwvwwwwwwvwwww
oooooooooooooooo
................
................
................''', '''
................
................
.....ooooo......
ooooozzyywoooooo
yyyxwzyyyxwxyyyy
xyyvxyvvyxwvxyyx
vvwwvxvvxwvwwwvv
wwwwvwxxwwvwwwww
ooooowwwwwoooooo
....ooooooo.....
................
................''', '''
................
................
................
oooooooooooooooo
yyyyyvwzyyxxyyyy
xxyyvvyyyxvvxyyx
vvwwvxxxwvvwwwvv
wwwvwwwwwwvwwwww
ooowwwwwoooooooo
..ooooooo.......
................
................''', '''
................
........oooo....
.......ozyyo....
oooooooxyxwooooo
yyyxyyyxywvwyyyy
xyyvvyxxvwvxxyyx
vvwwvwwxvwwvwwvv
wwwwvwwxxwwwvwww
ooooooowwwwooooo
......oooooo....
................
................''']


def caules():
    out = []
    for texto in CAULE + SECO:
        img = Image.new('RGBA', (16, 12))
        carimbar(img, texto.split(), 0, 0)
        out.append(img)
    return out


# ---------- Folhas ----------
# Sem contorno: fecha-se depois. O pé é o único píxel da última linha (ou da primeira, na pendente).
# As duas últimas fases: amarela a descair (o verde fica na nervura) e enrolada, já com o desenho da que cai.

FOLHAS = [['''
lh.
lgm
.3.''', '''
..h..
.hl..
.llm.
hlgm.
.ldm.
..3..
..3..''', '''
...h...
..hlm..
h.lld.m
ll.ldgm
hllldgm
.lgldm.
..gdm..
...3...
...3...''', '''
.....h.....
....hlm....
.h..lld..g.
.ll.lldm.gm
..llldggmm.
hllldldgggm
.llggddgmm.
..gg.d.mm..
.....3.....
.....3.....''', '''
........h........
.......hlm.......
..h...hlldm...g..
.hl...hlldgm..gg.
.hll..llldgm.ggm.
..hll.llldgdgggm.
...llldlldgdggm..
.hhlllldldgggmm..
hllllllddggggggmm
.lllgggddggggmmm.
..gg.m..d.m.mmm..
.gg.....3.....mm.
........3........''', '''
.......h.......
......hlm......
.h...hlldm...g.
.ll..hlldgm.gg.
.hll.llldgm.ggm
..llldlldgdggm.
..hllldldgdgmm.
hlllllldddggggm
.lllgggdggggmm.
..gggm.d.mmmm..
...mm..3..mm...
.......3.......''', '''
.......b.......
......abb......
......aabb.....
.aa..aambb..b..
aabb.aamb3.bbb.
aabbaaamb.bbb3.
.aabbabmbbbbb33
aaabbbbmbbbbb33
aa.bbbbmbbb.b33
a..bb..m..33..3
...b...3..3...3
.......3.......''', '''
....44...1.
....443.1..
44..44313..
4433441333.
.444334132.
..34143322.
..4144332..
.41433322..
4133..222..
33....2.2..
........2..'''], ['''
.lh
lgm
3..''', '''
...hh
..hlm
.hlgm
.lgm.
.dm..
.3...
3....''', '''
.....hh.
..h.hlm.
.hl.lldm
.lllldgm
.hlldgm.
..ldggm.
..dgm...
.3......
3.......''', '''
........h..
.......hlm.
.h....hldm.
.hl..hldgm.
..lllldggmm
hh.lldggdgm
hllldddggm.
.lggdgggmm.
..g.d.m.m..
....3......
....3......''', '''
..........hh...
.........hllm..
........hlldm..
..hh...hlldgm..
.hlll..hldgm..g
.hllll.hldgm.gm
...llldldgmgggm
hhh.llldgggddgm
hlllllldddggggm
.llllldgggggmm.
..gggdggmmggm..
..g..d..mm..m..
.....3.........''', '''
.........hh....
........hllm...
.......hlldm...
.hh...hlldgm...
.hlll.hldgm..gm
..llllldgm.ggm.
hh..lldggmgggm.
hllllldddggdgm.
.llllldggggmm..
..ggggdgmmgmm..
.....d..mm.m...
.....3.........
.....3.........''', '''
.........bb....
........abbb...
..a....aabbb...
.aab..aabmb3...
.aabb.aabmb.b..
.aabbaabmb..bb.
aaabbaabmbbbb33
aabbbbabmbbbb33
aa.bbbbmbbbb.33
a..bb.bmbb3..3.
...b..m..33..3.
.....3....3....
.....3.........''', '''
.1...44....
..1.444....
..414443.33
.4441433333
.443314333.
..43331332.
...3332132.
...3322213.
...222..231
...2.2...22
...2.......'''], ['''
.3.
lgm
.m.''', '''
..3..
..3..
.hdm.
.lgm.
.lgm.
..m..''', '''
....3...
...3....
.hldgm..
hlldggm.
hl.ldgm.
.l.ldm..
..llgm..
...gm...
...m....''', '''
......3....
.....3.....
.hh..3.gm..
hllldldggm.
.llldgdggm.
hlldlldgdgm
ll.llldg.mm
...hlldm...
....lgm....
....lgm....
.....m.....''', '''
.........3.......
........3........
..hhh...3..gg....
.hllll..d.gggm...
.lllllldddggggm..
..lllldlldgggm...
.hllldlllddgggm..
hllldlllldgdgggm.
hlll.hllldgg.ggmm
.ll..hllldgg..mm.
.....hllldgm.....
......llldgm.....
......hlddm......
.......llgm......
.......lgm.......
........gm.......
........m........''', '''
........3......
.......3.......
..hh...3..gg...
.hllll.d.gggm..
hllllldddggggm.
.llllldldgggmm.
..hlldlldgdgm..
.hllldlldggdgm.
hllldlllddggdgm
lll..hlldgg..mm
.l...hlldgg...m
.....hllddm....
......lldm.....
......lgdm.....
.......gm......
.......m.......''', '''
.......3......
.......3......
..aa...3.bb...
.aaabb.mbbbb..
aaabbaambbbbb.
aabbaabmbbbb33
aabbaabmbbb.33
aa..aabmbb3..3
a...aabmbb3..3
....aabmb3....
....aabmb3....
.....abmb.....
.....abb3.....
......b3......
......b.......''', '''
......1...
.....1....
.44..1.3..
444341332.
.44331332.
4443413322
44.341322.
4...41332.
....4132..
...44122..
...4.12...
.....2....''']]


def folhas():
    out = []
    for n, fases in enumerate(FOLHAS):
        for texto in fases:
            linhas = texto.split()
            pe = next(i for i, k in enumerate(linhas[0] if n == 2 else linhas[-1]) if k != '.')
            img = Image.new('RGBA', (22, 22))
            carimbar(img, linhas, 11 - pe, 2 if n == 2 else 21 - len(linhas))
            out.append(contornar(img))
    return out


# ---------- Cachos ----------
# Cada bago é um carimbo de 4x4; os de trás vão primeiro. Fase: (pé e folhinhas, bagos).

BAGO = {
    'verde': ('.m.', 'mhg', '.gd'),
    'pinta': ('.CA', 'lCA', '.gE'),
    'verdoso': ('DlgD', 'hlgm', 'lgmd', 'DmdD'),
    'luz': ('DBCD', 'BBCA', 'CCAE', 'DAED'),
    'meio': ('DCCD', 'CBCA', 'CAAE', 'DEED'),
    'sombra': ('DAAD', 'ACAE', 'AAEE', 'DEDD'),
}
ENGACO = '''
...3....
...3....
.h.33.m.
lgl32mgd
.g..2.d.
..2.3...
.lm.2lm.
.g..2.g.
...lm...
...g....'''
FOLHINHA = '''
...3....
...33...
.ll.3gg.
hlld3dgm
.lgm2gm.'''
CACHO = [
    [],
    [('verde', 4, 6), ('verde', 10, 6), ('verde', 7, 7), ('verde', 5, 9), ('verde', 9, 10), ('verde', 7, 12)],
    [('pinta', 3, 6), ('verde', 11, 6), ('verde', 7, 6), ('pinta', 5, 9), ('pinta', 9, 9), ('verde', 4, 11), ('pinta', 7, 12),
     ('verde', 7, 15)],
    [('verdoso', 11, 5), ('luz', 3, 5), ('meio', 7, 5), ('sombra', 11, 8), ('verdoso', 5, 8), ('luz', 8, 8), ('verdoso', 9, 11),
     ('meio', 6, 11), ('verdoso', 7, 13)],
    [('meio', 11, 5), ('luz', 3, 5), ('meio', 7, 5), ('sombra', 11, 8), ('meio', 5, 8), ('luz', 8, 8), ('sombra', 9, 11),
     ('luz', 6, 11), ('meio', 7, 13)],
    [('sombra', 13, 6), ('luz', 1, 6), ('meio', 9, 5), ('luz', 5, 5), ('meio', 2, 10), ('sombra', 12, 10), ('luz', 9, 9),
     ('meio', 5, 9), ('luz', 4, 13), ('sombra', 10, 13), ('meio', 7, 13), ('sombra', 8, 16), ('luz', 6, 17)],
    [('sombra', 13, 6), ('luz', 1, 6), ('meio', 9, 5), ('luz', 5, 5), ('meio', 3, 9), ('sombra', 11, 9), ('luz', 7, 8),
     ('sombra', 9, 12), ('luz', 5, 12), ('meio', 7, 15)],
]


def cachos():
    out = []
    for fase, bagos in enumerate(CACHO):
        img = Image.new('RGBA', (18, 22))
        for tipo, x, y in bagos:
            carimbar(img, BAGO[tipo], x, y)
        carimbar(img, (FOLHINHA if fase else ENGACO).split(), 6, 1)
        out.append(contornar(img))
    return out


# ---------- Ramos curvos ----------

def caminho(x, y, angulo, curvas):
    """Pontos de meio em meio píxel. curvas: (comprimento, volta em graus), com a curvatura a variar sem quinas."""
    out = []
    antes = 0
    for comprimento, volta in curvas:
        n = round(comprimento * 2)
        # A curvatura parte da do troço anterior e a soma dá a volta pedida
        depois = 2 * volta / n - antes
        for i in range(n):
            angulo += antes + (depois - antes) * (i + .5) / n
            x += math.cos(math.radians(angulo)) / 2
            y -= math.sin(math.radians(angulo)) / 2
            out.append((x, y, angulo))
        antes = depois
    return out


def ramo(img, pontos, grossura, cor):
    """Pinta um ramo. grossura(s) é meia largura; cor(s, v) recebe v de -1 (lado da luz) a 1."""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            d, i = min((math.hypot(x + .5 - p[0], y + .5 - p[1]), i) for i, p in enumerate(pontos))
            r = grossura(i / 2)
            if d > r:
                continue
            a = math.radians(pontos[i][2])
            # Normal do ramo, virada para a luz de cima à esquerda
            nx, ny = -math.sin(a), -math.cos(a)
            if nx * -.5 + ny * -.87 < 0:
                nx, ny = -nx, -ny
            v = -((x + .5 - pontos[i][0]) * nx + (y + .5 - pontos[i][1]) * ny) / r
            px[x, y] = CORES[cor(i / 2, v)]


# ---------- Ponta ----------
# As folhinhas atrasam-se: ficam para trás quando a ponta chicoteia e passam à frente quando ela recolhe.

REBENTO = {
    'tras': '''
.h......
hlm.....
hllm.h..
.lldhlm.
hllldgm.
.llggdm.
...ggd..
.....3..''',
    'meio': '''
...h...
..hlm..
hl.ld.m
llldggm
.llgdm.
..gdm..
...3...''',
    'frente': '''
......h.
..h..hlg
.hlmhlgm
.hlldgm.
.lldggmm
.hldgmm.
..dgm...
..3.....''',
}
PENDENTE = {
    'tras': '''
.....3.
..hld..
hlldgm.
.lldgm.
hlgdm..
lgm.m..
.m.....''',
    'meio': '''
..3...
.hldm.
hlldgm
.lldgm
.lgdm.
...m..''',
    'frente': '''
.3.....
.hdlm..
.hldgm.
hlldggm
.l.ldgm
...lggm
.....m.''',
}
# Por quadro: (troço liso, subida até 14 px, volta do resto, raio do caracol por fora e na ponta), folhinhas.
# O caracol avança com a ponta do troço liso e desfaz-se por fora: a extremidade nunca anda mais de 8 px por quadro.
PONTA = [
    ((17, 8, 14, 4.8, 2.2), 'meio', 'tras'),
    ((22.9, 24.6, -6.3, 4.1, 2.2), 'frente', 'meio'),
    ((28, 30, -25.3, 3.2, 2.1), 'meio', 'frente'),
    ((30.4, 29.9, -36, 3.6, 2.9), 'meio', 'frente'),
    ((31.4, 29.4, -44, 6.2, 5.6), 'tras', 'meio'),
    ((34, 28.2, -55.3, 6.9, 6.7), 'tras', 'tras'),
    ((32.6, 19.1, -54.6, 5.6, 5.2), 'tras', 'tras'),
    ((30.3, 14.5, -45.1, 3.7, 3), 'meio', 'tras'),
    ((27.4, 10.2, -30.6, 3.6, 2.3), 'meio', 'meio'),
    ((23, 6.8, -8.9, 4.5, 2.3), 'frente', 'meio'),
]


def gavinha(liso, sobe, cai, fora, dentro):
    """Os pontos da ponta, sempre com 40 px de comprimento."""
    x, y, angulo = -1, 23.5, 0
    out = []
    for i in range(80):
        s = i / 2
        curva = sobe / 14 if s < 14 else cai / (liso - 14) if s < liso else 0
        if s >= liso - 4:
            entra = min(1, (s - liso + 4) / 8)
            raio = fora + (dentro - fora) * max(0, s - liso) / (40 - liso)
            curva = curva * (1 - entra) + entra * math.degrees(1 / raio)
        angulo += curva / 2
        x += math.cos(math.radians(angulo)) / 2
        y -= math.sin(math.radians(angulo)) / 2
        out.append((x, y, angulo))
    return out


def tenro(s, v):
    return 'h' if v < -.5 and s < 22 else 'l' if v < -.1 else 'g' if v < .4 else 'm'


def pontas():
    out = []
    for forma, cima, baixo in PONTA:
        img = Image.new('RGBA', (40, 40))
        pontos = gavinha(*forma)

        def cor(s, v):
            return '4332211'[min(6, int((v + 1) * 3.5))] if s < 11 + 3 * v else tenro(s, v)
        ramo(img, pontos, lambda s: max(1.1, 2.5 - max(0, s - 4) * .06), cor)
        img = contornar(img)
        for s, desenho, sobre in ((8, REBENTO[cima], True), (15, PENDENTE[baixo], False)):
            linhas = desenho.split()
            x, y, _ = pontos[s * 2]
            folha = Image.new('RGBA', img.size)
            pe = linhas[-1 if sobre else 0].index('3')
            carimbar(folha, linhas, int(x) - pe, int(y) - 1 - len(linhas) if sobre else int(y) + 2)
            img.alpha_composite(contornar(folha))
        out.append(img)
    return out


# ---------- Raiz ----------

TORRAO = {
    'grande': ('.lhl.', 'lggmm', '25211', '.221.'),
    'medio': ('.lh.', '2551', '.21.'),
    'pequeno': ('52', '21'),
}
# A relva que se levanta dos dois lados da racha. Cada texto assenta no fundo do quadro.
LEIVA = ['''
..........lh..hl............
.......hllgg00gmlhl.........
...hlllggmmd0110dmgglhll....
.hllggmdd12521012552dmmgglh.
lggmmd1255221100122552dmmggl''', '''
.....lh...............hh....
...hllgm.............hlglh..
..hlggm5.............5mgglh.
.hlgmm552...........255dmggl
hlggd5522.0.......0.2255dmgg
lgmd55221100.....0011225dmgg''', '''
...hl....................lh...
..hllg...................glhl..
.hlgmm5.................5mgglh.
hlggm552................255mggl
lgmm5522.0.............0.225dmgg
gmd5522110............0011225dmg''', '''
...hl....................lh...
.hllgm...................mglhl.
hlggm55.................55mgglh
lgmm5522...............2255dmgg
gmd552210.............0112255dmg''', '''
..hlhl..................hl.lh..
hllggm5................5mgglghl
lggmm5522.............22555dmggl
gmd5522110...........01122255dmg''', '''
...hl....................lhl...
.hllggm5...............5mggglhl.
hlggmm5522............2255dmmggl
gmmd5522110..........0112255dmmg''']
# Por quadro: saída do tronco (x, ângulo), curvas, meia largura na base e na ponta, torrões.
BROTO = [
    None,
    (21, 84, [(9, -8), (7, -10)], 5, 1, [('medio', 13, 14), ('pequeno', 28, 11), ('grande', 30, 17), ('pequeno', 9, 20)]),
    (20, 92, [(14, -14), (15, 6)], 5.4, 1.2, [('medio', 8, 7), ('pequeno', 31, 3), ('grande', 34, 10), ('pequeno', 4, 14),
                                               ('pequeno', 14, 3)]),
    (20, 104, [(13, -62), (20, -14)], 5.6, 1.4, [('medio', 4, 9), ('pequeno', 30, 4), ('grande', 41, 23), ('pequeno', 1, 19)]),
    (19, 106, [(7, -46), (10, -60), (22, 4)], 6.2, 2.3, [('medio', 1, 20), ('pequeno', 43, 11), ('grande', 41, 26)]),
    (19, 108, [(8, -46), (10, -53), (22, 8)], 6, 2.45, [('medio', 1, 28), ('grande', 38, 27)]),
]


def casca(s, v):
    """A mesma casca do caule, a seguir a curva do tronco."""
    linhas = CAULE[0].split() if int(s) % 32 < 16 else CAULE[2].split()
    return linhas[4 + min(4, int((v + 1) * 2.5))][int(s) % 16]


def raizes():
    out = []
    for leiva, broto in zip(LEIVA, BROTO):
        img = Image.new('RGBA', (48, 32))
        torroes = []
        if broto:
            x, angulo, curvas, base, ponta, torroes = broto
            # O tronco feito já vai na grossura do caule quando sai do quadro
            comprido = sum(c for c, _ in curvas) if ponta < 2 else 33
            ramo(img, caminho(x, 34, angulo, curvas), lambda s: base + (ponta - base) * min(1, s / comprido) ** .8,
                 lambda s, v: casca(s, v) if ponta > 2 or s < comprido - 6 + 2 * v else 'l' if v < -.1 else 'g' if v < .5 else 'm')
            img = contornar(img)
        terra = Image.new('RGBA', img.size)
        linhas = leiva.split()
        carimbar(terra, linhas, 24 - len(linhas[-1]) // 2, 32 - len(linhas))
        img.alpha_composite(contornar(terra))
        for tipo, x, y in torroes:
            torrao = Image.new('RGBA', img.size)
            carimbar(torrao, TORRAO[tipo], x, y)
            img.alpha_composite(contornar(torrao))
        out.append(img)
    return out


# ---------- Mergulho ----------
# O caule desce de (0,20) a (17,33), a linha do chão. Os quadros 0-4 trazem-no; o 5 é só o montinho, que fica.

MONTE = [None, None, '''
.....hl..lh......
..hllgm00gglh....
hlggmd1001dmggl..
gmmd522112255dmgg''', '''
.........hl.................
.....lh.hlgm....lh..........
...hllgmlg55.0.5ggl.hl......
..hlggm55522.0.2255mgglh....
.hlgmm5522110001122555mggl..
hlggmd522110000011225552dmgg
gmmdd52211100000112255522dmm''', '''
..........lhl...............
......hl.hllgm..lh..........
....hllgmlgg55m5ggl.........
...hlggm5552215522mgglh.....
..hlggm55221112255552mggl...
.hlgmm5522110011225552dmggl.
hlggmd522111001112255522dmgg
gmmdd52211110111122555222dmm''', '''
.........lhl..lh............
.....hl.hllgm.hlgm..........
...hllgmlggm55ggmmglh.......
..hlggmm55522155mmdgglh.....
.hlggmd55221112255552mmggl..
hlggmmd52211111122555dmmmggl
gmmddd5522111112255552ddmmgg''']
# Por quadro: até onde vai a casca, curvas da gavinha, torrões.
MERGULHO = [
    (2, [(10, 56), (9, 8), (13, -72)], []),
    (5, [(8, 48), (8, -6), (12, -92)], []),
    (9, [(7, 40), (6, -12), (8, -72)], [('pequeno', 14, 23), ('pequeno', 30, 26)]),
    (16, [(8, -20)], [('medio', 9, 14), ('pequeno', 20, 11), ('grande', 29, 17), ('pequeno', 35, 22)]),
    (17, [], [('medio', 4, 14), ('pequeno', 21, 7), ('grande', 33, 23)]),
    (0, [], [('medio', 2, 31), ('pequeno', 37, 32)]),
]


def mergulhos():
    out = []
    linhas = CAULE[0].split()
    for (ate, curvas, torroes), monte in zip(MERGULHO, MONTE):
        img = Image.new('RGBA', (40, 40))
        if curvas:
            pontos = caminho(ate - 1, 23.8 + (ate - 1) * 13 / 17, -37, curvas)
            ramo(img, pontos, lambda s: max(1.1, 2.1 - s * .045), tenro)
            img = contornar(img)
        for x in range(ate):
            topo = 20 + round(x * 13 / 17)
            for j in range(3, 10):
                img.putpixel((x, topo + j - 3), CORES[linhas[j][x % 16]])
        # O que passa da linha do chão já está debaixo da terra
        img.paste((0, 0, 0, 0), (0, 34, 40, 40))
        if monte:
            terra = Image.new('RGBA', (40, 34))
            carimbar(terra, monte.split(), 21 - len(monte.split()[-1]) // 2, 34 - len(monte.split()))
            img.alpha_composite(contornar(terra))
        for tipo, x, y in torroes:
            torrao = Image.new('RGBA', (40, 34))
            carimbar(torrao, TORRAO[tipo], x, y)
            img.alpha_composite(contornar(torrao))
        out.append(img)
    return out


# ---------- Troço seco ----------
# Um pedaço: centro, ângulo (a descer para a direita), que colunas do troço seco leva.

LASCA_E = (2, 0, 1, 3)  # quanto falta em cada fibra, nas duas pontas
LASCA_D = (1, 3, 0, 2)
QUEDA = [
    [(11, 9, 0, 0, 16)],
    [(11, 9, 28, 0, 16)],
    [(11, 9, 62, 0, 16)],
    [(11, 9, 98, 0, 16)],
    [(11, 14, 166, 0, 16)],
    [(6.5, 13, 200, 8, 16), (15.5, 12.5, 150, 0, 8)],
    [(5.5, 15, 184, 8, 16), (17, 15, 172, 0, 8)],
    [],
]
# Lascas soltas, por quadro
LASCAS = [[], [], [], [],
          [('zy', 2, 10), ('yx', 19, 11)],
          [('zy', 1, 5), ('yx', 19, 5), ('xw', 10, 4)],
          [('zy', 1, 9), ('yx', 19, 8), ('xw', 11, 9)],
          [('yxw', 3, 16), ('zy', 9, 16), ('yxw', 15, 16)]]


def pedaco(img, cx, cy, angulo, de, ate):
    linhas = SECO[0].split()
    a = math.radians(angulo)
    # Depois de passar da vertical, a luz vem do outro lado da casca
    vira = math.cos(a) * .87 - math.sin(a) * .5 < 0
    for y in range(img.height):
        for x in range(img.width):
            dx, dy = x + .5 - cx, y + .5 - cy
            u = dx * math.cos(a) + dy * math.sin(a) + (ate - de) / 2
            v = math.floor(-dx * math.sin(a) + dy * math.cos(a) + 2)
            if 0 <= v < 4 and LASCA_E[v] <= u < ate - de - LASCA_D[v]:
                img.putpixel((x, y), CORES[linhas[4 + (3 - v if vira else v)][de + int(u)]])


def trocos():
    out = []
    for pedacos, lascas in zip(QUEDA, LASCAS):
        img = Image.new('RGBA', (22, 18))
        for p in pedacos:
            solto = Image.new('RGBA', img.size)
            pedaco(solto, *p)
            img.alpha_composite(contornar(solto))
        for cores, x, y in lascas:
            solto = Image.new('RGBA', img.size)
            carimbar(solto, [cores], x, y)
            img.alpha_composite(contornar(solto))
        out.append(img)
    return out


# ---------- Folha seca ----------
# O baloiço: inclinada à esquerda, a deslizar, de perfil, inclinada à direita, a voltar, de perfil do outro lado.

SECA = ['''
....44...1.
....443.1..
44..44313..
4443441333.
.444414332.
..44143322.
..4144332..
.41433322..
4133..22...
33....2....''', '''
...44..3....
..4443.33...
.444443333..
411111111111
.3333222222.
..33.222....
...3..2.....''', '''
4..........3
44........33
.443....332.
..44333322..
....2222....''', '''
.1...44....
..1.444....
..414443.33
.4441433333
.444314332.
..44331332.
...3332132.
...3322213.
....22..231
.....2...22''', '''
....4..33...
...444.333..
..444443333.
111111111112
.4333332222.
....333.22..
.....3..2...''', '''
..........33
4.......333.
44....3332..
.44433332...
..443322....''']


def secas():
    out = []
    # Sobe nos extremos e afunda ao passar pelo meio
    for texto, dx, dy in zip(SECA, (0, 0, 0, 1, 0, 0), (1, 4, 7, 1, 4, 7)):
        img = Image.new('RGBA', (14, 14))
        carimbar(img, texto.split(), 1 + dx, dy)
        out.append(contornar(img))
    return out


def desenhos():
    return {'vine_stem': caules(), 'vine_leaf': folhas(), 'vine_grapes': cachos(), 'vine_tip': pontas(), 'vine_root': raizes(), 'vine_dive': mergulhos(), 'vine_chunk': trocos(), 'vine_fall': secas()}
