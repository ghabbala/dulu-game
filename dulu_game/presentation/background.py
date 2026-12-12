"""
background.py - paints the ground the match is played on (no image files).

make_ground() paints a ground type once (dirt, grass, the rough strip
along the line, and the ground's own touches such as cracks or grass
tufts). draw_field() adds this match's dips and bumps on top.
"""
import random

import pygame

from dulu_game import colors, settings
from dulu_game.world.terrain import Dip

_ground_cache = {}           # ground name -> painted ground (painting is slow)


def draw_field(play_rect, ground, terrain):
    """The picture of this match's field: the ground plus its dips and bumps."""
    if ground.name not in _ground_cache:
        _ground_cache[ground.name] = make_ground(play_rect, ground)
    field = _ground_cache[ground.name].copy()
    for feature in terrain:
        feature.draw(field)
        if ground.decoration == "puddles" and isinstance(feature, Dip):
            _draw_puddle(field, feature)
    return field


def make_ground(play_rect, ground):
    """
    Rough, grassy ground outside, dirt in the ground's colours inside the
    play area, and the ground's own touches (cracks, grass tufts).
    """
    surface = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    rng = random.Random(7)   # fixed seed: the same-looking ground every time
    _paint_outside(surface, rng)
    pygame.draw.rect(surface, ground.dirt, play_rect)
    _speckle(surface, play_rect, rng, (ground.speckle_dark, ground.speckle_light))
    if ground.decoration == "cracks":
        _paint_cracks(surface, play_rect, rng, ground.speckle_dark)
    elif ground.decoration == "tufts":
        _paint_tufts(surface, play_rect, rng)
    _paint_rough_strip(surface, play_rect, rng, ground.rough)
    return surface


def _random_point(rect, rng):
    return rng.randrange(rect.left, rect.right), rng.randrange(rect.top, rect.bottom)


def _paint_outside(surface, rng):
    """Rough, grassy ground all around (the play area is painted over it)."""
    surface.fill(colors.OUTSIDE)
    for _ in range(1800):
        x, y = rng.randrange(settings.SCREEN_WIDTH), rng.randrange(settings.SCREEN_HEIGHT)
        pygame.draw.circle(surface, rng.choice([colors.OUTSIDE_SPECKLE, colors.BG]),
                           (x, y), rng.choice([1, 2, 2, 3]))


def _speckle(surface, play_rect, rng, shades):
    """Small light and dark grains in the dirt."""
    for _ in range(2200):
        x, y = _random_point(play_rect, rng)
        pygame.draw.circle(surface, rng.choice(shades), (x, y), rng.choice([1, 1, 2]))


def _paint_cracks(surface, play_rect, rng, color):
    """Dry season: thin, wandering cracks in sun-baked earth."""
    for _ in range(26):
        p = pygame.Vector2(rng.uniform(play_rect.left + 20, play_rect.right - 20),
                           rng.uniform(play_rect.top + 20, play_rect.bottom - 20))
        heading = rng.uniform(0, 360)
        for _segment in range(rng.randint(3, 6)):
            q = p + pygame.Vector2(rng.uniform(6, 14), 0).rotate(heading)
            if not play_rect.collidepoint(q):
                break
            pygame.draw.line(surface, color, p, q, 1)
            p, heading = q, heading + rng.uniform(-50, 50)


def _paint_tufts(surface, play_rect, rng):
    """Village path: little tufts of grass growing in the dirt."""
    for _ in range(140):
        x, y = _random_point(play_rect, rng)
        for dx in (-2, 0, 2):
            pygame.draw.line(surface, colors.OUTSIDE_SPECKLE, (x, y),
                             (x + dx, y - rng.choice([3, 4, 5])), 1)


def _paint_rough_strip(surface, play_rect, rng, color):
    """The worn, grassy strip just inside the line (Milestone 7c)."""
    w = settings.EDGE_ROUGH_WIDTH
    if w <= 0:
        return
    inner = play_rect.inflate(-2 * w, -2 * w)
    strip = pygame.Surface(play_rect.size, pygame.SRCALPHA)
    strip.fill((*color, 150))
    strip.fill((0, 0, 0, 0), inner.move(-play_rect.left, -play_rect.top))
    surface.blit(strip, play_rect.topleft)
    for _ in range(900):
        x, y = _random_point(play_rect, rng)
        if not inner.collidepoint(x, y):
            pygame.draw.line(surface, colors.OUTSIDE_SPECKLE, (x, y),
                             (x + rng.choice([-1, 0, 1]), y - rng.choice([2, 3])), 1)


def _draw_puddle(surface, dip):
    """After the rain: muddy water standing in the bottom of a dip."""
    r = int(dip.radius * 0.55)
    water = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    pygame.draw.ellipse(water, (*colors.PUDDLE, 120), water.get_rect())
    pygame.draw.arc(water, (*colors.PUDDLE_SHINE, 170),
                    water.get_rect().inflate(-r // 2, -r // 2), 0.6, 1.9, 2)
    surface.blit(water, water.get_rect(center=dip.pos))
