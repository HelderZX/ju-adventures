"""Fatos da Julia, feitos por cima dos desenhos originais de correr, saltar e nadar.

    python3 tools/skins.py

Escreve origem/fatos/<fato>_<movimento>.png: uma tira por movimento, com os quadros na mesma ordem do original.
Cada quadro tem a margem PAD (tools/corpo.py) à volta do desenho original, para caberem capuzes, asas e caudas; a
origem do sprite passa a ser a original mais PAD. Cada fato vive em tools/fatos/<fato>.py. A cara e o tom de pele
nunca mudam.
"""
import importlib
import os

from PIL import Image

from corpo import dressed
from gm import ROOT

OUT = os.path.join(ROOT, 'origem/fatos')
MOVES = ['player_run', 'player_jump', 'player_swim']
SKINS = ['cacto', 'pombo', 'lanterna', 'raia', 'uvas', 'boia']


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in SKINS:
        skin = importlib.import_module(f'fatos.{name}').vestir
        for move in MOVES:
            imgs = dressed(skin, move)
            w, h = imgs[0].size
            strip = Image.new('RGBA', (w * len(imgs), h))
            for n, img in enumerate(imgs):
                strip.paste(img, (n * w, 0))
            strip.save(f'{OUT}/{name}_{move[7:]}.png', optimize=True)


if __name__ == '__main__':
    main()
