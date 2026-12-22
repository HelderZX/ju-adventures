"""As peças do chão.

No projeto original cada bloco de 32 pixels tem seis desenhos, conforme os vizinhos. Aqui cada
bloco divide-se em duas metades: a esquerda só depende do vizinho da esquerda e a direita só
depende do da direita. Com isso há peça certa para todas as combinações, incluindo as que
faltavam (um bloco sozinho entre dois buracos, por exemplo).

Metade: 'flat' (continua), 'step' (o vizinho está um degrau abaixo), 'cliff' (não há vizinho).
Mancha: '' (sem mancha), 'in' (vem do vizinho), 'end' (acaba nesta metade).
Colunas do original: 1 = cliff à esquerda, 2 = step à esquerda, 3 = step dos dois lados, 4 = meio,
5 = step à direita, 6 = cliff à direita. Na linha 1, que não tem degraus, as colunas 2, 3 e 5
servem para acabar a mancha à direita, dos dois lados e à esquerda.
"""
import random

from PIL import Image

from gm import frames, rgb

LEVELS = 4
STEP = 16
TOP = 168 - STEP * (LEVELS - 2)  # onde começa o desenho do nível mais alto
TALL = 232 - TOP
KINDS = [('flat', ''), ('flat', 'in'), ('flat', 'end'), ('step', ''), ('step', 'end'), ('cliff', ''), ('cliff', 'end')]
INK = rgb('#131313')


def columns(side, kind, stain, level):
    """De que desenho original sai cada metade: (versão, linha, coluna, descida da mancha)."""
    left = side == 'l'
    look = 'detaild' if stain else 'simple'
    if kind == 'cliff':
        return look, 1 if level == 0 else 3, 1 if left else 6
    if kind == 'step':
        return look, 2, 2 if left else 5
    if stain == 'end':
        return look, 1, 5 if left else 2  # só a linha 1 tem a mancha a acabar em terreno plano
    return look, 1 if level == 0 else 3, 4


def half(world, side, kind, stain, level):
    look, row, col = columns(side, kind, stain, level)
    x = 0 if side == 'l' else 16
    tile = frames(f'{world}_{look}_{row}x{col}')[0].crop((x, 0, x + 16, 64))
    fill = frames(f'{world}_simple_4x{(1 if side == "l" else 6) if kind == "cliff" else 4}')[0].crop((x, 0, x + 16, 64))
    out = Image.new('RGBA', (16, TALL))
    surface = 201 - TOP - STEP * level
    start = 33 if row == 1 else 17
    body = fill.getpixel((8, 32))
    if row == 1 and level > 0:
        # mancha da linha 1 num bloco alto: aproveita-se a faixa de cima e o corpo da linha 3
        base = frames(f'{world}_simple_3x4')[0].crop((x, 0, x + 16, 64))
        out.paste(base.crop((0, 17, 16, 64)), (0, surface))
        out.paste(tile.crop((0, 33, 16, 49)), (0, surface))
    else:
        out.paste(tile.crop((0, start, 16, 64)), (0, surface))
    y = surface + 64 - start
    if row == 1 and level > 0:
        y = surface + 47
    if row == 2:
        # a linha 2 traz uma faixa escura em baixo, que só faz sentido junto ao fundo do ecrã
        y = surface + 34
    while y < TALL:
        out.paste(fill.crop((0, 0, 16, min(64, TALL - y))), (0, y))
        y += 64
    if world == 'florest':
        shade(out, world, side, surface + 17)
    return out, body


def shade(out, world, side, soil):
    """A terra da floresta escurece a uma altura fixa do ecrã, seja qual for o nível do bloco."""
    x = 0 if side == 'l' else 16
    band = frames(f'{world}_simple_2x4')[0].crop((x, 0, x + 16, 64))
    light = {rgb('#733a2f'), rgb('#5d2c28'), rgb('#8a4836')}
    for j in range(50, 64):
        y = 168 - TOP + j
        if y < soil:
            continue
        for i in range(16):
            if out.getpixel((i, y)) in light:
                out.putpixel((i, y), band.getpixel((i, j)))


def deep(world, side, kind):
    """O que há por baixo do ecrã normal; só se vê em ecrãs altos e na parede debaixo de água."""
    x = 0 if side == 'l' else 16
    tile = frames(f'{world}_simple_4x{(1 if side == "l" else 6) if kind == "cliff" else 4}')[0].crop((x, 0, x + 16, 64))
    if world == 'florest':
        dark = {rgb('#733a2f'): rgb('#4c2625'), rgb('#5d2c28'): rgb('#391f21'), rgb('#8a4836'): rgb('#5d2c28')}
        for i in range(16):
            for j in range(64):
                p = tile.getpixel((i, j))
                tile.putpixel((i, j), dark.get(p, p))
    return tile


# ---------- Fundo do mar ----------

LIGHT, SAND, SAND2, DUSK, EDGE = map(rgb, ('#e3e8f1', '#c7cfdd', '#aab6cb', '#92a1b9', '#657392'))
ROCK, ROCK_DARK, ROCK_LIGHT = map(rgb, ('#424c6e', '#323a59', '#53608a'))
MOSS = [rgb(c) for c in ('#1e6f50', '#33984b', '#5ac54f')]


def sea_texture():
    """Um quadrado de 32 pixels de areia clara com ondinhas, e rocha com pedras redondas por baixo. Repete-se sem emenda."""
    rnd = random.Random(5)
    img = Image.new('RGBA', (32, 160))
    px = img.load()
    for y in range(160):
        for x in range(32):
            if y < 17:
                # ondinhas na areia: riscos curtos, desencontrados de linha para linha
                wave = (x + (0, 5, 11, 3, 8)[y % 5] + (2 if y % 10 > 4 else 0)) % 16
                c = SAND
                if y % 3 == 2 and wave < 8:
                    c = SAND2
                elif y % 3 == 1 and wave < 4:
                    c = LIGHT
                if y > 10:
                    c = SAND2 if (x + y * 3) % 8 < 4 else DUSK
                if y > 13:
                    c = DUSK if (x * 3 + y) % 7 < 5 else EDGE
                px[x, y] = c
            else:
                px[x, y] = ROCK
    for _ in range(34):
        cx, cy, r = rnd.randrange(32), rnd.randrange(24, 160), rnd.choice((2, 2, 3, 4))
        for j in range(-r, r + 1):
            for i in range(-r - 1, r + 2):
                d = (i * .8) ** 2 + j * j
                y = cy + j
                if d <= r * r and 19 < y < 160:
                    px[(cx + i) % 32, y] = ROCK_LIGHT if i + j < -r * .7 and r > 2 else ROCK_DARK
    return img


def sea_half(side, kind, stain, level, texture):
    """O contorno e os degraus são os do deserto, para tudo encaixar; a areia e a rocha são novas."""
    shape, _ = half('desert', side, kind, stain, level)
    plain, _ = half('desert', side, kind, '', level)
    x0 = 0 if side == 'l' else 16
    surface = 201 - TOP - STEP * level
    soil = {rgb(c) for c in ('#8e4b38', '#733a2f', '#5d2c28')}
    red = {rgb(c) for c in ('#c64524', '#d3582a', '#d3552a', '#e07438')}
    out = Image.new('RGBA', shape.size)
    for y in range(shape.height):
        for x in range(16):
            p = shape.getpixel((x, y))
            if not p[3]:
                continue
            depth = y - surface
            t = texture.getpixel((x0 + x, min(159, max(0, depth))))
            if p == INK:
                t = INK
            elif p in soil and depth < 17:
                t = EDGE
            elif p not in soil and depth >= 17:
                # areia que escorre pelo degrau
                across = x if side == 'l' else 15 - x
                t = [SAND, SAND2, SAND2, DUSK, DUSK, EDGE][min(5, across * 5 // 9)]
                if (x * 5 + y * 3) % 11 == 0:
                    t = SAND if across > 2 else LIGHT
            elif stain and p != plain.getpixel((x, y)) and 3 <= depth <= 8 and p in red | {rgb('#d5612c')}:
                t = MOSS[(x * 7 + y * 5 + x0) % 3]
            elif stain and p != plain.getpixel((x, y)) and 3 <= depth <= 8 and p[2] < 60:
                t = MOSS[0]
            out.putpixel((x, y), t)
    return out


def pieces():
    out = {}
    for world in ('desert', 'florest', 'ocean'):
        for side in 'lr':
            imgs = []
            for level in range(LEVELS):
                for kind, stain in KINDS:
                    if level == 0 and kind == 'step':
                        kind = 'flat'  # no nível mais baixo não há degrau para baixo
                    if world == 'ocean':
                        imgs.append(sea_half(side, kind, stain, level, SEA))
                    else:
                        imgs.append(half(world, side, kind, stain, level)[0])
            out[f'ground_{world}_{side}'] = imgs
            if world == 'ocean':
                img = SEA.crop((0 if side == 'l' else 16, 96, 16 if side == 'l' else 32, 160))
                out[f'deep_{world}_{side}'] = [img, img]
            else:
                out[f'deep_{world}_{side}'] = [deep(world, side, 'flat'), deep(world, side, 'cliff')]
    return out


SEA = sea_texture()
