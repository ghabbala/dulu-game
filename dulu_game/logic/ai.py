"""
ai.py - a simple computer opponent ("CPU").

It plays the way a person thinks about a shot, without looking ahead:
  1. Pick a goal:  the gap (to score, or to get in the first time) or the
     other dulu (to score a hit and reopen the gap).
  2. Work out the power: on flat ground a dulu rolling at speed v stops
     after v^2 / (2 x friction), so the speed needed to arrive somewhere
     at a chosen speed is  v0 = sqrt(v_arrive^2 + 2 x friction x distance).
  3. Stay safe: if a miss would roll its own dulu out of the play area,
     use less power.
  4. Make human-sized mistakes in aim and power (CPU_AIM_ERROR,
     CPU_POWER_ERROR, scaled by the chosen level in CPU_LEVELS), on top of
     the game's normal power wobble, so it can be beaten.
It ignores dips, bumps and the rough edge when planning, which is another
reason it sometimes misses.
"""
import math
import random

import pygame

from dulu_game import settings
from dulu_game.world.terrain import Dip


def level_names():
    """The difficulty levels, easiest first, as named in settings.CPU_LEVELS."""
    return [name for name, _, _ in settings.CPU_LEVELS]


class ComputerPlayer:
    def __init__(self, rng=None, level=settings.CPU_DEFAULT_LEVEL):
        self.rng = rng or random.Random()     # its own dice: never affects the game's
        self.level = level                    # "Easy", "Normal" or "Hard"

    def _level_multipliers(self):
        """(aim, power) multipliers of this level's mistakes."""
        return next((aim, power) for name, aim, power in settings.CPU_LEVELS
                    if name == self.level)

    @property
    def aim_error(self):
        """Std. dev. of its aim mistakes (degrees) at this level."""
        return settings.CPU_AIM_ERROR * self._level_multipliers()[0]

    @property
    def power_error(self):
        """Std. dev. of its power mistakes (fraction of power) at this level."""
        return settings.CPU_POWER_ERROR * self._level_multipliers()[1]

    # --- helpers --------------------------------------------------------
    def _drag(self, direction, speed, max_speed):
        """Turn an aim direction and a launch speed into a mouse drag."""
        direction = direction.rotate(self.rng.gauss(0, self.aim_error))
        speed *= max(0.5, 1 + self.rng.gauss(0, self.power_error))
        power = max(0.08, min(1.0, speed / max_speed))
        return -direction * settings.MAX_DRAG * power

    @staticmethod
    def _launch_speed(distance, arrive_speed, friction):
        """Speed needed to roll 'distance' px and still be doing 'arrive_speed'."""
        return math.sqrt(arrive_speed ** 2 + 2 * friction * max(0.0, distance))

    @staticmethod
    def _room_to_edge(game, start, direction):
        """How far the dulu can roll in this direction before the rough edge."""
        inner = game.play_rect.inflate(-2 * (settings.EDGE_ROUGH_WIDTH + 10),
                                       -2 * (settings.EDGE_ROUGH_WIDTH + 10))
        step, dist = 6, 0
        p = pygame.Vector2(start)
        while inner.collidepoint(p) and dist < 2000:
            p += direction * step
            dist += step
        return dist

    # --- decisions --------------------------------------------------------
    def plan_throw(self, game):
        """Opening throw: straight at the gap, judged by eye."""
        d = game.player.dulu
        offset = game.hole.pos - d.pos
        power = offset.length() / settings.THROW_MAX_REACH * max(0.6, 1 + self.rng.gauss(0, 0.1))
        aim = offset.normalize().rotate(self.rng.gauss(0, self.aim_error))
        return -aim * settings.MAX_DRAG * max(0.1, min(1.0, power))

    def choose_goal(self, game):
        """'gap' or 'hit' - the same choice a player makes each turn."""
        me, opp = game.player, game.opponent
        if not me.has_entered_gap:
            return "gap"
        if not me.can_score_hole or opp.dulu.in_hole:
            return "hit"
        # both would score: go for whichever is closer (easier)
        to_gap = me.dulu.pos.distance_to(game.hole.pos)
        to_opp = me.dulu.pos.distance_to(opp.dulu.pos)
        return "gap" if to_gap <= to_opp * 1.2 else "hit"

    def plan_flick(self, game):
        me, opp = game.player.dulu, game.opponent.dulu
        goal = self.choose_goal(game)
        if goal == "gap" and me.pos.distance_to(game.hole.pos) > 1:
            target = game.hole.pos
            distance = me.pos.distance_to(target)
            speed = self._launch_speed(distance, 70, me.friction)   # arrive slowly: drop in
        else:
            target = opp.pos
            distance = me.pos.distance_to(target) - me.radius - opp.radius
            if game.hiding_dip(opp) is not None:
                arrive = 150                                    # roll gently into the dip
            elif game.near_edge(opp) and game.player.has_entered_gap:
                arrive = 480                                    # try for a knock-out
            else:
                arrive = 260
            speed = self._launch_speed(distance, arrive, me.friction)
        direction = (target - me.pos)
        direction = direction.normalize() if direction.length() > 0 else pygame.Vector2(1, 0)
        # stay safe: if it misses, it should stop before the rough edge
        room = self._room_to_edge(game, me.pos, direction)
        speed = min(speed, math.sqrt(2 * me.friction * room))
        return self._drag(direction, speed, settings.MAX_FLICK_SPEED)

    def plan_placement(self, game):
        """Where to put its dulu (palm rule, or out of the gap): far from the
        other dulu, away from the edge, ideally hidden in a dip."""
        opp = next(p.dulu for p in game.players if p is not game.placer)
        r = game.play_rect
        best = []
        for x in range(r.left + 20, r.right - 19, 20):
            for y in range(r.top + 20, r.bottom - 19, 20):
                pos = pygame.Vector2(x, y)
                if not game.valid_placement(pos):
                    continue
                edge = min(x - r.left, r.right - x, y - r.top, r.bottom - y)
                score = min(pos.distance_to(opp.pos), 260)
                score -= 3 * max(0, 110 - edge)                   # keep off the edge
                score -= 0.15 * pos.distance_to(game.hole.pos)     # stay near the gap
                if any(isinstance(f, Dip) and f.contains(pos) for f in game.terrain):
                    score += 80                                    # hide in a dip
                best.append((score, (x, y)))
        if not best:
            return None
        best.sort(reverse=True)
        return pygame.Vector2(self.rng.choice(best[:5])[1])
