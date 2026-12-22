"""Lê os desenhos originais (origem/sprites), sem lhes mexer."""
import json
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def frames(name):
    """As imagens de um sprite, pela ordem da animação no GameMaker."""
    folder = f'{ROOT}/origem/sprites/spr_{name}'
    text = re.sub(r',(\s*[}\]])', r'\1', open(f'{folder}/spr_{name}.yy', encoding='utf-8-sig').read())
    keys = json.loads(text)['sequence']['tracks'][0]['keyframes']['Keyframes']
    ids = [k['Channels']['0']['Id']['name'] for k in sorted(keys, key=lambda k: k['Key'])]
    return [Image.open(f'{folder}/{i}.png').convert('RGBA') for i in ids]


def rgb(code, alpha=255):
    return tuple(int(code[i:i + 2], 16) for i in (1, 3, 5)) + (alpha,)
