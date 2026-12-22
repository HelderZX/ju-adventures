"""Compara duas pastas de resultados de teste: as imagens, ponto a ponto, e o rasto da partida.

    python tools/compara.py <pasta da versão web> <pasta do GameMaker> [pasta para as diferenças]

Para cada imagem diz quantos pontos são diferentes. Com a terceira pasta, guarda as duas imagens
lado a lado com as diferenças a vermelho.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops


def images(a, b, out):
    worst = 0
    for one in sorted(a.glob('teste_*.png')):
        other = b / one.name
        if not other.exists():
            print(f'{one.stem[6:]:<12} FALTA no GameMaker')
            worst = 1
            continue
        x = Image.open(one).convert('RGB')
        y = Image.open(other).convert('RGB')
        if x.size != y.size:
            print(f'{one.stem[6:]:<12} tamanhos diferentes: {x.size} e {y.size}')
            worst = 1
            continue
        # Diferente: qualquer cor que não seja igual. A sério: mais de 3 níveis em 255 numa das cores,
        # que já não é arredondamento de uma transparência
        far = [max(p) for p in ImageChops.difference(x, y).getdata()]
        mask = Image.new('L', x.size)
        mask.putdata([255 if v > 3 else 0 for v in far])
        count = sum(1 for v in far if v > 3)
        box = mask.getbbox()
        print(f'{one.stem[6:]:<12} {x.size[0]}x{x.size[1]}  diferentes: {sum(1 for v in far if v):>6}  a sério: {count:>6}  maior desvio: {max(far):>3}' + (f'  zona {box}' if box else ''))
        if count and out:
            out.mkdir(parents=True, exist_ok=True)
            sheet = Image.new('RGB', (x.size[0] * 3 + 8, x.size[1]), (40, 40, 40))
            sheet.paste(x, (0, 0))
            sheet.paste(y, (x.size[0] + 4, 0))
            red = Image.new('RGB', x.size, (255, 0, 0))
            sheet.paste(Image.composite(red, y.point(lambda v: v // 3), mask), (x.size[0] * 2 + 8, 0))
            sheet.resize((sheet.size[0] * 2, sheet.size[1] * 2), Image.NEAREST).save(out / one.name)
        worst = max(worst, count)
    return worst


def trace(a, b):
    x = (a / 'teste_rasto.txt').read_text().split('\n')
    y = (b / 'teste_rasto.txt').read_text().split('\n')
    x = [line.split() for line in x if line.strip()]
    y = [line.split() for line in y if line.strip()]
    for n, (p, q) in enumerate(zip(x, y)):
        same = len(p) == len(q) and all(u == v or abs(float(u) - float(v)) < 0.0001 for u, v in zip(p[2:], q[2:])) and p[1] == q[1]
        if not same:
            print(f'rasto: diverge no passo {n}\n  web       {" ".join(p)}\n  GameMaker {" ".join(q)}')
            return False
    print(f'rasto: {len(x)} passos na web, {len(y)} no GameMaker, ' + ('todos iguais' if len(x) == len(y) else 'COMPRIMENTOS DIFERENTES'))
    return len(x) == len(y)


if __name__ == '__main__':
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    ok = trace(a, b)
    worst = images(a, b, out)
    sys.exit(0 if ok and worst == 0 else 1)
