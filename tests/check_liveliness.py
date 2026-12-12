"""
tests/check_liveliness.py - Effects (trails, chips, confetti, score bounce) - and that they never change play.

Run all tests with:  python tests/run_tests.py
"""
import random

from harness import V, check, section, run_until  # first: sets up a window-less pygame
from dulu_game import settings
from dulu_game.game import Game
from dulu_game.states import AIMING, ROLLING, PLACING, GAME_OVER

section("Liveliness")
g = Game()
g.new_match()
g.opening, g.state, g.current = False, AIMING, 0
a, b = g.players
a.dulu.pos.update(300, 300)
b.dulu.pos.update(400, 300)
a.dulu.vel.update(600, 0)
g.events, g.state = [], ROLLING
for _ in range(4):
    g.update(1 / 60)
check("A fast seed leaves a trail", len(a.dulu.trail) >= 3, f"{len(a.dulu.trail)} points")
for _ in range(10):
    g.update(1 / 60)
check("A hit throws up chips", len(g.fx.items) > 0 and "hit" in g.events,
      f"{len(g.fx.items)} particles")
run_until(g, [AIMING, PLACING])
for _ in range(120):
    g.update(1 / 60)
check("Effects fade away", len(g.fx.items) == 0)


def final_positions(effects_on):
    random.seed(9)
    g2 = Game()
    g2.new_match()
    g2.opening, g2.state, g2.current = False, AIMING, 0
    p, q = g2.players
    p.dulu.pos.update(250, 310)
    q.dulu.pos.update(420, 300)
    if not effects_on:
        g2.fx.burst = lambda *a, **k: None
        g2.fx.ripple = lambda *a, **k: None
    g2.release_shot(V(-settings.MAX_DRAG * 0.8, 6))
    for _ in range(60 * 10):
        g2.update(1 / 60)
    return [tuple(round(c, 6) for c in d.pos) for d in g2.dulus]


check("Effects never change how a shot plays out (same result with and without)",
      final_positions(True) == final_positions(False))
g.players[0].score, g.players[0].has_entered_gap = g.options.win_score - 1, True
g.current, g.events = 0, ["hit"]
g.end_of_flick()
check("Scoring makes the score bounce", g.players[0] in g.score_pulse or g.state == GAME_OVER)
check("Winning sets off confetti", g.state == GAME_OVER and len(g.fx.items) > 50, f"{len(g.fx.items)} pieces")
