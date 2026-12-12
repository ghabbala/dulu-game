"""
tests/check_opening.py - The opening throw in a real game: throwing, flying, landing, who starts.

Run all tests with:  python tests/run_tests.py
"""
import random

# harness first: it sets up a window-less pygame
from harness import V, check, section, press, release, throw_at, run_until, power_for
import pygame
from dulu_game import settings
from dulu_game.game import Game
from dulu_game.states import OPENING, FLYING, OPENING_RESULT, AIMING, PLACING, GAME_OVER
from dulu_game.world.terrain import Bump

section("Opening throw in a real game")
settings.TERRAIN_ENABLED = False
g = Game()
pr = g.play_rect
g.new_match()            # the game opens on the start screen; begin a match


check("A new match starts with the opening throw, P1 to throw",
      g.state == OPENING and g.player is g.players[0])
check("Both dulus wait on the throwing line",
      all(abs(p.dulu.pos.x - (pr.left + settings.THROW_LINE_OFFSET)) < 1e-6 for p in g.players))
press(g, g.players[1].dulu.pos)
check("P2 cannot pick up their dulu during P1's throw", not g.dragging)
release(g, g.players[1].dulu.pos)

random.seed(4)
throw_at(g, g.hole.pos + V(0, -60), 0.5)
check("Releasing a throw puts the dulu in the air (FLYING)", g.state == FLYING)
for _ in range(15):
    g.update(1 / 60)
check("Mid-flight the dulu is above the ground", g.players[0].dulu.height > 5,
      f"height {g.players[0].dulu.height:.0f} px")
run_until(g, [OPENING, OPENING_RESULT])
check("After landing and rolling, it is P2's turn to throw",
      g.state == OPENING and g.player is g.players[1])
throw_at(g, g.hole.pos + V(0, 100), 0.5)
run_until(g, [OPENING_RESULT])
d1 = g.players[0].dulu.pos.distance_to(g.hole.pos)
d2 = g.players[1].dulu.pos.distance_to(g.hole.pos)
expected = 0 if d1 < d2 else 1
check("Both thrown: result screen names the closest player", g.state == OPENING_RESULT
      and g.opening_result.starter == expected, g.opening_result.reason)
press(g, (10, 10))
check("Click: match starts, the closest player flicks first",
      g.state == AIMING and g.current == expected and not g.opening)
g.update(0.5)
start = V(g.player.dulu.pos)
press(g, start)
release(g, start + V(0, 40))
run_until(g, [AIMING, PLACING, GAME_OVER], 60 * 20)
check("Normal flicking works after the opening", g.state in (AIMING, PLACING))

# a thrown dulu flies OVER a bump
g.new_match()
saved = (settings.THROW_WOBBLE, settings.THROW_DIST_WOBBLE, settings.THROW_BOUNCE)
settings.THROW_WOBBLE, settings.THROW_DIST_WOBBLE, settings.THROW_BOUNCE = 0, 0, 0
spot = V(g.player.dulu.pos)
g.terrain = [Bump(spot.x + 120, spot.y, 40)]
throw_at(g, spot + V(200, 0), 0.5)
off_line = 0
while g.state == FLYING:
    g.update(1 / 60)
    off_line = max(off_line, abs(g.players[0].dulu.pos.y - spot.y))
check("A thrown dulu flies straight over a bump", off_line < 0.5, f"max sideways {off_line:.2f} px")
g.terrain = []

# P1 throws straight into the gap
for rule, entered, score in (("start_only", False, 0), ("point", True, 1)):
    settings.OPENING_GAP_RULE = rule
    g.new_match()
    spot = V(g.player.dulu.pos)
    dist = spot.distance_to(g.hole.pos)
    throw_at(g, g.hole.pos, power_for(dist))
    run_until(g, [OPENING])
    landed = g.players[0].dulu.in_hole
    throw_at(g, g.hole.pos + V(0, 150), 0.45)
    run_until(g, [OPENING_RESULT])
    press(g, (10, 10))
    p1 = g.players[0]
    check(f"P1 throws into the gap (rule '{rule}'): P1 starts from the gap, "
          f"been in gap = {entered}, score = {score}",
          landed and g.current == 0 and p1.dulu.in_hole and p1.has_entered_gap == entered
          and p1.score == score)
settings.OPENING_GAP_RULE = "start_only"

# both throw into the gap -> rethrow
g.new_match()
for i in range(2):
    spot = V(g.player.dulu.pos)
    throw_at(g, g.hole.pos, power_for(spot.distance_to(g.hole.pos)))
    run_until(g, [OPENING, OPENING_RESULT])
check("Both throws land in the gap: 'Throw again!'",
      g.state == OPENING_RESULT and g.opening_result.rethrow
      and all(p.dulu.in_hole for p in g.players), g.opening_result.reason)
press(g, (10, 10))
check("After a rethrow both dulus are back on the line, P1 throws",
      g.state == OPENING and g.current == 0 and not any(p.dulu.in_hole for p in g.players)
      and all(abs(p.dulu.pos.x - (pr.left + settings.THROW_LINE_OFFSET)) < 1e-6 for p in g.players))

# P1 throws out of the play area
g.new_match()
spot = V(g.player.dulu.pos)
throw_at(g, spot + V(-200, 0), 0.4)              # backwards, over the left line
run_until(g, [OPENING])
was_out = g.players[0].dulu.is_out(pr)
throw_at(g, g.hole.pos + V(0, 120), 0.5)
run_until(g, [OPENING_RESULT])
starter = g.opening_result.starter
press(g, (10, 10))
check("P1's throw lands out: P2 starts and P1's dulu goes back on the line",
      was_out and starter == 1 and g.players[0].dulu.pos == g.throw_spot(0))
settings.THROW_WOBBLE, settings.THROW_DIST_WOBBLE, settings.THROW_BOUNCE = saved

pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
g.handle_events()
check("R (new match) goes back to the opening throw", g.state == OPENING and g.opening)
g.state, g.winner, g.win_reason = GAME_OVER, g.players[0], "test"
press(g, (10, 10))
check("Click on the game-over screen starts a new match with an opening throw",
      g.state == OPENING)
