"""
hole.py - the Hole class: the center gap dug into the ground.

How a dulu "drops in":
  1. Near the hole the ground slopes, so a passing dulu is pulled
     gently towards the centre (HOLE_PULL).
  2. Rolling across the hole itself slows the dulu down (HOLE_LIP_DRAG).
  3. If the dulu's centre is over the hole AND it is moving slower than
     HOLE_CAPTURE_SPEED, it drops in. Fast shots roll straight over.
"""
import pygame

from dulu_game import colors, settings
from dulu_game.world.physics import slow_down


class Hole:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.radius = settings.HOLE_RADIUS

    def is_over(self, dulu):
        """True if the dulu's centre is above the hole."""
        return dulu.pos.distance_to(self.pos) < self.radius

    def apply_slope(self, dulu, dt):
        """Bend and slow a dulu that rolls close to / across the hole."""
        if dulu.in_hole or not dulu.is_moving():
            return
        offset = self.pos - dulu.pos
        distance = offset.length()
        if 0 < distance < settings.HOLE_PULL_RADIUS:
            dulu.vel += offset.normalize() * settings.HOLE_PULL * dt
        if distance < self.radius:
            slow_down(dulu, settings.HOLE_LIP_DRAG * dt)

    def try_capture(self, dulu):
        """
        Returns True the moment a dulu drops into the hole.
        A dulu that has just been flicked OUT of the hole cannot drop
        straight back in: it must leave the hole area first
        (dulu.can_drop becomes True again in update()).
        """
        if dulu.in_hole or not dulu.can_drop:
            return False
        if self.is_over(dulu) and dulu.vel.length() < settings.HOLE_CAPTURE_SPEED:
            dulu.stop()
            dulu.pos.update(self.pos)
            dulu.in_hole = True
            dulu.can_drop = False
            return True
        return False

    def update(self, dulu):
        """Once a dulu has fully left the hole, it may drop in again."""
        if dulu.in_hole and dulu.pos.distance_to(self.pos) > self.radius:
            dulu.in_hole = False
        if not dulu.can_drop and \
                dulu.pos.distance_to(self.pos) > self.radius + dulu.radius:
            dulu.can_drop = True

    def draw(self, surface):
        center = (int(self.pos.x), int(self.pos.y))
        pygame.draw.circle(surface, colors.HOLE_RIM, center, self.radius + 4)
        pygame.draw.circle(surface, colors.HOLE, center, self.radius)
        # darker inner circle gives a sense of depth
        pygame.draw.circle(surface, colors.HOLE_DEPTH, center, self.radius - 6)
