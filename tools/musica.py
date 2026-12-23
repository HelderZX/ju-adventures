"""As músicas do jogo, escritas nota a nota e tocadas por instrumentos feitos aqui.

    python tools/musica.py [pasta das pistas separadas]

Escreve sounds/snd_musica_<nome>/snd_musica_<nome>.ogg, uma por ecrã (menu, desert, ocean, florest). Cada uma dá
a volta sem emenda: o eco e a sala de cada instrumento continuam do fim para o princípio. Com uma pasta, deixa lá
também cada música em pistas separadas (melodia, acompanhamento, baixo, percussão), para abrir num editor de som,
e a partitura em MIDI, para abrir num programa de música e mexer nas notas.
Precisa de numpy, scipy e ffmpeg.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
SR = 44100
NOTES = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
KINDS = {'': (0, 4, 7, 12), 'm': (0, 3, 7, 12), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '6': (0, 4, 7, 9)}
rng = np.random.default_rng(7)


def midi(name):
    """'f#5' ou 'eb4' em número de nota; o lá de 440 é a4 = 69."""
    k = NOTES[name[0]]
    rest = name[1:]
    while rest[0] in '#b':
        k += 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return k + 12 * (int(rest) + 1)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def chord(name, octave=3):
    """As notas de um acorde, 'Cmaj7' ou 'Ebm', a contar da oitava dada."""
    n = 2 if len(name) > 1 and name[1] in '#b' else 1
    return [midi(name[:n].lower() + str(octave)) + i for i in KINDS[name[n:]]]


def clock(seconds):
    return np.arange(int(seconds * SR)) / SR


def shape(t, dur, attack, release, decay=0, sustain=1):
    """Volume de uma nota ao longo do tempo: sobe, assenta e larga quando a nota acaba."""
    e = np.minimum(t / attack, 1)
    if decay:
        e = e * (sustain + (1 - sustain) * np.exp(-np.maximum(t - attack, 0) / decay))
    return e * np.clip((dur + release - t) / release, 0, 1)


def low(x, cut, order=2):
    return signal.sosfilt(signal.butter(order, cut, 'low', fs=SR, output='sos'), x)


def high(x, cut, order=2):
    return signal.sosfilt(signal.butter(order, cut, 'high', fs=SR, output='sos'), x)


def vibrato(t, f, rate, depth, after):
    """A fase de uma nota que treme um pouco depois de assente."""
    wobble = 1 + depth * np.sin(2 * np.pi * rate * t) * np.clip((t - after) / 0.2, 0, 1)
    return 2 * np.pi * np.cumsum(f * wobble) / SR


def harmonics(phase, f, weight, top=14000, most=40):
    """Uma onda feita das suas parciais, só até onde o ouvido as distingue: sem o chiado das ondas a direito."""
    out = np.zeros_like(phase)
    for k in range(1, min(most, int(top / f)) + 1):
        w = weight(k)
        if w:
            out += w * np.sin(k * phase)
    return out


# ---------- Instrumentos: cada um recebe a frequência e a duração e devolve a nota com a sua cauda ----------

def kalimba(f, dur):
    t = clock(1.3)
    p = 2 * np.pi * f * t
    return np.sin(p + 2.0 * np.exp(-t / 0.045) * np.sin(4 * p)) * np.exp(-t / 0.32) * np.minimum(t / 0.002, 1)


def bell(f, dur):
    t = clock(2.6)
    p = 2 * np.pi * f * t
    return (np.sin(p + 1.4 * np.exp(-t / 0.5) * np.sin(3.5 * p)) * np.exp(-t / 0.8) * np.minimum(t / 0.003, 1)
            * np.clip((2.6 - t) / 0.3, 0, 1))


def flute(f, dur):
    t = clock(dur + 0.14)
    p = vibrato(t, f, 5.2, 0.004, 0.16)
    breath = low(high(rng.standard_normal(len(t)), 1800), 5000) * 0.035 * (0.4 + np.exp(-t / 0.05))
    return (0.8 * np.sin(p) + 0.22 * np.sin(2 * p) + 0.09 * np.sin(3 * p) + breath) * shape(t, dur, 0.035, 0.14, 0.2, 0.85)


def reed(f, dur):
    """Palheta: entra por baixo da nota e treme, como um mizmar."""
    t = clock(dur + 0.08)
    slide = f * 2 ** (-np.exp(-t / 0.012) / 12)
    p = vibrato(t, slide, 6.0, 0.006, 0.1)
    x = harmonics(p, f, lambda k: np.sin(np.pi * k * 0.2) / k, top=9000)
    return low(x, 4200) * shape(t, dur, 0.012, 0.08, 0.15, 0.8)


def whistle(f, dur):
    t = clock(dur + 0.4)
    p = vibrato(t, f, 4.4, 0.005, 0.25)
    return (np.sin(p) + 0.12 * np.sin(2 * p)) * shape(t, dur, 0.09, 0.4)


def pad(f, dur):
    t = clock(dur + 0.9)
    x = sum(harmonics(2 * np.pi * f * d * t + i, f, lambda k: 1 / k, top=5000, most=16) for i, d in enumerate((0.996, 1, 1.004)))
    return low(x, 1500) * shape(t, dur, 0.45, 0.9) / 3


def bass(f, dur):
    t = clock(dur + 0.07)
    p = 2 * np.pi * f * t
    x = harmonics(p, f, lambda k: 1 / k ** 1.6, top=2500, most=12)
    return x * shape(t, dur, 0.006, 0.07, 0.25, 0.6)


def deep(f, dur):
    """Baixo redondo, quase só a nota: o do mar."""
    t = clock(dur + 0.3)
    p = 2 * np.pi * f * t
    return (np.sin(p) + 0.35 * np.sin(2 * p) + 0.12 * np.sin(3 * p)) * shape(t, dur, 0.04, 0.3)


def pizz(f, dur):
    t = clock(0.5)
    x = harmonics(2 * np.pi * f * t, f, lambda k: 1 / k, top=6000, most=24)
    return low(x, 2600) * np.exp(-t / 0.09) * np.minimum(t / 0.002, 1)


def oud(f, dur):
    t = clock(0.8)
    x = harmonics(2 * np.pi * f * t, f, lambda k: np.sin(np.pi * k * 0.31) / k, top=7000, most=30)
    return low(x, 3200) * (0.75 * np.exp(-t / 0.16) + 0.25 * np.exp(-t / 0.5)) * np.minimum(t / 0.002, 1) * np.clip((0.8 - t) / 0.1, 0, 1)


def noise(seconds):
    return rng.standard_normal(int(seconds * SR))


def kick():
    t = clock(0.22)
    return np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t / 0.028)) / SR) * np.exp(-t / 0.075)


def rim():
    t = clock(0.09)
    return (0.6 * np.sin(2 * np.pi * 820 * t) + 0.5 * high(noise(0.09), 2500)) * np.exp(-t / 0.018)


def clap():
    t = clock(0.16)
    burst = sum(np.exp(-np.maximum(t - d, 0) / 0.012) * (t >= d) for d in (0, 0.011, 0.023))
    return low(high(noise(0.16), 900), 5000) * (0.35 * burst + 0.5 * np.exp(-t / 0.05)) * 0.7


def shaker():
    t = clock(0.07)
    return high(noise(0.07), 5500) * np.minimum(t / 0.012, 1) * np.exp(-t / 0.018) * 0.5


def wood(f=900):
    t = clock(0.1)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.014)


def dum():
    t = clock(0.3)
    return (np.sin(2 * np.pi * np.cumsum(72 + 70 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.11)
            + 0.25 * low(noise(0.3), 900) * np.exp(-t / 0.02))


def tek(f=520):
    t = clock(0.12)
    return (0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.03) + 0.5 * high(noise(0.12), 3000) * np.exp(-t / 0.012))


def wash(seconds):
    """Uma onda a chegar e a ir embora."""
    t = clock(seconds)
    swell = np.sin(np.pi * t / seconds) ** 3
    return low(high(noise(seconds), 300), 1400 + 1800 * 0.5) * swell


# ---------- A música: pistas que dão a volta ----------

class Song:
    def __init__(self, bpm, bars):
        self.step = 60 / bpm / 4  # uma semicolcheia, em segundos
        self.n = int(round(bars * 16 * self.step * SR))
        self.tracks = {}
        self.bpm = bpm
        self.notes = []  # (pista, instrumento, semicolcheia, nota, duração, força), para a partitura em MIDI

    def add(self, track, at, x, gain=1.0, pan=0.0, name=None):
        """Põe um som na pista, a começar na semicolcheia `at`; o que passa do fim continua no princípio."""
        if name:
            self.notes.append((track, name, at, DRUMS[name], 1, gain))
        buf = self.tracks.setdefault(track, np.zeros((2, self.n)))
        left, right = gain * np.cos((pan + 1) * np.pi / 4), gain * np.sin((pan + 1) * np.pi / 4)
        i = int(round(at * self.step * SR)) % self.n
        while len(x):
            part = x[:self.n - i]
            buf[0, i:i + len(part)] += part * left
            buf[1, i:i + len(part)] += part * right
            x = x[len(part):]
            i = 0

    def play(self, track, inst, at, note, steps, gain=1.0, pan=0.0):
        self.notes.append((track, inst.__name__, at, note, steps, gain))
        self.add(track, at, inst(hz(note), steps * self.step), gain, pan)

    def line(self, track, inst, bar, text, gain=1.0, pan=0.0, legato=0.92, up=0):
        """Um compasso de melodia: 'e5:4 g5:4 -:8', nota e duração em semicolcheias."""
        at = bar * 16
        for token in text.split():
            name, steps = token.split(':')
            if name != '-':
                self.play(track, inst, at, midi(name) + up, int(steps) * legato, gain, pan)
            at += int(steps)
        assert at == bar * 16 + 16, f'compasso {bar + 1} com {at - bar * 16} tempos: {text}'

    def echo(self, track, steps, back=0.4, mix=0.35):
        """Repete a pista mais baixo, a saltar de um lado para o outro."""
        dry = self.tracks[track]
        wet = np.zeros_like(dry)
        for k in range(1, 6):
            turn = np.roll(dry, int(round(k * steps * self.step * SR)), axis=1)
            wet += back ** (k - 1) * (turn[::-1] if k % 2 else turn)
        self.tracks[track] = dry + mix * wet

    def room(self, track, seconds=1.4, mix=0.2):
        """Uma sala à volta da pista; dá a volta com a música."""
        dry = self.tracks[track]
        t = clock(seconds)
        wet = np.zeros_like(dry)
        for c in range(2):
            ir = np.zeros(self.n)
            ir[:len(t)] = low(rng.standard_normal(len(t)), 5000) * np.exp(-t / (seconds / 5))
            ir /= np.sqrt(np.sum(ir ** 2))
            wet[c] = np.fft.irfft(np.fft.rfft(dry[c]) * np.fft.rfft(ir), self.n)
        self.tracks[track] = dry + mix * wet

    def mixdown(self, gains):
        stems = {name: self.tracks[name] * g for name, g in gains.items()}
        total = sum(stems.values())
        peak = np.max(np.abs(total))
        squash = lambda x: np.tanh(1.6 * x / peak) / np.tanh(1.6) * 0.9
        return squash(total), {name: s / peak * 0.9 for name, s in stems.items()}, self


def halves(bars):
    """'Dm7/G' são dois acordes no mesmo compasso."""
    return [(b.split('/') * 2)[:2] for b in bars]


# ---------- Menu: fim de tarde na praia. Calma, kalimba e flauta. ----------

def menu():
    s = Song(96, 16)
    bars = halves(['Cmaj7', 'Am7', 'Fmaj7', 'G', 'Cmaj7', 'Am7', 'Fmaj7', 'G',
                   'Fmaj7', 'Em7', 'Dm7', 'G', 'Fmaj7', 'Em7', 'Dm7/G', 'C'])
    tune = ['e5:4 g5:4 c6:6 b5:2', 'a5:6 g5:2 e5:8', 'f5:4 a5:4 c6:6 a5:2', 'g5:8 d5:4 -:4',
            'e5:4 g5:4 c6:4 e6:4', 'd6:6 c6:2 a5:8', 'c6:4 a5:4 f5:4 a5:4', 'g5:12 -:4',
            'a5:2 c6:2 a5:4 f5:4 a5:4', 'g5:2 b5:2 g5:4 e5:8', 'f5:2 a5:2 f5:4 d5:4 f5:4', 'g5:6 a5:2 b5:8',
            'c6:4 a5:4 c6:4 f6:4', 'e6:6 d6:2 b5:8', 'a5:4 f5:4 g5:4 b5:4', 'c6:12 -:4']
    for b, pair in enumerate(bars):
        s.line('melodia', flute, b, tune[b], 0.55)
        if b >= 8:
            s.line('melodia', kalimba, b, tune[b], 0.16, 0.3, up=12)
        for h, name in enumerate(pair):
            at = b * 16 + h * 8
            c = chord(name, 4)
            for i, k in enumerate((0, 2, 1, 2) if h == 0 else (3, 2, 1, 2)):
                s.play('acompanhamento', kalimba, at + i * 2, c[k], 2, 0.3 if i else 0.4, -0.35 if i % 2 else 0.35)
            for k in chord(name, 3)[:3]:
                s.play('acompanhamento', pad, at, k + 12, 8, 0.1)
            root = chord(name, 2)[0]
            if h == 0:
                s.play('baixo', bass, at, root, 5.5, 0.5)
                s.play('baixo', bass, at + 6, root, 2, 0.35)
            else:
                s.play('baixo', bass, at, root + 7 if pair[0] == pair[1] else root, 5.5, 0.42)
                s.play('baixo', bass, at + 6, root, 2, 0.32)
        for i in range(0, 16, 2):
            s.add('percussao', b * 16 + i, shaker(), 0.22 if i % 4 else 0.12, 0.2, name='shaker')
        for i, g in ((0, 0.6), (10, 0.4)):
            s.add('percussao', b * 16 + i, kick(), g, name='kick')
        for i in (4, 12):
            s.add('percussao', b * 16 + i, rim(), 0.22, -0.2, name='rim')
    s.echo('melodia', 3, 0.35, 0.22)
    s.room('melodia', 1.6, 0.22)
    s.room('acompanhamento', 1.4, 0.2)
    return s.mixdown({'melodia': 1.0, 'acompanhamento': 0.9, 'baixo': 0.8, 'percussao': 1.0})


# ---------- Deserto: caravana. Escala árabe, palheta, alaúde e darbuka. ----------

def desert():
    s = Song(112, 16)
    bars = ['D', 'D', 'Eb', 'D', 'D', 'D', 'Cm', 'D', 'Gm', 'Gm', 'D', 'D', 'Eb', 'Cm', 'D', 'D']
    tune = ['d5:4 eb5:2 f#5:2 g5:4 f#5:2 eb5:2', 'd5:6 c5:2 d5:8', 'eb5:4 g5:2 bb5:2 a5:4 g5:2 f#5:2', 'g5:2 f#5:2 eb5:2 d5:2 d5:8',
            'a5:4 bb5:2 a5:2 g5:4 f#5:2 g5:2', 'a5:6 c6:2 a5:8', 'g5:4 eb5:2 g5:2 c6:4 bb5:2 a5:2', 'bb5:2 a5:2 g5:2 f#5:2 d5:8',
            'd6:4 c6:2 bb5:2 a5:4 bb5:2 c6:2', 'd6:6 bb5:2 g5:8', 'a5:2 bb5:2 a5:2 g5:2 f#5:4 a5:4', 'd6:12 -:4',
            'eb6:4 d6:2 c6:2 bb5:4 g5:4', 'c6:4 bb5:2 a5:2 g5:4 eb5:4', 'f#5:2 g5:2 a5:2 bb5:2 a5:2 g5:2 f#5:2 eb5:2', 'd5:12 -:4']
    for b, name in enumerate(bars):
        s.line('melodia', reed, b, tune[b], 0.5)
        c = chord(name, 3)
        # o alaúde: tónica, quinta, oitava; nos compassos em ré acaba no meio-tom acima, que é a cor desta escala
        picks = [c[0], c[2], c[3], c[2], c[0], c[2], c[3] + (1 if name == 'D' else 0), c[2]]
        for i, k in enumerate(picks):
            s.play('acompanhamento', oud, b * 16 + i * 2, k + 12, 2, 0.34 if i % 4 == 0 else 0.26, 0.4 if i % 2 else -0.4)
        root = c[0] - 12
        s.play('baixo', bass, b * 16, root, 7, 0.55)
        s.play('baixo', bass, b * 16 + 8, root, 3.5, 0.45)
        s.play('baixo', bass, b * 16 + 12, root + 7, 3.5, 0.42)
        # maqsum: dum tek . tek dum . tek .
        for i, hit, g in ((0, 'dum', 0.75), (2, 'tek', 0.42), (6, 'tek', 0.42), (8, 'dum', 0.62), (12, 'tek', 0.45), (14, 'tek_high', 0.2), (15, 'tek_high', 0.16)):
            s.add('percussao', b * 16 + i, dum() if hit == 'dum' else tek(640 if hit == 'tek_high' else 520), g, 0.15 if i % 4 else -0.1, name=hit)
        for i in range(16):
            s.add('percussao', b * 16 + i, shaker(), 0.1 if i % 2 else 0.05, -0.3, name='shaker')
        if b % 4 == 0:
            s.play('percussao', bell, b * 16, midi('d7'), 1, 0.07, 0.5)
    s.echo('melodia', 3, 0.3, 0.2)
    s.room('melodia', 1.2, 0.18)
    s.room('acompanhamento', 1.0, 0.12)
    s.room('percussao', 0.8, 0.1)
    return s.mixdown({'melodia': 1.0, 'acompanhamento': 0.85, 'baixo': 0.8, 'percussao': 1.15})


# ---------- Oceano: maré. Devagar, sinos com eco, uma voz por cima e ondas a passar. ----------

def ocean():
    s = Song(80, 16)
    bars = halves(['Dmaj7', 'Bm7', 'Gmaj7', 'A6', 'Dmaj7', 'Bm7', 'Gmaj7', 'A6',
                   'Em7', 'F#m7', 'Gmaj7', 'A', 'Em7', 'F#m7', 'Gmaj7/A', 'D'])
    tune = ['f#5:8 a5:8', 'd6:12 c#6:4', 'b5:8 g5:8', 'a5:12 -:4',
            'f#5:4 a5:4 d6:8', 'f#6:12 e6:4', 'd6:8 b5:8', 'c#6:12 -:4',
            'e6:6 d6:2 b5:8', 'c#6:6 b5:2 a5:8', 'b5:4 d6:4 g6:8', 'e6:12 -:4',
            'g5:4 b5:4 e6:8', 'a5:4 c#6:4 f#6:8', 'g6:4 f#6:4 e6:4 c#6:4', 'd6:12 -:4']
    for b, pair in enumerate(bars):
        s.line('melodia', whistle, b, tune[b], 0.42, legato=1.0)
        for h, name in enumerate(pair):
            at = b * 16 + h * 8
            c = chord(name, 4)
            for i, k in enumerate((0, 1, 2, 3) if h == 0 else ((4, 3, 2, 1) if pair[0] == pair[1] else (0, 1, 2, 3))):
                note = c[0] + 12 if k == 4 else c[k]
                s.play('acompanhamento', bell, at + i * 2, note + 12, 2, 0.2, 0.5 if i % 2 else -0.5)
            for k in chord(name, 3):
                s.play('acompanhamento', pad, at, k + (12 if k < midi('e3') else 0), 8, 0.12)
            s.play('baixo', deep, at, chord(name, 2)[0], 7.5, 0.55)
        if b % 2 == 0:
            s.add('percussao', b * 16 + 4, wash(32 * s.step), 0.3, -0.4 if b % 4 else 0.4)
        for i in (4, 12):
            s.add('percussao', b * 16 + i, shaker(), 0.07, 0.3, name='shaker')
    s.echo('melodia', 3, 0.45, 0.3)
    s.room('melodia', 2.4, 0.35)
    s.echo('acompanhamento', 3, 0.5, 0.4)
    s.room('acompanhamento', 2.2, 0.3)
    return s.mixdown({'melodia': 1.0, 'acompanhamento': 0.95, 'baixo': 0.7, 'percussao': 1.1})


# ---------- Floresta: trilho. Depressa e aos saltos, flauta, cordas beliscadas e madeiras. ----------

def florest():
    s = Song(126, 16)
    bars = halves(['G', 'G', 'C', 'D', 'G', 'Em', 'C/D', 'G', 'Em', 'Em', 'C', 'G', 'Am', 'C', 'D', 'D'])
    tune = ['g5:2 b5:2 d6:4 b5:2 d6:2 e6:4', 'd6:2 b5:2 g5:4 a5:2 b5:2 -:4', 'c6:2 e6:2 g6:4 e6:2 c6:2 e6:4', 'd6:2 e6:2 f#6:4 a5:4 -:4',
            'g5:2 b5:2 d6:4 b5:2 d6:2 g6:4', 'e6:2 d6:2 b5:4 g5:2 b5:2 e5:4', 'c6:2 e6:2 c6:2 g5:2 d6:2 f#6:2 d6:2 a5:2', 'g5:8 b5:2 d6:2 g6:4',
            'e6:4 b5:2 e6:2 g6:4 f#6:2 e6:2', 'b5:6 g5:2 e5:8', 'e6:4 c6:2 e6:2 g6:4 e6:2 c6:2', 'd6:6 b5:2 g5:8',
            'a5:2 c6:2 e6:4 c6:2 e6:2 a6:4', 'g6:2 e6:2 c6:4 e6:2 g6:2 e6:4', 'f#6:2 d6:2 a5:2 d6:2 f#6:2 a5:2 d6:2 f#6:2', 'a5:4 b5:4 c6:4 d6:2 f#6:2']
    for b, pair in enumerate(bars):
        s.line('melodia', flute, b, tune[b], 0.5, legato=0.8)
        if b >= 8:
            s.line('melodia', kalimba, b, tune[b], 0.14, -0.3)
        for h, name in enumerate(pair):
            at = b * 16 + h * 8
            c = chord(name, 4)
            for i in (2, 6):
                for n, k in enumerate(c[:3]):
                    s.play('acompanhamento', pizz, at + i, k, 2, 0.24, (-0.5, 0, 0.5)[n])
            root = chord(name, 2)[0]
            s.play('baixo', bass, at, root if h == 0 or pair[0] != pair[1] else root + 7, 2.6, 0.55)
            s.play('baixo', bass, at + 4, root + 12, 1.6, 0.4)
        for i, g in ((0, 0.7), (6, 0.3), (8, 0.6)):
            s.add('percussao', b * 16 + i, kick(), g, name='kick')
        for i in (4, 12):
            s.add('percussao', b * 16 + i, clap(), 0.3, 0.1, name='clap')
        for i, f in ((2, 900), (7, 1200), (10, 900), (15, 1200)):
            s.add('percussao', b * 16 + i, wood(f), 0.22, -0.4, name='wood' if f < 1000 else 'wood_high')
        for i in range(16):
            s.add('percussao', b * 16 + i, shaker(), (0.16, 0.05, 0.11, 0.05)[i % 4], 0.35, name='shaker')
    s.echo('melodia', 3, 0.3, 0.16)
    s.room('melodia', 1.1, 0.16)
    s.room('acompanhamento', 0.9, 0.14)
    return s.mixdown({'melodia': 1.0, 'acompanhamento': 0.9, 'baixo': 0.8, 'percussao': 0.95})


SONGS = {'menu': menu, 'desert': desert, 'ocean': ocean, 'florest': florest}


# ---------- A partitura: as mesmas notas em MIDI, para abrir e mexer num programa de música ----------

# Os instrumentos daqui nos nomes e números do padrão General MIDI, que qualquer programa conhece
VOICES = {'flute': ('flauta', 73), 'kalimba': ('kalimba', 108), 'bell': ('sinos', 10), 'reed': ('palheta', 111), 'whistle': ('assobio', 78),
          'pad': ('fundo', 89), 'bass': ('baixo', 33), 'deep': ('baixo', 32), 'pizz': ('cordas beliscadas', 45), 'oud': ('alaúde', 24)}
DRUMS = {'kick': 36, 'rim': 37, 'clap': 39, 'shaker': 70, 'wood': 77, 'wood_high': 76, 'dum': 64, 'tek': 63, 'tek_high': 62}


def number(v):
    """Um número no formato de tamanho variável do MIDI."""
    out = [v & 127]
    while v > 127:
        v >>= 7
        out.insert(0, v & 127 | 128)
    return bytes(out)


def score(song):
    tick = 120  # uma semicolcheia; a semínima são 480
    chunk = lambda kind, data: kind + len(data).to_bytes(4, 'big') + data
    text = lambda kind, s: b'\x00\xff' + bytes([kind]) + number(len(s.encode())) + s.encode()
    tempo = b'\x00\xff\x51\x03' + round(60000000 / song.bpm).to_bytes(3, 'big') + b'\x00\xff\x58\x04\x04\x02\x18\x08'
    tracks = [chunk(b'MTrk', tempo + b'\x00\xff\x2f\x00')]
    groups = {}
    for track, inst, at, note, steps, gain in song.notes:
        groups.setdefault((track, 'percussão' if inst in DRUMS else inst), []).append((at, note, steps, gain))
    channel = 0
    for (track, inst), notes in groups.items():
        drums = inst == 'percussão'
        if drums:
            ch, head = 9, text(3, 'percussão')
        else:
            ch = channel
            channel += 2 if channel == 8 else 1  # o canal 10 é o da percussão
            head = text(3, f'{track}: {VOICES[inst][0]}') + bytes([0, 0xc0 | ch, VOICES[inst][1]])
        events = []
        for at, note, steps, gain in notes:
            start = round(at * tick)
            events.append((start + max(30, round(steps * tick)), 0, bytes([0x80 | ch, note, 0])))
            events.append((start, 1, bytes([0x90 | ch, note, int(min(127, 40 + gain * 110))])))
        body, now = head, 0
        for when, _, data in sorted(events):
            body += number(when - now) + data
            now = when
        tracks.append(chunk(b'MTrk', body + b'\x00\xff\x2f\x00'))
    return chunk(b'MThd', (1).to_bytes(2, 'big') + len(tracks).to_bytes(2, 'big') + (480).to_bytes(2, 'big')) + b''.join(tracks)


def save(path, stereo):
    data = (np.clip(stereo.T, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(data.tobytes())


def build(stems_folder=None):
    for name, make in SONGS.items():
        total, stems, song = make()
        folder = ROOT / 'sounds' / f'snd_musica_{name}'
        folder.mkdir(parents=True, exist_ok=True)
        raw = folder / 'tmp.wav'
        save(raw, total)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-c:a', 'libvorbis', '-q:a', '6',
                        str(folder / f'snd_musica_{name}.ogg')], check=True)
        raw.unlink()
        if stems_folder:
            out = Path(stems_folder) / name
            out.mkdir(parents=True, exist_ok=True)
            save(out / f'{name}.wav', total)
            (out / f'{name}.mid').write_bytes(score(song))
            for part, x in stems.items():
                save(out / f'{name}-{part}.wav', x)
        rms = np.sqrt(np.mean(total ** 2))
        print(f'{name}: {total.shape[1] / SR:.1f} s, pico {np.max(np.abs(total)):.2f}, média {20 * np.log10(rms):.1f} dB')


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
