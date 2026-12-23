"""Junta os desenhos do projeto GameMaker e os novos num só ficheiro para a versão web e Android.

    python3 tools/sprites.py

Escreve referencia/sprites.png, referencia/sprites.js, referencia/icon-*.png e os ícones da app Android.
"""
import json
import os

from PIL import Image

from gm import ROOT, frames
from ground import pieces
from interface import interface, ocean_obstacle
from letters import CHARS, fonts
from scenery import scenery

WEB = os.path.join(ROOT, 'referencia')
RES = os.path.join(ROOT, 'android/app/src/main/res')

NAMES = ['player_run', 'player_jump', 'player_swim', 'pidgeon', 'fish1', 'fish2', 'fish3', 'fish4', 'bubble', 'bubble_bright',
         'bubble_colors', 'grape', 'grapeDestroy', 'alert', 'logo', 'scoreboard_bar', 'scoreboard_bar_full', 'water',
         'bg2', 'bg2_1', 'bg2_back', 'bg2_cover', 'bg3', 'bg3_back', 'bg3_bubbles', 'bg3_shine1',
         *(f'obstacle_{w}{i}' for w in ('desert', 'florest') for i in range(1, 5))]

# Os azuis da água, do mais escuro ao mais claro
WATER = [(0x00, 0xaf, 0xe9, 255), (0x00, 0xcd, 0xf9, 255), (0x4e, 0xf6, 0xff, 255), (0x94, 0xfd, 0xff, 255)]


def smaller(src, k):
    """O logótipo do menu a três quartos do original. Cada pixel novo fica com a cor que mais área ocupava no
    sítio dele, sem misturar cores: misturadas, o desenho ficava desfocado. O contorno escuro pesa mais na
    escolha, para não se partir onde só tinha um pixel."""
    colors = [c for n, c in sorted(src.getcolors(100000), reverse=True) if c[3] == 255]
    ink = min(colors, key=lambda c: sum(c[:3]))
    w, h = round(src.width * k), round(src.height * k)
    px = src.load()
    out = Image.new('RGBA', (w, h))
    for y in range(h):
        y0, y1 = y / k, (y + 1) / k
        for x in range(w):
            x0, x1 = x / k, (x + 1) / k
            votes = {}
            for j in range(int(y0), min(src.height, int(y1 - 1e-9) + 1)):
                tall = min(y1, j + 1) - max(y0, j)
                for i in range(int(x0), min(src.width, int(x1 - 1e-9) + 1)):
                    c = px[i, j] if px[i, j][3] >= 128 else (0, 0, 0, 0)
                    votes[c] = votes.get(c, 0) + tall * (min(x1, i + 1) - max(x0, i))
            if ink in votes:
                votes[ink] *= 1.7
            out.putpixel((x, y), max(votes, key=votes.get))
    return out


TURNS = [-40, -35, -30, -25, -20, -15, -10, -5, 5, 10, 15, 20]


def double(img):
    """Duplica o tamanho alisando os degraus das diagonais (Scale2x), sem inventar cores."""
    w, h = img.size
    src = img.load()
    out = Image.new('RGBA', (w * 2, h * 2))
    dst = out.load()
    at = lambda x, y: src[min(w - 1, max(0, x)), min(h - 1, max(0, y))]
    for y in range(h):
        for x in range(w):
            p, a, b, c, d = src[x, y], at(x, y - 1), at(x + 1, y), at(x - 1, y), at(x, y + 1)
            dst[x * 2, y * 2] = c if c == a and c != d and a != b else p
            dst[x * 2 + 1, y * 2] = b if a == b and a != c and b != d else p
            dst[x * 2, y * 2 + 1] = c if d == c and d != b and c != a else p
            dst[x * 2 + 1, y * 2 + 1] = b if b == d and b != a and d != c else p
    return out


def turned(frames, origin, side=48):
    """A Julia a nadar, inclinada de 5 em 5 graus. Rodar os pixels no ecrã deixava o contorno em serrilha: aqui
    cada desenho é ampliado oito vezes com as diagonais alisadas, rodado, e reduzido outra vez ficando cada pixel
    com a cor do seu centro, que é o que mantém os traços de um pixel, como os olhos. Sai um quadro por inclinação e por passo da braçada, à volta do centro do corpo."""
    out = []
    for angle in TURNS:
        for frame in frames:
            base = Image.new('RGBA', (side, side))
            base.paste(frame, (side // 2 - origin[0], side // 2 - origin[1]))
            big = double(double(double(base))).rotate(-angle, Image.NEAREST, center=(side * 4, side * 4))
            px = big.load()
            small = Image.new('RGBA', (side, side))
            for y in range(side):
                for x in range(side):
                    c = px[x * 8 + 4, y * 8 + 4]
                    small.putpixel((x, y), c if c[3] >= 128 else (0, 0, 0, 0))
            out.append(small)
    return out


def main():
    sprites = {n: frames(n) for n in NAMES}
    for i in range(1, 5):
        sprites[f'obstacle_ocean{i}'] = [ocean_obstacle(i)]
    # A água do jogo GameMaker: o desenho original sem a margem vazia, e o mesmo um tom acima para a luz que passa
    wave = sprites['water'][0].crop((0, 44, 32, 64))
    up = dict(zip(WATER, WATER[1:] + [(255, 255, 255, 255)]))
    light = wave.copy()
    light.putdata([up.get(p, p) for p in wave.getdata()])
    sprites.update(wave=[wave], wave_light=[light])
    sprites['logo'] = [smaller(sprites['logo'][0], 0.75)]
    sprites['player_swim_turn'] = turned(sprites['player_swim'], (17, 14))
    sprites.update({k: [v] for k, v in scenery().items()})
    sprites.update(pieces())
    sprites.update(interface())
    letters, widths = fonts()
    sprites.update(letters)

    size = 2048
    sheet = Image.new('RGBA', (size, 4096))
    atlas, x, y, row = {}, 0, 0, 0
    for name, imgs in sorted(sprites.items(), key=lambda s: -s[1][0].height):
        spots = []
        w, h = max(i.width for i in imgs), max(i.height for i in imgs)
        for img in imgs:
            if x + img.width > size:
                x, y, row = 0, y + row + 1, 0
            sheet.paste(img, (x, y))
            spots.append([x, y])
            x += img.width + 1
            row = max(row, img.height)
        atlas[name] = {'w': w, 'h': h, 'f': spots}
    sheet.crop((0, 0, size, y + row)).save(f'{WEB}/sprites.png', optimize=True)
    with open(f'{WEB}/sprites.js', 'w', encoding='utf-8', newline='\n') as out:
        out.write('// Gerado por tools/sprites.py\nconst ATLAS = ' + json.dumps(atlas, separators=(',', ':'))
                  + '\nconst LETTERS = ' + json.dumps(dict(zip(CHARS, enumerate(widths))), ensure_ascii=False, separators=(',', ':')) + '\n')
    print('folha', size, y + row)

    # Ícones: a Julia a correr no deserto
    girl = sprites['player_run'][3]
    girl = girl.crop(girl.getbbox())
    scene = Image.new('RGBA', (232, 232))
    for n in ('bg2_back', 'bg2_1', 'bg2'):
        scene.alpha_composite(sprites[n][0].crop((60, 0, 292, 232)))
    scene = scene.crop((36, 60, 196, 220)).crop((0, 0, 160, 160))

    def icon(px, share):
        img = scene.resize((px, px), Image.LANCZOS)
        k = max(1, round(px * share / girl.height))
        big = girl.resize((girl.width * k, girl.height * k), Image.NEAREST)
        img.alpha_composite(big, ((px - big.width) // 2, (px - big.height) // 2))
        return img

    for px in (192, 512):
        icon(px, .7).save(f'{WEB}/icon-{px}.png', optimize=True)
    for folder, k in (('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)):
        os.makedirs(f'{RES}/mipmap-{folder}', exist_ok=True)
        icon(int(48 * k), .7).save(f'{RES}/mipmap-{folder}/ic_launcher.png', optimize=True)
        px = int(108 * k)
        scene.resize((px, px), Image.LANCZOS).save(f'{RES}/mipmap-{folder}/ic_launcher_background.png', optimize=True)
        front = Image.new('RGBA', (px, px))
        s = max(1, round(px * .5 / girl.height))
        big = girl.resize((girl.width * s, girl.height * s), Image.NEAREST)
        front.paste(big, ((px - big.width) // 2, (px - big.height) // 2), big)
        front.save(f'{RES}/mipmap-{folder}/ic_launcher_foreground.png', optimize=True)


main()
