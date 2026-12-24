from corpo import INK, TOP, outline

CORES = {
    'k': INK, 'a': '#33353f', 'b': '#464a56', 'c': '#5c616e', 'd': '#757b87', 'e': '#9198a2', 'f': '#b4bac2',
    'G': '#1e6f50', 'H': '#33984b', 'I': '#5ac54f', 'V': '#7a09fa', 'W': '#b027fb', 'X': '#db8bff',
    'o': '#ffa214', 'w': '#ffffff', 'P': '#ffffff', 'Q': '#c7cfdd', 'R': '#92a1b9', 'h': '#1b1b1b', 'i': '#3d3d3d',
    '2': '#c64524', '3': '#ed7614', '4': '#ffa214',
}
# O que fica do outro lado, à sombra
LONGE = {**CORES, 'a': '#272932', 'b': '#33353f', 'c': '#464a56', 'd': '#5c616e', 'e': '#6a707c', 'f': '#757b87',
         '2': '#891e2b', '3': '#c64524', '4': '#da5e1c'}

# A cabeça do pombo, com o cabelo da Julia à volta da cara e uma madeixa por cima da borda
CAPUZ = '''
......eeeeee
....eeffffeeed
...eefffeeeeoodd
..eefffeeeeowkodPPP
..eeffeeeeeokkodQQQQ
.eeefffffffdooddRRQQR
.eeefiiihhhhhfddcRR
eeeefiihhhhhhhedc
eeeefihhhhhhhhedc
eeeefhhhhhhhhhedc
eeeefhhhhhhhhhedc
eeeefhhhhhhhhhedc
eeeefhhhhhhhhhedc
deeefhhhhhhhhhedc
deeefihhhhhhhhedc
cdeefihaaaaahedcc
.cddeihaeeeeedcc
..cddhcddddddcc
'''
CORPO = '''
...GHHHHHGG
..GHHIIHHHGG
.GHHIIIHHHHGG
cGHHIIIHHHHGGc
cGHHHHHHHHHGGc
cVWWWWWWWWWVVc
cVWWXXXWWWWVVc
ccVVWWWWWVVVcc
cdddeeeeddddcc
bccdddddddcccb
.bcccdddcccbb
...bbccccbb
'''
# Deitado, o capuz e as costas são uma curva só
DEITADO = '''
..............eeeeee
...........eeefffffeedd
.........eeefffffeeeooddd
........eeeffffeeeeowkodPPP
.......eeeeffeeeeeeokkodQQQQ
......eeeeeffffffffeooddRRQQR
.....eeeeefiiihhhhhhfdddcRR
....eeeeefiihhhhhhhhhfddc
...eeeeeefhhhhhhhhhhhfddc
..deeeeeefhhhhhhhhhhhfddc
.ddeeeeeefhhhhhhhhhhhfddc
.ddeeeeeefhhhhhhhhhhhfdcc
dddeeeeeefihhhhhhhhhhfdcc
dddeeeeeeihhhhhhhhhhhedcc
cdddeeeeihhaaaaaaaaaeddc
cdddeeeihhdffeeeeeeeddc
.cdddddhhGGHHHHHHHHGGc
.ccddddddGHHHIIHHHHHGG
..ccdddddVWWWWWWWWWVVV
..bccddddVVWWXXXWWWVV
...bccdddddVVWWWVVVc
....bbccdddddddddcc
......bbbccccccbb
'''
CAUDA = '''
.........c
.......ccdc
.....ccdddc
...ecdddadcc
.eeddaadddcc
eeaadddaddcc
eeeddaadddc
..eeadddacc
...eeedacc
.....eedc
'''
CAUDA_DEITADA = '''
ee
eeadd
.eeaaddd
eeaddaadddd
eeeddddaadddd
..eeaaaaddddd
.eeeddddddcc
..eeeeccccc
'''
ASAS = {
    'cima': '''
.......bb
....bb.cbb
....cbbdcbb
.bb.dcbddcb
.cbbddcaddcc
.dcbaddcaddc
..dcbaddaaadd
bb.dcaaaaeeaad
cbbaddaeeeeeed
.dccaaeeffeeed
..ddcaeeffffee
....ddaeefffee
......aeeffee
.......deeee
''',
    'alto': '''
.bb
cbb.bb
dcb.cbb
dcbbdcb.b
.dcbdcbcbb
.ddcaddcbdb
..dcaddcadcb
..ddcadcadcb
b.ddcaddcadc
cbbddaddcadc
.dccaaaddadc
..ddceeaaaad
...ddeeeeeaa
....deffffee
....deeffffee
.....deefffee
......eeeeee
''',
    'desce': '''
bb
cbbb......eee
.dccbb..eeeffee
bb.ddccbeeeffffee
cbbaaddceeeefffeee
.dccbbaadeeefffeee
..dddccbaaeeeeeed
.bbaaddddaadeeedd
.cccbbaaddaadddd
...dddccccccd
.....bbbb
''',
    'baixo': '''
....eee
..eefffe
.eefffeee
.eeffffeee
deefffeeed
deeeeeeedd
daaeeeeaac
dddaaaadcc
cddddcddc
cddacddac
.cddacddc
.cdcacdc
..cdacc
..bcabb
...bbb
....b
''',
    'fundo': '''
.......eeee
.....eeffffe
....eeffffeee
...deefffeeee
..ddeeeeeeeed
.cddaaeeeeed
.cdacdaaaadd
cddacddacdc
cdacddacdc
cdacdacddc
bcacdacdc
bc.cdacb
b..bc.b
....b
''',
    'sobe': '''
.......eee
.....eefffee
....eeffffeeee
...deeffffeeeee
..ddaeeeeeeeeee
.cddaaeeeeeeed
cddacdaaaeeedd
cdacddacdaaadd
bccacdacddacd
bb.bcdacddac
b..bbcacddcc
...b.bbaccc
.....b.bcb
.......bb
'''}
# Onde fica o ombro em cada asa
OMBRO = {'cima': (12, 12), 'alto': (11, 15), 'desce': (15, 5), 'baixo': (6, 3), 'fundo': (9, 3), 'sobe': (13, 5)}

# Cada pata com a sua perna; o corpo tapa o que sobra em cima
PATAS = {
    'chao': '''
.33
.33
.33
.33
.333
44244
''',
    'tras': '''
44
.4333
23333
44
''',
    'nada': '''
44
.4333333
23333333
44
''',
    'frente': '''
33
.33..4
..3344
...342
....4
'''}

# A nadar, o ombro a contar do queixo, de cá e de lá
OMBRO_NADAR = {
    'alto': ((-5, 2), (0, -1)), 'desce': ((-5, 2), (-1, -3)), 'fundo': ((-4, 4), (7, 5)), 'sobe': ((-4, 0), (-2, -6)),
}

BATER = {
    'player_run': 'desce baixo sobe cima desce baixo sobe cima'.split(),
    'player_jump': 'baixo sobe cima desce baixo sobe cima cima desce desce'.split(),
    'player_swim': 'alto alto desce fundo fundo sobe alto desce fundo sobe'.split(),
}
# O balanço da cauda, um quadro atrás das asas
CAUDA_Y = {
    'player_run': [0, 1, 1, 0] * 2,
    'player_jump': [0, 0, 1, 1, 0, 0, 1, 0, -1, -1],
    'player_swim': [1, 1, 0, 0, -1, -1, 0, 1, 0, -1],
}
# Em cada quadro, a pata de cá e a de lá
PASSO = {
    'player_run': [
        (('chao', 27, 41), ('chao', 31, 42)), (('chao', 31, 40), ('chao', 27, 42)),
        (('chao', 34, 37), ('tras', 25, 38)), (('frente', 33, 41), ('tras', 25, 40)),
        (('chao', 27, 41), ('chao', 31, 42)), (('chao', 28, 42), ('chao', 33, 40)),
        (('tras', 24, 40), ('chao', 35, 39)), (('tras', 24, 40), ('frente', 34, 40))],
    'player_jump': [
        (('chao', 25, 42), ('chao', 29, 41)), (('chao', 25, 42), ('chao', 30, 40)),
        (('chao', 25, 42), ('chao', 32, 39)), (('tras', 24, 40), ('chao', 33, 39)),
        (('chao', 28, 39), ('chao', 32, 38)), (('chao', 30, 37), ('chao', 34, 38)),
        (('chao', 28, 39), ('chao', 32, 40)), (('chao', 27, 40), ('chao', 31, 41)),
        (('chao', 30, 40), ('chao', 27, 42)), (('chao', 30, 41), ('chao', 27, 42))],
    'player_swim': [
        (('nada', 17, 37), ('nada', 19, 39)), (('nada', 17, 38), ('nada', 19, 38)),
        (('nada', 17, 39), ('nada', 19, 37)), (('nada', 17, 40), ('nada', 19, 37)),
        (('nada', 17, 40), ('nada', 19, 37)), (('nada', 17, 39), ('nada', 19, 38)),
        (('nada', 17, 38), ('nada', 19, 39)), (('nada', 17, 37), ('nada', 19, 40)),
        (('nada', 17, 37), ('nada', 19, 40)), (('nada', 17, 37), ('nada', 19, 39))],
}


def linhas(desenho):
    return desenho.strip('\n').split('\n')


def peca(f, desenho, x, y, cores=CORES, vira=False):
    """Uma peça desenhada, com contorno a toda a volta."""
    rows = linhas(desenho)
    if vira:
        w = max(map(len, rows))
        rows = [r.ljust(w, '.')[::-1] for r in rows]
    outline(f, {(x + i, y + j) for j, r in enumerate(rows) for i, c in enumerate(r) if c != '.'})
    f.stamp(rows, x, y, cores)


def asa(f, pose, x, y, cores=CORES, vira=False):
    ox, oy = OMBRO[pose]
    if vira:
        ox = max(map(len, linhas(ASAS[pose]))) - 1 - ox
    peca(f, ASAS[pose], x - ox, y - oy, cores, vira)


def pernas(f):
    perto, longe = PASSO[f.move][f.n]
    peca(f, PATAS[longe[0]], *longe[1:], LONGE)
    peca(f, PATAS[perto[0]], *perto[1:])


def vestir(f):
    x, y = f.l, f.b
    cara = {(i, j): f.px[i, j] for i in range(x, f.r + 1) for j in range(f.t, y + 1) if f.px[i, j][:3] not in TOP}
    f.img.paste((0, 0, 0, 0), (0, 0, *f.img.size))
    pose, cauda = BATER[f.move][f.n], CAUDA_Y[f.move][f.n]
    if f.swim:
        (cx, cy), (lx, ly) = OMBRO_NADAR[pose]
        asa(f, pose, x + lx, y + ly, LONGE)
        peca(f, CAUDA_DEITADA, x - 23, y - 2 + cauda, LONGE)
        pernas(f)
        peca(f, DEITADO, x - 12, y - 14)
        asa(f, pose, x + cx, y + cy)
    else:
        peca(f, CAUDA, x - 13, y + 5 + cauda, LONGE)
        asa(f, pose, x + 5, y + 5, LONGE, True)
        pernas(f)
        peca(f, CORPO, x - 4, y + 1)
        peca(f, CAPUZ, x - 6, y - 15)
        asa(f, pose, x - 4 if pose == 'cima' else x - 2, y + 5)
    for p, c in cara.items():
        f.px[p] = c
