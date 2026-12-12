"""
sound.py - Dulu's sound effects, generated in code (Milestone 9).

No sound files are used: each effect is built from simple sine waves and
noise when the game starts, so there are no third-party assets to credit.
If the computer has no audio device the game still runs, silently.
"""
import array
import math
import random

import pygame

RATE = 22050                       # samples per second


def _envelope(n, attack=0.004, decay=8.0):
    """Quick fade-in, then exponential fade-out (values 0..1)."""
    a = max(1, int(attack * RATE))
    return [min(1.0, i / a) * math.exp(-decay * i / RATE) for i in range(n)]


def _tone(freq, dur, decay=8.0, freq_end=None, noise=0.0, seed=1):
    """A sine tone that can slide in pitch, mixed with a little noise."""
    rng = random.Random(seed)
    n = int(dur * RATE)
    env = _envelope(n, decay=decay)
    out, phase = [], 0.0
    for i in range(n):
        f = freq if freq_end is None else freq + (freq_end - freq) * i / n
        phase += 2 * math.pi * f / RATE
        s = (1 - noise) * math.sin(phase) + noise * rng.uniform(-1, 1)
        out.append(s * env[i])
    return out


def _mix(*parts):
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def _then(*parts, gap=0.0):
    out = []
    for p in parts:
        out += p + [0.0] * int(gap * RATE)
    return out


class Sounds:
    """Holds the effects; play(name, volume) does nothing if audio is off."""

    def __init__(self):
        self.enabled = False
        self.muted = False
        self.effects = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(RATE, -16, 1, 512)
            self.channels = pygame.mixer.get_init()[2]
            self._build()
            self.enabled = True
        except (pygame.error, TypeError):
            self.enabled = False            # no audio device: play silently

    def _sound(self, samples, volume=0.6):
        data = array.array("h")
        for s in samples:
            v = int(max(-1.0, min(1.0, s * volume)) * 32767)
            data.extend([v] * self.channels)   # mono, or copied to each channel
        return pygame.mixer.Sound(buffer=data.tobytes())

    def _build(self):
        e = self.effects
        # flick: a short swish of filtered noise
        e["flick"] = self._sound(_tone(900, 0.12, decay=30, freq_end=500, noise=0.85, seed=2), 0.35)
        # two hard seeds knocking together: a bright 'tock'
        e["hit"] = self._sound(_mix(_tone(1900, 0.09, decay=55), _tone(2900, 0.05, decay=80, noise=0.3)), 0.7)
        # dropping into the gap: a low hollow thunk and a small rattle
        e["gap"] = self._sound(_then(_tone(190, 0.16, decay=22, freq_end=120),
                                     _tone(700, 0.05, decay=60, noise=0.5, seed=3)), 0.8)
        # a thrown seed landing on bare earth
        e["land"] = self._sound(_tone(110, 0.12, decay=35, noise=0.4, seed=4), 0.8)
        # out of bounds: a falling buzz
        e["out"] = self._sound(_tone(330, 0.45, decay=5, freq_end=140, noise=0.1, seed=5), 0.45)
        # win: a short rising jingle
        e["win"] = self._sound(_then(*[_tone(f, 0.16, decay=9) for f in (523, 659, 784)],
                                     _tone(1047, 0.45, decay=5), gap=0.02), 0.45)
        # menu clicks and placing a dulu
        e["tick"] = self._sound(_tone(1400, 0.04, decay=90), 0.35)

    def play(self, name, volume=1.0):
        if self.enabled and not self.muted and name in self.effects:
            sound = self.effects[name]
            sound.set_volume(max(0.05, min(1.0, volume)))
            sound.play()

    def toggle_mute(self):
        self.muted = not self.muted
        return self.muted
