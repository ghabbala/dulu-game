"""
tests/check_balance.py - Balance, measured over many simulated openings and matches.

Run all tests with:  python tests/run_tests.py
"""
import random

# harness first: it sets up a window-less pygame
from harness import V, check, section, press, release, run_until, power_for
from dulu_game import settings
from dulu_game.game import Game
from dulu_game.states import OPENING, OPENING_RESULT, GAME_OVER

section("Opening throw balance (300 simulated openings)")
g = Game()
rng = random.Random(11)
random.seed(11)
counts = {"gap": 0, "rethrow": 0, "closest": 0, "out": 0}
starts = [0, 0]
for n in range(300):
    g.new_match()
    for i in range(2):
        spot = V(g.player.dulu.pos)
        aim = (g.hole.pos - spot).rotate(rng.uniform(-3, 3))   # a player's own aim error
        power = power_for(spot.distance_to(g.hole.pos)) * rng.uniform(0.9, 1.1)
        d = g.player.dulu
        press(g, d.pos)
        release(g, V(d.pos) - aim.normalize() * settings.MAX_DRAG * power)
        run_until(g, [OPENING, OPENING_RESULT])
    res = g.opening_result
    if res.rethrow:
        counts["rethrow"] += 1
    else:
        starts[res.starter] += 1
        outcome = "gap" if "gap" in res.reason and "closest" not in res.reason else \
              "out" if "only dulu" in res.reason else "closest"
        counts[outcome] += 1
total = 300
check("Throws are fair: P1 and P2 each start 40-60 % of decided openings",
      0.4 <= starts[0] / max(1, sum(starts)) <= 0.6, f"P1 {starts[0]}, P2 {starts[1]}")
check("Landing in the gap decides some openings, but not most (10-40 %)",
      0.10 <= counts["gap"] / total <= 0.40, f"one dulu in the gap {100 * counts['gap'] / total:.0f} %")
check("Rethrows are rare (under 10 %)", counts["rethrow"] / total < 0.10,
      f"rethrow {100 * counts['rethrow'] / total:.0f} %")
print(f"      outcomes: {counts}")


def cpu_match(g, levels):
    for p in g.players:
        p.is_cpu = True
    for _ in range(60 * 60 * 6):
        g.cpu.level = levels[g.current]
        g.update(1 / 60)
        if g.state == GAME_OVER:
            return levels[g.players.index(g.winner)]
    return None


random.seed(5)
g = Game()
g.cpu.rng = random.Random(5)        # the CPU's own dice too, so the result repeats exactly
g.options.win_score, g.options.vs_computer = 5, True
wins = 0
for n in range(60):
    g.new_match()
    wins += cpu_match(g, ["Hard", "Easy"] if n % 2 else ["Easy", "Hard"]) == "Hard"
check("Balance: Hard beats Easy in most matches (55-95 %), Easy still wins some",
      33 <= wins <= 57, f"Hard won {wins}/60")
