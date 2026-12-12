"""
effects.py - visual feedback that is not part of the game rules:
floating messages, dust and chips, ripples in the gap and confetti.

Effects use their OWN random numbers (Effects.rng), so they can never
change how a shot plays out.
"""
import math
import random

import pygame


class Popup:
    """Floating text that rises and fades, e.g. '+1  In the gap!'."""

    def __init__(self, text, pos, font, color, lifetime=1.6, delay=0.0):
        self.text = text
        self.image = font.render(text, True, color)
        self.pos = pygame.Vector2(pos)
        self.age = -delay            # negative age = waiting to appear
        self.lifetime = lifetime

    def update(self, dt):
        self.age += dt
        if self.age > 0:
            self.pos.y -= 30 * dt    # drift upwards

    def alive(self):
        return self.age < self.lifetime

    def draw(self, surface):
        if self.age < 0:
            return
        self.image.set_alpha(int(255 * (1 - self.age / self.lifetime)))
        surface.blit(self.image, self.image.get_rect(center=self.pos))


class Particle:
    """A speck of dust, a chip of seed shell or a piece of confetti."""

    def __init__(self, pos, vel, color, size, life, gravity=0.0, drag=3.0):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.color = color
        self.size = size
        self.life = self.max_life = life
        self.gravity = gravity
        self.drag = drag

    def update(self, dt):
        self.life -= dt
        self.vel *= max(0.0, 1 - self.drag * dt)
        self.vel.y += self.gravity * dt
        self.pos += self.vel * dt

    def alive(self):
        return self.life > 0

    def draw(self, layer):
        fade = max(0.0, self.life / self.max_life)
        pygame.draw.circle(layer, (*self.color, int(220 * fade)), self.pos,
                           max(1, self.size * (0.5 + 0.5 * fade)))


class Ripple:
    """An expanding, fading ring (a seed dropping into the gap)."""

    def __init__(self, pos, color, radius=14, grow=70, life=0.5):
        self.pos, self.color = pygame.Vector2(pos), color
        self.radius, self.grow = radius, grow
        self.life = self.max_life = life

    def update(self, dt):
        self.life -= dt
        self.radius += self.grow * dt

    def alive(self):
        return self.life > 0

    def draw(self, layer):
        fade = max(0.0, self.life / self.max_life)
        pygame.draw.circle(layer, (*self.color, int(200 * fade)), self.pos, int(self.radius), 2)


class Effects:
    """All the moving bits of decoration, drawn on one transparent layer."""

    def __init__(self, size):
        self.items = []
        self.rng = random.Random()
        self.layer = pygame.Surface(size, pygame.SRCALPHA)
        self.shake_time = 0.0
        self.shake_size = 0.0

    def burst(self, pos, color, count=10, speed=120, size=2.5, life=0.5, gravity=0.0):
        for _ in range(count):
            a = self.rng.uniform(0, 2 * math.pi)
            s = self.rng.uniform(0.3, 1.0) * speed
            self.items.append(Particle(pos, (math.cos(a) * s, math.sin(a) * s), color,
                                       self.rng.uniform(0.6, 1.0) * size,
                                       self.rng.uniform(0.6, 1.0) * life, gravity))

    def ripple(self, pos, color):
        self.items.append(Ripple(pos, color))

    def confetti(self, width, colors, count=140):
        for _ in range(count):
            x = self.rng.uniform(0, width)
            vel = (self.rng.uniform(-40, 40), self.rng.uniform(40, 160))
            self.items.append(Particle((x, self.rng.uniform(-200, 0)), vel,
                                       self.rng.choice(colors), self.rng.uniform(3, 5.5),
                                       self.rng.uniform(2.5, 4.0), gravity=60, drag=0.3))

    def shake(self, size, time=0.18):
        self.shake_size = max(self.shake_size, size)
        self.shake_time = max(self.shake_time, time)

    def offset(self):
        """Screen-shake offset for this frame (0, 0 when calm)."""
        if self.shake_time <= 0:
            return (0, 0)
        s = self.shake_size * self.shake_time / 0.18
        return (self.rng.uniform(-s, s), self.rng.uniform(-s, s))

    def update(self, dt):
        for item in self.items:
            item.update(dt)
        self.items = [i for i in self.items if i.alive()]
        self.shake_time = max(0.0, self.shake_time - dt)
        if self.shake_time == 0:
            self.shake_size = 0.0

    def clear(self):
        self.items = []
        self.shake_time = 0.0

    def draw(self, surface):
        if not self.items:
            return
        self.layer.fill((0, 0, 0, 0))
        for item in self.items:
            item.draw(self.layer)
        surface.blit(self.layer, (0, 0))
