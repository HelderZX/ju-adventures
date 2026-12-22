"""Os sons e as músicas do jogo, feitos de notas simples, como na versão web.

Cada nota: frequência inicial e final, duração, onda, volume e atraso. Ficam em datafiles/sons,
em amostras de 16 bits a 22050 por segundo, que é como o GameMaker as lê.
"""
import math
import struct
from pathlib import Path

RATE = 22050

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

# Música: uma volta de 32 tempos por mundo, em meios-tons a contar do lá; None é silêncio
N = None
SONGS = {
    'menu': (0.2, 'triangle', [12, N, 16, N, 19, N, 16, N, 21, N, 19, N, 16, N, 14, N, 12, N, 14, N, 16, N, 19, N, 16, N, 14, N, 12, N, N, N], [0, 5, 9, 7]),
    'desert': (0.16, 'square', [12, N, 13, 16, N, 13, 12, N, 17, N, 16, 13, N, 12, 10, N, 12, N, 13, 16, N, 17, 19, N, 17, 16, 13, N, 12, N, N, N], [0, 1, 0, -2]),
    'ocean': (0.24, 'sine', [19, N, N, 14, N, N, 17, N, 21, N, N, 17, N, N, 14, N, 19, N, N, 24, N, N, 21, N, 17, N, 19, N, 14, N, N, N], [0, -4, -2, 3]),
    'florest': (0.17, 'triangle', [12, 16, 19, N, 21, 19, 16, N, 14, 17, 21, N, 19, N, 16, N, 12, 16, 19, N, 24, 21, 19, N, 17, 16, 14, N, 12, N, N, N], [0, 5, 3, 7]),
}


def wave(kind, phase):
    if kind == 'sine':
        return math.sin(2 * math.pi * phase)
    if kind == 'square':
        return 1 if phase < 0.5 else -1
    if kind == 'triangle':
        return 4 * phase if phase < 0.25 else 2 - 4 * phase if phase < 0.75 else 4 * phase - 4
    return 2 * ((phase + 0.5) % 1) - 1


def mix(notes, seconds, loop=False):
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
            if loop:
                at %= total
            elif at >= total:
                break
            out[at] += wave(kind, phase) * volume * fade ** t
    return struct.pack(f'<{total}h', *(int(max(-1, min(1, v)) * 32767) for v in out))


def song(beat, kind, lead, bass):
    pitch = lambda k: 220 * 2 ** (k / 12)
    notes = []
    for step in range(32):
        n = lead[step]
        if n is not None:
            notes.append((pitch(n), pitch(n), beat * 1.7, kind, 0.018 if kind == 'square' else 0.045, step * beat))
        if step % 4 == 0:
            low = pitch(bass[(step >> 3) % 4] - 12)
            notes.append((low, low, beat * 3, 'triangle', 0.07, step * beat))
    return mix(notes, 32 * beat, loop=True)


def build(folder):
    """Escreve os ficheiros e devolve os nomes."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for name, notes in SOUNDS.items():
        (folder / f'{name}.pcm').write_bytes(mix(notes, max(n[5] + n[2] for n in notes)))
        made.append(f'{name}.pcm')
    for name, parts in SONGS.items():
        (folder / f'musica_{name}.pcm').write_bytes(song(*parts))
        made.append(f'musica_{name}.pcm')
    return made
