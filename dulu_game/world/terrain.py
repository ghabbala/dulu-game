"""
terrain.py - dips (small potholes) and bumps (raised places).

The game is seen from above, so height is faked with forces:
  * Dip:  the ground slopes DOWN towards the centre. A rolling dulu is
          pulled towards the centre and slowed by extra friction.
          Slow dulus get trapped; fast ones roll through on a curve.
          A dulu resting deep in a dip is partly HIDDEN: a fast shot
          rolls over the top of it, so to hit it you must roll into
          the same dip.
  * Bump: the ground slopes UP towards the centre. A rolling dulu is
          pushed away from the centre. Slow shots bend around or stop;
          fast shots climb over. A dulu behind a bump is sheltered.
Forces only act on MOVING dulus: once a dulu stops, it stays put
(like a real seed held by friction), which also guarantees that every
flick ends.

make_terrain() scatters a new random patch of ground for each match.
apply_rough_edge() slows dulus rolling through the rough strip along the
line and on the rough ground outside it (Milestone 7c).
"""
import random

import pygame

from dulu_game import colors, settings
from dulu_game.world.physics import slow_down


class Feature:
    """Shared code for dips and bumps: a circular patch of sloped ground."""

    def __init__(self, x, y, radius, color=colors.DIRT):
        self.pos = pygame.Vector2(x, y)
        self.radius = radius
        self.color = color                  # the ground's dirt colour (drawing)

    def contains(self, point):
        return self.pos.distance_to(point) < self.radius

    def slope(self, dulu):
        """
        Unit vector pointing DOWNHILL for this dulu, scaled down in the
        small flat 'core' at the very centre so the dulu can settle there.
        Returns None if the dulu is not on this feature.
        """
        offset = self.pos - dulu.pos            # towards the centre
        distance = offset.length()
        if distance >= self.radius or distance == 0:
            return None
        strength = min(1.0, distance / settings.TERRAIN_CORE)
        return offset.normalize() * strength


class Dip(Feature):
    kind = "dip"

    def __init__(self, x, y, radius, color=colors.DIRT, friction=None):
        super().__init__(x, y, radius, color)
        # how soft the bottom is; muddy grounds have softer dips
        self.friction = settings.DIP_FRICTION if friction is None else friction

    def apply(self, dulu, dt):
        if not dulu.is_moving():
            return
        downhill = self.slope(dulu)
        if downhill is None:
            return
        dulu.vel += downhill * settings.DIP_PULL * dt    # roll towards the centre
        slow_down(dulu, self.friction * dt)              # soft ground slows it

    def hides(self, dulu):
        """A resting dulu deep in the dip is partly hidden."""
        return (not dulu.is_moving() and
                self.pos.distance_to(dulu.pos) < self.radius * settings.DIP_HIDE_FRACTION)

    def draw(self, surface):
        # darker towards the centre = deeper
        for i in range(8, 0, -1):
            r = int(self.radius * i / 8)
            shade = 1 - 0.07 * (8 - i)
            color = tuple(int(c * shade) for c in self.color)
            pygame.draw.circle(surface, color, self.pos, r)


class Bump(Feature):
    kind = "bump"

    def apply(self, dulu, dt):
        if not dulu.is_moving():
            return
        downhill = self.slope(dulu)
        if downhill is None:
            return
        dulu.vel -= downhill * settings.BUMP_PUSH * dt   # pushed away from the top

    def draw(self, surface):
        # small shadow to the lower right, lighter towards the top
        shadow = pygame.Surface((self.radius * 2 + 12, self.radius * 2 + 12), pygame.SRCALPHA)
        pygame.draw.circle(shadow, (40, 25, 10, 70),
                           (self.radius + 10, self.radius + 10), self.radius)
        surface.blit(shadow, (self.pos.x - self.radius - 2, self.pos.y - self.radius - 2))
        for i in range(8, 0, -1):
            r = int(self.radius * i / 8)
            shade = 1 + 0.035 * (8 - i)
            color = tuple(min(255, int(c * shade)) for c in self.color)
            pygame.draw.circle(surface, color, self.pos - (i * 0.4, i * 0.4), r)


def make_terrain(play_rect, keep_clear, rng=None, ground=None):
    """
    Scatter dips and bumps at random inside the play area.
    keep_clear = list of (point, radius) that no feature may cover
    (the hole and the starting spots).
    ground = a grounds.Ground (how many features, how big, how soft);
    None = the plain values from settings.py.
    """
    rng = rng or random.Random()
    if ground is None:
        dips, bumps = settings.DIPS_PER_MATCH, settings.BUMPS_PER_MATCH
        radius_range, color, dip_friction = (settings.TERRAIN_RADIUS_RANGE, colors.DIRT,
                                              settings.DIP_FRICTION)
    else:
        dips, bumps = ground.dips, ground.bumps
        radius_range, color, dip_friction = ground.radius_range, ground.dirt, ground.dip_friction

    def is_clear(p, r):
        gap = settings.TERRAIN_CLEARANCE
        return (all(p.distance_to(q) >= r + qr + gap for q, qr in keep_clear) and
                all(p.distance_to(f.pos) >= r + f.radius + gap for f in features))

    features = []
    for kind in [Dip] * dips + [Bump] * bumps:
        for _attempt in range(200):         # give up on a feature that will not fit
            r = rng.randint(*radius_range)
            x = rng.uniform(play_rect.left + r + 10, play_rect.right - r - 10)
            y = rng.uniform(play_rect.top + r + 10, play_rect.bottom - r - 10)
            if is_clear(pygame.Vector2(x, y), r):
                features.append(Dip(x, y, r, color, dip_friction) if kind is Dip
                                else Bump(x, y, r, color))
                break
    return features


def in_rough(point, play_rect):
    """True on the rough strip inside the line, or anywhere outside it."""
    w = settings.EDGE_ROUGH_WIDTH
    if w <= 0:
        return False
    return not play_rect.inflate(-2 * w, -2 * w).collidepoint(point)


def apply_rough_edge(dulu, play_rect, dt):
    """Extra friction for a dulu rolling through rough ground."""
    if dulu.is_moving() and in_rough(dulu.pos, play_rect):
        slow_down(dulu, settings.EDGE_ROUGH_FRICTION * dt)
