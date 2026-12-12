"""
dulu.py - the Dulu class: one seed that can be flicked (rolls along the
ground) or thrown (flies through the air, lands, then rolls a little).
"""
import math
import random

import pygame

from dulu_game import colors, settings
from dulu_game.resources import resource_path

_image_cache = {}


def seed_image(path, diameter, shade=1.0):
    """
    The candlenut photo for a seed, scaled to 'diameter' pixels and
    optionally darkened (shade < 1). Returns None if the file is missing,
    so the caller can fall back to a drawn seed.
    """
    key = (path, diameter, shade)
    if key not in _image_cache:
        try:
            img = pygame.image.load(resource_path(path))
            if pygame.display.get_surface() is not None:
                img = img.convert_alpha()
            img = pygame.transform.smoothscale(img, (diameter, diameter))
            if shade < 1.0:
                v = int(255 * shade)
                img.fill((v, v, v, 255), special_flags=pygame.BLEND_RGBA_MULT)
            _image_cache[key] = img
        except (pygame.error, FileNotFoundError, OSError):
            _image_cache[key] = None
    return _image_cache[key]


def wobble_for(power):
    """
    Power costs accuracy: the standard deviation (in degrees) of the
    random aim error for a flick of this power (0..1). It grows with
    power squared, so gentle shots are almost exact and full-power
    shots are a gamble.
    """
    return settings.AIM_WOBBLE * power ** 2


def random_aim_error(sigma):
    """A random turn of the aim (degrees), never more than 2.5 sigma."""
    if not sigma:
        return 0
    return max(-2.5 * sigma, min(2.5 * sigma, random.gauss(0, sigma)))


class Dulu:
    def __init__(self, x, y, color, name="", image=None, ring=None):
        self.pos = pygame.Vector2(x, y)     # centre of the seed
        self.vel = pygame.Vector2(0, 0)     # pixels per second
        self.radius = settings.DULU_RADIUS
        self.color = color
        self.name = name                    # "P1" / "P2" / "CPU" label
        self.friction = settings.GROUND_FRICTION   # rolling friction of this match's ground
        # rules state
        self.in_hole = False                # resting inside the center gap
        self.can_drop = True                # False just after leaving the hole
        self.flight = None                  # details of a throw in progress, or None
        # drawing state (never affects play)
        self.flash = 0.0                    # seconds of white "just hit" ring
        self.hidden = False                 # resting deep in a dip
        self.height = 0.0                   # height above the ground while thrown
        self.image = image if settings.USE_PHOTO_SEEDS else None   # photo file
        self.ring = ring or color           # player colour ring around a photo seed
        self.spin = 0.0                     # degrees: the photo turns as the seed rolls
        self.trail = []                     # recent positions, for the fading speed trail

    # --- Queries ---------------------------------------------------------
    def is_moving(self):
        return self.vel.length() > 0

    def contains_point(self, point):
        """True if a mouse point is on (or very near) this dulu."""
        return self.pos.distance_to(point) <= self.radius + 6

    def is_out(self, play_rect):
        """Out of bounds = the centre of the dulu is outside the play area."""
        return not play_rect.collidepoint(self.pos)

    def stop(self):
        self.vel.update(0, 0)

    # --- Flick -------------------------------------------------------------
    def flick(self, drag_vector):
        """
        Launch the dulu. drag_vector = mouse position - dulu position.
        We fire in the OPPOSITE direction to the drag (like a catapult),
        and the drag length (capped at MAX_DRAG) sets the power.
        """
        length = min(drag_vector.length(), settings.MAX_DRAG)
        if length < 5:              # tiny drag = accidental click, ignore
            return
        power = length / settings.MAX_DRAG   # 0.0 .. 1.0
        direction = -drag_vector.normalize()
        # a hard flick is less steady: turn the aim by a small random angle
        error = random_aim_error(wobble_for(power))
        self.vel = direction.rotate(error) * power * settings.MAX_FLICK_SPEED

    # --- Opening throw ----------------------------------------------------
    def throw(self, drag_vector, bounds):
        """
        Opening throw (Milestone 8). Same drag-and-release control as a
        flick, but the dulu flies through the air for THROW_AIR_SHARE of
        the distance (ignoring dips and bumps), then lands and rolls the
        rest. Throwing is less precise than flicking: both the direction
        and the distance wobble, more so for hard throws.
        Returns True if a throw was made.
        """
        length = min(drag_vector.length(), settings.MAX_DRAG)
        if length < 5:
            return False
        power = length / settings.MAX_DRAG
        direction = -drag_vector.normalize()
        direction = direction.rotate(random_aim_error(settings.THROW_WOBBLE * power ** 2))
        reach = power * settings.THROW_MAX_REACH
        reach *= max(0.5, 1 + random.gauss(0, settings.THROW_DIST_WOBBLE * power))

        air = reach * settings.THROW_AIR_SHARE
        end = self.pos + direction * air
        left, top, width, height = bounds          # never land off screen
        end.x = min(max(end.x, left + self.radius), left + width - self.radius)
        end.y = min(max(end.y, top + self.radius), top + height - self.radius)
        roll = reach - air
        # on landing the seed bounces off the uneven ground at a random
        # angle (never backwards), then rolls 'roll' pixels on flat ground
        bounce = max(-90, min(90, random.gauss(0, settings.THROW_BOUNCE)))
        self.flight = {
            "start": pygame.Vector2(self.pos), "end": end, "time": 0.0,
            "duration": 0.45 + 0.5 * power, "peak": settings.THROW_HEIGHT * power,
            "roll_velocity": direction.rotate(bounce) * math.sqrt(2 * self.friction * roll),
        }
        self.stop()
        return True

    def update_flight(self, dt):
        """Move along the throw. Returns True on the frame the dulu lands."""
        f = self.flight
        f["time"] = min(f["time"] + dt, f["duration"])
        u = f["time"] / f["duration"]                   # 0 .. 1
        self.pos = f["start"].lerp(f["end"], u)
        self.spin -= 400 * dt                           # tumbling in the air
        self.height = math.sin(math.pi * u) * f["peak"]
        if u >= 1:
            self.height = 0.0
            self.vel = pygame.Vector2(f["roll_velocity"])
            self.flight = None
            return True
        return False

    # --- Rolling ------------------------------------------------------------
    def update(self, dt, bounds):
        """Move, apply friction, and stop at the edge of the window (bounds)."""
        if not self.is_moving():
            return

        self.pos += self.vel * dt
        # turn the picture as the seed rolls (distance / radius, in degrees)
        direction = -1 if self.vel.x >= 0 else 1
        self.spin += direction * math.degrees(self.vel.length() * dt / self.radius) * 0.5

        # Rolling friction: reduce speed by a fixed amount each second.
        new_speed = self.vel.length() - self.friction * dt
        if new_speed < settings.STOP_SPEED:
            self.stop()
        else:
            self.vel.scale_to_length(new_speed)

        # The window edge is the bush around the playground: a dulu that
        # reaches it stops dead there (it is already far out of bounds).
        left, top, width, height = bounds
        x = min(max(self.pos.x, left + self.radius), left + width - self.radius)
        y = min(max(self.pos.y, top + self.radius), top + height - self.radius)
        if (x, y) != (self.pos.x, self.pos.y):
            self.pos.update(x, y)
            self.stop()

    # --- Drawing --------------------------------------------------------------
    def draw(self, surface):
        """Draw the seed: from its photo, or as a drawn seed if the photo is missing."""
        center = (int(self.pos.x), int(self.pos.y))
        photo = self.image and seed_image(self.image, self.radius * 2)
        if self.height > 0:
            self._draw_air_shadow(surface, center)
            lifted = (center[0], int(center[1] - self.height))
            scale = 1 + self.height / 150             # nearer the eye = bigger
            if photo:
                self._blit_photo(surface, lifted, scale=scale)
            else:
                self._draw_plain_seed(surface, lifted, int(self.radius * scale), self.color)
        elif self.in_hole:
            # sunk in the gap: smaller and darker, no shadow
            if photo:
                self._blit_photo(surface, center, shade=0.55, scale=(self.radius - 3) / self.radius)
                pygame.draw.circle(surface, self.ring, center, self.radius - 2, 1)
            else:
                self._draw_plain_seed(surface, center, self.radius - 3, self._darker(0.6),
                                      highlight=False)
        elif self.hidden:
            # partly hidden in a dip: darker and without a shadow
            if photo:
                self._blit_photo(surface, center, shade=0.7)
                pygame.draw.circle(surface, self.ring, center, self.radius + 1, 2)
            else:
                self._draw_plain_seed(surface, center, self.radius, self._darker(0.7),
                                      highlight=False)
            self._draw_flash(surface, center, photo)
        else:
            # resting or rolling: small shadow so it looks like it sits on the ground
            pygame.draw.circle(surface, colors.DULU_SHADOW, (center[0] + 3, center[1] + 3),
                               self.radius)
            if photo:
                self._blit_photo(surface, center)
                # coloured ring: real candlenuts all look alike, so show whose seed it is
                pygame.draw.circle(surface, self.ring, center, self.radius + 1, 2)
            else:
                self._draw_plain_seed(surface, center, self.radius, self.color)
            self._draw_flash(surface, center, photo)

    def draw_label(self, surface, font):
        label = font.render(self.name, True, colors.TEXT)
        surface.blit(label, label.get_rect(center=(self.pos.x, self.pos.y + 24)))

    def _darker(self, k):
        return tuple(int(c * k) for c in self.color)

    def _blit_photo(self, surface, center, shade=1.0, scale=1.0):
        img = seed_image(self.image, self.radius * 2, shade)
        img = pygame.transform.rotozoom(img, self.spin, scale)
        surface.blit(img, img.get_rect(center=center))

    def _draw_plain_seed(self, surface, center, r, color, highlight=True):
        """The original drawn seed (used if the photo is missing)."""
        pygame.draw.circle(surface, color, center, r)
        pygame.draw.circle(surface, colors.DULU_OUTLINE, center, r, 2)
        if highlight:                             # shine to make it look round
            pygame.draw.circle(surface, colors.DULU_HIGHLIGHT, (center[0] - 4, center[1] - 4), 3)

    def _draw_air_shadow(self, surface, center):
        """Shadow left on the ground under a thrown seed."""
        size = self.radius * 2
        shadow = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(shadow, colors.AIR_SHADOW, (self.radius, self.radius), self.radius - 2)
        surface.blit(shadow, shadow.get_rect(center=center))

    def _draw_flash(self, surface, center, photo):
        """White ring that grows and fades just after the seed was hit."""
        if self.flash > 0 and (photo or not self.hidden):
            ring = int(self.radius + 4 + (0.3 - self.flash) * 30)
            pygame.draw.circle(surface, colors.HIT_FLASH, center, ring, 2)
