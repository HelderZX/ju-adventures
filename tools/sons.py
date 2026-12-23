"""Os efeitos sonoros do jogo, feitos de notas simples. As músicas são de tools/musica.py.

Cada nota: frequência inicial e final, duração, onda, volume e atraso. Ficam em sounds/, um som do GameMaker
por efeito, em amostras de 16 bits a 44100 por segundo.
"""
import math
import struct
import wave as wav
from pathlib import Path

RATE = 44100
LOUD = 3  # as notas vêm escritas com o volume da versão web, baixo demais para a coluna de um telemóvel

SOUNDS = {
    'jump': [(300, 620, 0.12, 'triangle', 0.16, 0)],
    'land': [(150, 80, 0.06, 'triangle', 0.1, 0)],
    'grape': [(880, 880, 0.06, 'square', 0.04, 0), (1319, 1319, 0.14, 'square', 0.04, 0.06)],
    'full': [(f, f, 0.12, 'triangle', 0.12, i * 0.06) for i, f in enumerate([659, 880, 1175, 1568])],
    'bubble': [(240, 960, 0.3, 'sine', 0.2, 0)],
    'pop': [(900, 180, 0.12, 'triangle', 0.2, 0), (200, 90, 0.1, 'square', 0.05, 0)],
    'bounce': [(180, 700, 0.22, 'sine', 0.2, 0)],
    'splash': [(700 - i * 90, 160, 0.14, 'triangle', 0.09, i * 0.03) for i in range(5)],
    'alert': [(740, 740, 0.07, 'square', 0.04, 0), (740, 740, 0.07, 'square', 0.04, 0.13)],
    'hit': [(220, 45, 0.3, 'sawtooth', 0.18, 0), (90, 40, 0.3, 'square', 0.12, 0)],
    'record': [(f, f, 0.18, 'triangle', 0.12, i * 0.09) for i, f in enumerate([523, 659, 784, 1047, 1319])],
    'tap': [(440, 520, 0.05, 'triangle', 0.1, 0)],
    'count': [(520, 520, 0.06, 'triangle', 0.1, 0)],
}

def wave(kind, phase):
    if kind == 'sine':
        return math.sin(2 * math.pi * phase)
    if kind == 'square':
        return 1 if phase < 0.5 else -1
    if kind == 'triangle':
        return 4 * phase if phase < 0.25 else 2 - 4 * phase if phase < 0.75 else 4 * phase - 4
    return 2 * ((phase + 0.5) % 1) - 1


def mix(notes, seconds):
    total = math.ceil(seconds * RATE)
    out = [0.0] * total
    for start, to, time, kind, volume, wait in notes:
        first = int(wait * RATE)
        count = int(time * RATE)
        ratio = to / start
        fade = 0.0001 / volume
        phase = 0.0
        for i in range(count):
            t = i / count
            phase = (phase + start * ratio ** t / RATE) % 1
            at = first + i
            if at >= total:
                break
            out[at] += wave(kind, phase) * volume * fade ** t
    return struct.pack(f'<{total}h', *(int(max(-1, min(1, v * LOUD)) * 32767) for v in out))


def build(root):
    """Escreve sounds/snd_<nome>/snd_<nome>.wav e devolve a duração de cada um."""
    made = {}
    for name, notes in SOUNDS.items():
        seconds = max(n[5] + n[2] for n in notes)
        folder = Path(root) / 'sounds' / f'snd_{name}'
        folder.mkdir(parents=True, exist_ok=True)
        with wav.open(str(folder / f'snd_{name}.wav'), 'wb') as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes(mix(notes, seconds))
        made[name] = seconds
    return made
