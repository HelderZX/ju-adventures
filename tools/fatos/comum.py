"""O que os fatos de corpo inteiro partilham: tirar a roupa da Julia e guardar a cara e as pernas."""
from corpo import INK, TOP, outline, rgb

SHADE = rgb('#8a4836') + (255,)


def around(p):
    x, y = p
    return (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)


def undress(f, covered, back=0, up=0):
    """Apaga o quadro e devolve a cara e o que o fato não tapa das pernas, com os calções à sombra do fato."""
    old = {p: f.px[p] for p in f.solid}
    face = {(x, y): old[x, y] for x in range(f.l, f.r + 1) for y in range(f.t, f.b + 1) if old[x, y][:3] not in TOP}
    legs = {p for part in (f.legs, f.shoes, f.top, f.shorts) for p in part if not covered(*p)}
    f.img.paste((0, 0, 0, 0), (0, 0, *f.img.size))
    return face, {(x - back, y - up): SHADE if (x, y) in f.shorts else old[x, y] for x, y in legs}


def draw(f, points, line=False):
    if line:
        outline(f, points)
    for p, c in points.items():
        f.px[p] = c


def pinholes(f):
    """Fecha os píxeis de fundo presos entre o fato e as pernas."""
    clear = [(x, y) for x in range(1, f.img.width - 1) for y in range(1, f.img.height - 1) if not f.px[x, y][3]]
    for p in [p for p in clear if all(f.px[q][3] for q in around(p))]:
        f.put(*p, INK)
