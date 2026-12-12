"""
tests/check_placing.py - Moving a dulu: the opponent's dulu knocked into the gap must be placed elsewhere.

Run all tests with:  python tests/run_tests.py
"""
import math

from harness import V, check, section, press, run_until  # first: sets up a window-less pygame
import pygame
from dulu_game import settings
from dulu_game.game import Game
from dulu_game.states import AIMING, ROLLING, PLACING, GAME_OVER

section("Opponent's dulu knocked into the gap")
g = Game()


def knock_into_gap(shooter_in_gap):
    """P1 rolls into P2, which sits 40 px left of the gap, and knocks it in."""
    g.new_match()
    g.opening, g.state, g.current = False, AIMING, 0
    p1, p2 = g.players
    p1.has_entered_gap = shooter_in_gap
    p2.dulu.pos.update(g.hole.pos + V(-40, 0))
    p1.dulu.pos.update(g.hole.pos + V(-160, 0))
    speed = math.sqrt(176 ** 2 + 2 * settings.GROUND_FRICTION * 96)
    p1.dulu.vel.update(speed, 0)
    g.events, g.state = [], ROLLING
    run_until(g, [AIMING, PLACING, GAME_OVER])
    return p1, p2


p1, p2 = knock_into_gap(shooter_in_gap=True)
check("P1 hits P2 into the gap: P2 must place it elsewhere (no 'leave it')",
      "knocked_in" in g.events and g.state == PLACING and g.placer is p2 and g.must_place
      and g.must_place_reason == "gap", f"events {g.events}")
check("P1's hit still scores (P1 had been in the gap) and P1 keeps the turn",
      p1.score == 1 and g.current == 0)
press_space = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
pygame.event.post(press_space)
g.handle_events()
check("SPACE is refused: the dulu cannot stay in the gap", g.state == PLACING and p2.dulu.in_hole)
press(g, g.hole.pos + V(5, 0))
check("Placing it back on the gap is refused", g.state == PLACING)
press(g, (600, 200))
check("A valid spot takes it out of the gap; then P1 flicks again",
      g.state == AIMING and not p2.dulu.in_hole and p2.dulu.can_drop
      and p2.dulu.pos == V(600, 200) and g.current == 0)
p1, p2 = knock_into_gap(shooter_in_gap=False)
check("Also before P1 has been in the gap: no point, P2 must still move it, then P2's turn",
      g.state == PLACING and g.must_place_reason == "gap" and p1.score == 0 and g.current == 1)
press(g, (600, 200))
check("...after placing, P2 flicks", g.state == AIMING and g.current == 1)
