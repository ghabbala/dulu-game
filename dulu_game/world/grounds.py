"""
grounds.py - named playing grounds (Milestone 11).

Each ground is a different patch of earth to play Dulu on, with its own
feel: how fast seeds roll, how many dips and bumps there are, how soft the
dips are, and how it looks. "School compound" is the original, tuned ground
(it uses the plain values from settings.py), so balance tests still apply.

The start screen offers every ground plus "Surprise me", which picks one
at random for each match.
"""
import random

from dulu_game import colors, settings


class Ground:
    def __init__(self, name, blurb, friction=1.0, dips=None, bumps=None, radius_range=None,
                 dip_friction=1.0, dirt=colors.DIRT, speckle_dark=colors.DIRT_SPECKLE_DARK,
                 speckle_light=colors.DIRT_SPECKLE_LIGHT, rough=colors.ROUGH,
                 decoration=None):
        self.name = name
        self.blurb = blurb                     # one line shown on the start screen
        self.friction_scale = friction         # x GROUND_FRICTION
        self.dips = settings.DIPS_PER_MATCH if dips is None else dips
        self.bumps = settings.BUMPS_PER_MATCH if bumps is None else bumps
        self.radius_range = radius_range or settings.TERRAIN_RADIUS_RANGE
        self.dip_friction_scale = dip_friction  # x DIP_FRICTION
        self.dirt = dirt
        self.speckle_dark = speckle_dark
        self.speckle_light = speckle_light
        self.rough = rough
        self.decoration = decoration           # None, "cracks", "puddles" or "tufts"

    @property
    def friction(self):
        return settings.GROUND_FRICTION * self.friction_scale

    @property
    def dip_friction(self):
        return settings.DIP_FRICTION * self.dip_friction_scale


GROUNDS = [
    Ground("School compound", "Flat, even ground - the classic game"),
    Ground("Village path", "Bumpy and uneven - shots bend",
           dips=2, bumps=6, radius_range=(26, 38),
           dirt=(158, 112, 66), speckle_dark=(126, 86, 50), speckle_light=(184, 140, 94),
           decoration="tufts"),
    Ground("After the rain", "Muddy and slow - deep, soft dips",
           friction=1.3, dips=5, bumps=1, radius_range=(34, 48), dip_friction=1.4,
           dirt=(112, 78, 50), speckle_dark=(84, 58, 36), speckle_light=(134, 98, 66),
           rough=(96, 92, 56), decoration="puddles"),
    Ground("Dry season", "Hard and fast - seeds roll far",
           friction=0.78, dips=1, bumps=3, radius_range=(28, 40),
           dirt=(184, 146, 102), speckle_dark=(156, 120, 82), speckle_light=(206, 172, 128),
           rough=(150, 128, 84), decoration="cracks"),
]
SURPRISE = "Surprise me"
GROUND_CHOICES = [g.name for g in GROUNDS] + [SURPRISE]


def ground_named(name, rng=None):
    """The Ground with this name; SURPRISE picks one at random."""
    if name == SURPRISE:
        return (rng or random).choice(GROUNDS)
    return next(g for g in GROUNDS if g.name == name)
