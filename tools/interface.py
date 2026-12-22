"""Placar, botões, quadros e pequenos enfeites, com a madeira e o ouro do botão original."""
import math

from PIL import Image

from gm import frames, rgb

INK = rgb('#131313')
PAL = {'i': INK, 'w': rgb('#ffffff'), 's': rgb('#c7cfdd'), 'd': rgb('#92a1b9'), 'g': rgb('#ffc825'), 'o': rgb('#ffa214'),
       'r': rgb('#ea323c'), 'R': rgb('#891e2b'), 'p': rgb('#f68187'), 'b': rgb('#8a4836'), 'B': rgb('#5d2c28'), 'y': rgb('#ffeb57'),
       'G': rgb('#33984b'), 'l': rgb('#5ac54f'), 't': rgb('#fac67d'), 'T': rgb('#e9914c'), 'v': rgb('#f389f5'), 'e': rgb('#e6e6e6')}


def drawn(rows):
    img = Image.new('RGBA', (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                img.putpixel((x, y), PAL[c])
    return img


def panel(w, h):
    """O botão de madeira do original, esticado sem deformar os cantos."""
    base = frames('button')[0]
    img = Image.new('RGBA', (w, h))
    bw, bh, c = base.width, base.height, 10
    dark = [sum(sum(base.getpixel((x, y))[:3]) for x in range(c, bw - c)) for y in range(c, bh - c)]
    plain = c + dark.index(max(dark))  # uma linha de madeira sem junta, para as tábuas dos quadros serem mais largas
    for y in range(h):
        sy = y if y < c else bh - (h - y) if y >= h - c else (plain if h > bh and (y - c) % 16 > 7 else c + (y - c) % 16 % (bh - 2 * c))
        for x in range(w):
            sx = x if x < c else bw - (w - x) if x >= w - c else c + (x - c) % (bw - 2 * c)
            img.putpixel((x, y), base.getpixel((sx, sy)))
    return img


def pressed(img):
    """O mesmo botão em baixo: desce um pixel e fica mais escuro."""
    out = Image.new('RGBA', img.size)
    for y in range(img.height - 1):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            out.putpixel((x, y + 1), (round(r * .78), round(g * .78), round(b * .78), a))
    return out


ICONS = {
    'sound': ['....ww......', '...www...w..', '..wwww....w.', 'wwwwww..w..w', 'wwwwww...w.w', 'wwwwww...w.w',
              'wwwwww..w..w', '..wwww....w.', '...www...w..', '....ww......'],
    'mute': ['....ww......', '...www......', '..wwww......', 'wwwwww.r...r', 'wwwwww..r.r.', 'wwwwww...r..',
             'wwwwww..r.r.', '..wwww.r...r', '...www......', '....ww......'],
    'pause': ['www..www'] * 10,
    'home': ['.....ww.....', '....wwww....', '...wwwwww...', '..wwwwwwww..', '.wwwwwwwwww.', 'wwwwwwwwwwww',
             '..wwwwwwww..', '..www..www..', '..www..www..', '..www..www..'],
    'again': ['...wwwww.w..', '..wwwwwwww..', '.www...www..', '.ww...wwww..', '.ww.........', '.ww......ww.', '.ww......ww.',
              '.www....www.', '..wwwwwwww..', '...wwwwww...'],
    'shake': ['.w..wwww..w.', 'w...wssw...w', 'w.w.wssw.w.w', 'w.w.wssw.w.w', 'w.w.wssw.w.w', 'w.w.wssw.w.w', 'w.w.wssw.w.w',
              'w.w.wwww.w.w', 'w...wwsw...w', '.w..wwww..w.'],
    'still': ['....wwww....', '....wssw....', 'r...wssw...r', '.r..wssw..r.', '..r.wssw.r..', '..r.wssw.r..', '.r..wssw..r.',
              'r...wwww...r', '....wwsw....', '....wwww....'],
    'play': ['ww......', 'wwww....', 'wwwwww..', 'wwwwwwww', 'wwwwwwww', 'wwwwww..', 'wwww....', 'ww......'],
}


def outlined(icon):
    img = Image.new('RGBA', (icon.width + 2, icon.height + 3))
    for y in range(icon.height):
        for x in range(icon.width):
            if icon.getpixel((x, y))[3]:
                for i in range(3):
                    for j in range(4):
                        img.putpixel((x + i, y + j), INK)
    img.paste(icon, (1, 1), icon)
    return img


def square(name):
    img = panel(30, 28)
    icon = outlined(drawn(ICONS[name]))
    img.paste(icon, ((30 - icon.width) // 2, (28 - icon.height) // 2), icon)
    return [img, pressed(img)]


def touch(kind):
    """Botão redondo para o polegar: translúcido, para se ver o jogo por baixo; aceso quando se carrega."""
    size = 56
    out = []
    for lit, ring in ((False, '#ffffff'), (True, '#ffffff'), (False, '#ffc825')):
        img = Image.new('RGBA', (size, size))
        mid = (size - 1) / 2
        for y in range(size):
            for x in range(size):
                d = math.hypot(x - mid, y - mid)
                if d < 27.6:
                    img.putpixel((x, y), rgb('#131313', 190) if d > 26.4 else rgb(ring, 235) if d > (24.4 if ring == '#ffffff' else 22.4)
                                 else (rgb('#ffc825', 190) if lit else rgb('#131313', 84)))
        if kind == 'bubble':
            b = frames('bubble')[0]
            b = b.crop(b.getbbox())
            for y in range(b.height):
                for x in range(b.width):
                    p = b.getpixel((x, y))
                    if p[3] > 200:
                        img.putpixel((x + (size - b.width) // 2, y + (size - b.height) // 2), p)
            g = frames('grape')[0]
            img.alpha_composite(g, ((size - 16) // 2, (size - 16) // 2))
        else:
            rows = ['.........ww.........', '........wwww........', '.......wwwwww.......', '......wwwwwwww......', '.....wwwwwwwwww.....',
                    '....wwwwwwwwwwww....', '...wwwwwwwwwwwwww...', '..wwwwwwwwwwwwwwww..'] + ['.......wwwwww.......'] * 9
            icon = drawn(rows if kind == 'up' else rows[::-1])
            icon = outlined(icon)
            img.alpha_composite(icon, ((size - icon.width) // 2, (size - icon.height) // 2))
        out.append(img)
    return out


THEMES = [  # deserto, floresta, oceano: claro, cor, sombra, fundo em cima e em baixo
    ('#e69c69', '#bf6f4a', '#8a4836', '#5d2c28', '#8a4836'),
    ('#33984b', '#1e6f50', '#134c4c', '#0c2e44', '#134c4c'),
    ('#0098dc', '#0069aa', '#00396d', '#00396d', '#00508a'),
]


def scoreboard(theme):
    """O placar original, redesenhado a metade para ter o mesmo tamanho de pixel do resto do jogo."""
    light, main, dark, top, bottom = map(rgb, theme)
    img = Image.new('RGBA', (112, 59))

    def rail(x, y, long, knob=True):
        for i in range(long):
            for j, c in enumerate((INK, light, main, INK)):
                img.putpixel((x + i, y + j), c)
        if knob:
            for j, row in enumerate(['.iii.', 'ilmmi', 'immmi', 'imddi', '.iii.']):
                for i, k in enumerate(row):
                    if k != '.':
                        img.putpixel((x + long - 1 + i, y - 1 + j + (0 if j < 3 else 0)), {'i': INK, 'l': light, 'm': main, 'd': dark}[k])

    rail(28, 5, 34)
    rail(28, 21, 46)
    rail(28, 34, 46)
    rail(28, 50, 34)  # um pixel abaixo do original, para o número das uvas ter folga dos dois lados
    for y in range(24, 35):  # caixa da barra
        for x in range(31, 71):
            edge = x in (31, 70)
            img.putpixel((x, y), dark if edge else INK if y in (24, 34) or x in (32, 69) else rgb('#272727'))
    for y in range(59):  # cápsula
        for x in range(32):
            cy = 15.5 if y < 16 else 42.5 if y > 42 else y
            d = math.hypot(x - 15.5, y - cy)
            if d < 16.1:
                k = max(0, min(1, (y - 26) / 30))
                inside = tuple(round(a + (b - a) * k) for a, b in zip(top, bottom))
                img.putpixel((x, y), INK if d > 15 else light if d > 14 else main if d > 13 else INK if d > 12 else inside)
    for y in range(32):  # medalhão da estrela
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5)
            if d < 16.1:
                img.putpixel((x, y), INK if d > 15 else (light if x + y < 31 else dark) if d > 14 else main)
    old = frames('scoreboard1')[0]
    star = old.crop((32, 30, 96, 94)).crop((0, 0, 64, 64))
    for (box, at) in (((16, 14, 48, 48), (8, 7)), ((16, 72, 48, 104), (8, 34))):
        part = old.crop(box).resize(((box[2] - box[0]) // 2, (box[3] - box[1]) // 2), Image.NEAREST)
        for y in range(part.height):
            for x in range(part.width):
                p = part.getpixel((x, y))
                warm = p[0] > 230 and p[1] > 140 and p[2] < 90
                fruit = p[:3] in FRUIT
                if box[1] < 60 and warm or box[1] > 60 and fruit:
                    img.putpixel((at[0] + x, at[1] + y), p)
                    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        q = part.getpixel((x + i, y + j)) if 0 <= x + i < part.width and 0 <= y + j < part.height else (0, 0, 0, 0)
                        if q[0] < 40 and q[1] < 40 and q[2] < 40:
                            img.putpixel((at[0] + x + i, at[1] + y + j), INK)
    return img


FRUIT = {p[:3] for p in frames('grape')[0].getdata() if p[3] and max(p[:3]) > 40}

# Enfeites sem perigo: ficam deitados na faixa de cima do chão
DECOR = {
    'desert': [['.ww..ww.', 'wwwwwwww', '.ss..ss.'], ['..tt..', '.tTTt.', 'tTTTTT'], ['l..l.', '.ll.l', '..Gl.']],
    'florest': [['.w.', 'wgw', '.w.'], ['.v.', 'vyv', '.v.', '.G.'], ['.rr.', 'rwrr', '.ss.'], ['g.g', '.G.']],
    'ocean': [['..v..', 'vvvvv', '.vvv.', '.v.v.'], ['.sss.', 'sdsds', '.dsd.'], ['.p.p.', 'ppppp', '.TpT.'], ['.dd.', 'dssd']],
}


# Enterrados: a segunda letra é a sombra, com as cores da terra de cada mundo
BURIED = [
    ['..aaaa..', '.aaaaaa.', 'aaaaaaab', 'aaaaaabb', '.aabbbb.'],
    ['.aa.......aa', 'aaaaaaaaaaaa', '.bbbbbbbbbb.', '.aa.......aa'],
    ['..aaaaa..', '.a.....a.', 'a..aaa..a', 'a.a...a.a', 'a.a.aaa.a', 'a..a...a.', '.a..aaa..', '..aa.....'],
    ['aa....aaa.', 'aab..aaaab', '.b...aaabb', '......bbb.', '.aa.......', 'aaab......', '.bb.......'],
]
SOIL = {'desert': ('#a65b40', '#733a2f'), 'florest': ('#6b3a34', '#391f21')}


def buried(world):
    a, b = map(rgb, SOIL[world])
    out = {}
    for n, rows in enumerate(BURIED):
        img = Image.new('RGBA', (max(map(len, rows)), len(rows)))
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != '.':
                    img.putpixel((x, y), a if c == 'a' else b)
        out[f'buried_{world}{n}'] = [img]
    return out


def splash():
    """Salpico de entrar e sair da água."""
    out = []
    for n in range(6):
        img = Image.new('RGBA', (48, 32))
        for k in range(-4, 5):
            t = n + 1
            x = 24 + k * (1.6 + .55 * t)
            up = (5 - abs(k)) * 1.35 * t - .62 * t * t
            size = 3 if n < 2 else 2 if n < 4 else 1
            for i in range(size):
                for j in range(size + (n < 3)):
                    y = round(30 - up) + j
                    if 0 <= y < 32:
                        img.putpixel((round(x) + i, y), rgb('#ffffff') if j == 0 else rgb('#94fdff'))
        out.append(img)
    return out


def ocean_obstacle(n):
    """O pé de areia dos corais passa a ter a cor do fundo do mar novo."""
    img = frames(f'obstacle_ocean{n}')[0]
    new = {'#fac67d': '#e3e8f1', '#f3b968': '#c7cfdd', '#edab50': '#c7cfdd', '#e9914c': '#92a1b9', '#e07438': '#657392'}
    swap = {rgb(a): rgb(b) for a, b in new.items()}
    for y in range(22, 32):
        for x in range(32):
            p = img.getpixel((x, y))
            if p in swap and (n != 4 or y > 23):
                img.putpixel((x, y), swap[p])
    return img


def interface():
    out = {'touch_' + k: touch(k) for k in ('up', 'down', 'bubble')}
    for name in ICONS:
        if name != 'play':
            out['button_' + name] = square(name)
    for name, w in (('small', 80), ('wide', 112)):
        img = panel(w, 28)
        out['button_' + name] = [img, pressed(img)]
    out['panel'] = [panel(210, 136)]
    out['icon_play'] = [outlined(drawn(ICONS['play']))]
    out['hud'] = [scoreboard(t) for t in THEMES]
    out['splash'] = splash()
    for world in SOIL:
        out.update(buried(world))
    for world, items in DECOR.items():
        for i, rows in enumerate(items):
            out[f'decor_{world}{i}'] = [drawn(rows)]
    return out
