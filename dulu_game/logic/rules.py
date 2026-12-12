"""
rules.py - the Dulu scoring rules, kept apart from the physics.

During a flick the game only RECORDS what happened, in order:
    "hit"  - the shooter's dulu struck the opponent's dulu
    "gap"  - the shooter's dulu dropped into the center gap
When every dulu has stopped, judge_flick() applies the rules below,
always in the same order.

1. Out of bounds (checked FIRST):
  * Your own dulu stopped outside the play area -> you LOSE
    (even if the opponent's dulu went out on the same shot).
  * Otherwise, the opponent's dulu is outside:
      - if you have been in the gap -> you WIN (knock-out);
      - if not, the knock-out does not count (gap first, as in the
        real game): it is a miss and the opponent puts their dulu
        back anywhere inside the line.
2. Points:
  * Gap: dropping in while can_score_hole is True earns 1 point.
    The gap then locks (can_score_hole = False) until you make a hit.
  * Gap first: until you have been in the gap once, hits earn nothing.
  * Hit: once you have been in the gap, a hit earns 1 point and
    unlocks the gap again (can_score_hole = True).
  * Reaching win_score points wins.
3. Turns: if the flick scored at least one point you flick again;
   otherwise the turn passes to the other player.
4. Palm-distance rule (palm_rule_applies): after a hit, if the two
   dulus end up within a palm's width of each other, the player who
   was hit may pick up their dulu and place it anywhere inside the
   play area (or leave it where it is).

5. Knocked into the gap (must_leave_gap): if the shooter knocks the
   opponent's dulu into the gap, it may not stay there. Once everything
   has stopped, the opponent must pick it up and place it somewhere else
   inside the play area (confirmed by the developer from the real game).
   It scores nothing for anyone; the shooter's hit is scored as usual.

Design decisions (open questions in the GDD, decided here, can be
changed after playtesting):
  * A hit before you have been in the gap is a miss (turn ends).
  * Dropping into a locked gap earns nothing and is a miss.
  * If both dulus go out on the same shot, the shooter loses.
  * Knock-outs follow the gap-first rule (confirmed by the developer
    from the childhood game, Milestone 7b). "Been in the gap" means
    before this flick: out-of-bounds is judged before this flick's
    points.
  * The palm rule applies after ANY hit, scoring or not, and is
    measured edge to edge between the two seeds.
"""


class FlickResult:
    """What judge_flick() decided about one flick."""

    def __init__(self):
        self.points = 0
        self.scored = []          # what earned the points: "gap" / "hit" (match stats)
        self.messages = []        # text for the player, in order
        self.keep_turn = False
        self.winner = None        # set to the Player who just won
        self.win_reason = ""
        self.replace_opponent = False   # opponent must put their dulu back


def judge_flick(shooter, opponent, events, win_score,
                shooter_out=False, opponent_out=False):
    result = FlickResult()

    # 1. Out of bounds - decides the match at once
    if shooter_out:
        result.winner = opponent
        result.win_reason = f"{shooter.name}'s dulu went out of the play area"
        result.messages.append("OUT!")
        return result
    if opponent_out:
        if shooter.has_entered_gap:
            result.winner = shooter
            result.win_reason = f"{shooter.name} knocked {opponent.name}'s dulu out"
            result.messages.append("Knock-out!")
        else:
            result.replace_opponent = True
            result.messages.append("Knock-out doesn't count - not in the gap yet")
        return result

    # 2. Points, in the order things happened
    for event in events:
        if event == "gap":
            if shooter.can_score_hole:
                shooter.score += 1
                result.points += 1
                shooter.has_entered_gap = True
                shooter.can_score_hole = False
                result.scored.append("gap")
                result.messages.append("+1  In the gap!")
            else:
                result.messages.append("Gap locked - hit your opponent first")

        elif event == "hit":
            if shooter.has_entered_gap:
                shooter.score += 1
                result.points += 1
                shooter.can_score_hole = True
                result.scored.append("hit")
                result.messages.append("+1  Hit!  The gap is open again")
            else:
                result.messages.append("Hit doesn't count - get into the gap first")

        if shooter.score >= win_score:
            result.winner = shooter
            result.win_reason = f"First to {win_score} points"
            return result

    # 3. Turns
    result.keep_turn = result.points > 0
    if not events:
        result.messages.append("Miss")
    return result


def must_leave_gap(events):
    """
    True if, during this flick, the shooter knocked the opponent's dulu
    into the gap ("knocked_in"): the opponent must then move it out.
    """
    return "knocked_in" in events


def palm_rule_applies(events, gap_between, palm_distance):
    """
    True if the player who was hit may relocate their dulu.
    gap_between = distance between the two seeds, edge to edge.
    """
    return "hit" in events and gap_between <= palm_distance



class OpeningResult:
    """What judge_opening() decided after both opening throws."""

    def __init__(self, rethrow, starter=None, reason=""):
        self.rethrow = rethrow      # True: everyone throws again
        self.starter = starter      # index of the player who starts
        self.reason = reason


def judge_opening(names, in_gap, out, distance):
    """
    Opening throw (GDD rule 1). One entry per player, in the same order:
      names    - player names, e.g. ["P1", "P2"]
      in_gap   - True if that dulu ended in the center gap
      out      - True if that dulu ended outside the play area
      distance - distance from the dulu to the centre of the gap
    Rules:
      * exactly one dulu in the gap -> that player starts
      * two or more in the gap      -> everyone throws again
      * otherwise the dulu closest to the gap starts
    Design decisions (not in the traditional rules):
      * a dulu that lands out of the play area cannot start;
        if every dulu is out, everyone throws again
      * a dead heat (within 1 pixel) means everyone throws again
    """
    gap = [i for i, g in enumerate(in_gap) if g]
    if len(gap) >= 2:
        return OpeningResult(True, reason="More than one dulu in the gap - throw again")
    if len(gap) == 1:
        i = gap[0]
        return OpeningResult(False, i, f"{names[i]} landed in the gap")

    inside = [i for i, o in enumerate(out) if not o]
    if not inside:
        return OpeningResult(True, reason="Every dulu went out - throw again")
    if len(inside) == 1:
        i = inside[0]
        return OpeningResult(False, i, f"{names[i]} is the only dulu inside the line")
    ranked = sorted(inside, key=lambda i: distance[i])
    best, second = ranked[0], ranked[1]
    if distance[second] - distance[best] < 1:
        return OpeningResult(True, reason="Dead heat - throw again")
    return OpeningResult(False, best, f"{names[best]} is closest to the gap "
                         f"({distance[best]:.0f} px against {distance[second]:.0f} px)")


def apply_opening_gap_rule(player, rule):
    """
    If the starting player's dulu landed in the gap on the opening throw,
    apply the chosen OPENING_GAP_RULE (an open question in the GDD).
    """
    if rule in ("entered", "point"):
        player.has_entered_gap = True
        player.can_score_hole = False       # used the gap: hit to reopen it
    if rule == "point":
        player.score += 1
