"""
tests/check_rules.py - The Dulu rules on their own (logic/rules.py): scoring, turns, out of bounds,
the palm rule and the opening throw.

Run all tests with:  python tests/run_tests.py
"""
from harness import check, section  # first: sets up a window-less pygame
from dulu_game.logic.player import Player
from dulu_game.logic.rules import (judge_flick, palm_rule_applies, judge_opening, apply_opening_gap_rule, must_leave_gap)

# ======================================================================
section("Scoring and turn rules (rules.judge_flick)")
a, b = Player("P1", 0, None), Player("P2", 0, None)
r = judge_flick(a, b, ["hit"], 25)
check("Hit before being in the gap: no point, turn ends", a.score == 0 and not r.keep_turn)
r = judge_flick(a, b, ["gap"], 25)
check("First drop into the gap: +1, flick again, gap locks",
      a.score == 1 and r.keep_turn and not a.can_score_hole)
r = judge_flick(a, b, ["gap"], 25)
check("Drop into a locked gap: no point, turn ends", a.score == 1 and not r.keep_turn)
r = judge_flick(a, b, ["hit"], 25)
check("Hit after being in the gap: +1 and the gap reopens", a.score == 2 and a.can_score_hole)
r = judge_flick(a, b, [], 25)
check("Miss: turn passes", not r.keep_turn and r.messages == ["Miss"])
a.score = 24
r = judge_flick(a, b, ["hit"], 25)
check("Reaching 25 points wins", r.winner is a)

section("Out of bounds (rules.judge_flick)")
a, b = Player("P1", 0, None), Player("P2", 0, None)
r = judge_flick(a, b, ["hit"], 25, shooter_out=True)
check("Own dulu out: the opponent wins", r.winner is b)
r = judge_flick(a, b, ["hit"], 25, opponent_out=True)
check("Knock-out before being in the gap: no win, opponent puts dulu back",
      r.winner is None and r.replace_opponent)
a.has_entered_gap = True
r = judge_flick(a, b, ["hit"], 25, opponent_out=True)
check("Knock-out after being in the gap: shooter wins", r.winner is a)
r = judge_flick(a, b, ["hit"], 25, shooter_out=True, opponent_out=True)
check("Both dulus out: the shooter loses", r.winner is b)

section("Palm-distance rule (rules.palm_rule_applies)")
check("Hit, seeds 30 px apart: palm rule applies", palm_rule_applies(["hit"], 30, 60))
check("Hit, seeds 61 px apart: no palm rule", not palm_rule_applies(["hit"], 61, 60))
check("No hit, seeds touching: no palm rule", not palm_rule_applies(["gap"], 0, 60))

section("Knocked into the gap (rules.must_leave_gap)")
check("Opponent knocked into the gap: must be moved out", must_leave_gap(["hit", "knocked_in"]))
check("Shooter's own drop into the gap: nothing to move", not must_leave_gap(["gap"]))

section("Opening throw rules (rules.judge_opening)")
N = ["P1", "P2"]
r = judge_opening(N, [False, True], [False, False], [80, 0])
check("Exactly one dulu in the gap: that player starts", not r.rethrow and r.starter == 1, r.reason)
r = judge_opening(N, [True, True], [False, False], [0, 5])
check("Both dulus in the gap: throw again", r.rethrow, r.reason)
r = judge_opening(N, [False, False], [False, False], [40, 90])
check("Neither in the gap: the closest starts", not r.rethrow and r.starter == 0, r.reason)
r = judge_opening(N, [False, False], [True, False], [10, 200])
check("A dulu that lands out cannot start, even if closer", r.starter == 1, r.reason)
r = judge_opening(N, [False, False], [True, True], [10, 20])
check("Both dulus out: throw again", r.rethrow, r.reason)
r = judge_opening(N, [False, False], [False, False], [50.0, 50.4])
check("Dead heat (within 1 px): throw again", r.rethrow, r.reason)
for rule, entered, score in (("start_only", False, 0), ("entered", True, 0), ("point", True, 1)):
    p = Player("P1", 0, None)
    apply_opening_gap_rule(p, rule)
    check(f"Opening gap rule '{rule}': been in gap = {entered}, score = {score}",
          p.has_entered_gap == entered and p.score == score)
