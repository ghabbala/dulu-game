"""
tests/check_match_stats.py - Match stats on the game-over screen (Milestone 11).

Run all tests with:  python tests/run_tests.py
"""
from harness import check, section  # first: sets up a window-less pygame
from dulu_game.game import Game
from dulu_game.logic.player import Player, MatchStats
from dulu_game.logic.rules import judge_flick
from dulu_game.presentation.game_over_screen import stat_rows
from dulu_game.states import AIMING, GAME_OVER

section("Match stats (Milestone 11)")
a, b = Player("P1", 0, None), Player("P2", 0, None)
check("The rules say what scored: a drop into the gap", judge_flick(a, b, ["gap"], 25).scored == ["gap"])
check("...and a scoring hit", judge_flick(a, b, ["hit"], 25).scored == ["hit"])
check("A hit before the gap scores nothing", judge_flick(Player("X", 0, None), b, ["hit"], 25).scored == [])
s = MatchStats()
for scored in (["gap"], ["hit"], [], ["gap"], ["hit"], ["gap"], []):
    s.record_flick(scored)
check("Stats count flicks, gap points and hit points",
      (s.flicks, s.gap_points, s.hit_points) == (7, 3, 2), f"{s.flicks}, {s.gap_points}, {s.hit_points}")
check("Best streak = longest run of scoring flicks", s.best_streak == 3 and s.streak == 0)
check("Accuracy = scoring flicks / flicks", s.accuracy == round(100 * 5 / 7), f"{s.accuracy} %")
check("No flicks yet: accuracy is 0, not an error", MatchStats().accuracy == 0)
g = Game()
g.new_match()
g.opening, g.state, g.current = False, AIMING, 0
g.players[0].has_entered_gap = True
g.events = ["hit"]
g.end_of_flick()
g.current, g.events = 1, []
g.end_of_flick()
check("Each flick in a match is recorded for the shooter",
      g.players[0].stats.hit_points == 1 and g.players[1].stats.flicks == 1)
check("The opening throw is not counted as a flick", g.players[0].stats.flicks == 1)
g.players[0].score = g.options.win_score - 1
g.current, g.events = 0, ["hit"]
g.end_of_flick()
check("The winning flick counts in the stats", g.state == GAME_OVER and g.players[0].stats.hit_points == 2)
rows = dict((r[0], r[1:3]) for r in stat_rows(g.players))
check("The game-over table shows both players' stats",
      rows["Points"] == (g.options.win_score, 0) and rows["Scoring hits"] == (2, 0), str(rows["Points"]))
g.draw()
check("The game-over screen with stats draws without errors", True)
g.new_match()
check("A new match starts with fresh stats", all(p.stats.flicks == 0 for p in g.players))
