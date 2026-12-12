"""
player.py - the Player class: everything the rules need to know about
one player (the GDD's "player state"), plus their match statistics.
"""


class MatchStats:
    """What one player did this match, for the game-over screen (Milestone 11).
    Only flicks count; the opening throw does not."""

    def __init__(self):
        self.flicks = 0           # flicks taken
        self.scoring_flicks = 0   # flicks that earned at least one point
        self.gap_points = 0       # points from rolling into the gap
        self.hit_points = 0       # points from hitting the other dulu
        self.streak = 0           # scoring flicks in a row, right now
        self.best_streak = 0      # longest run of scoring flicks this match

    def record_flick(self, scored):
        """scored = list of what earned points on this flick ("gap" / "hit")."""
        self.flicks += 1
        self.gap_points += scored.count("gap")
        self.hit_points += scored.count("hit")
        if scored:
            self.scoring_flicks += 1
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
        else:
            self.streak = 0

    @property
    def accuracy(self):
        """Share of flicks that scored, 0..100 (0 if no flicks yet)."""
        return round(100 * self.scoring_flicks / self.flicks) if self.flicks else 0


class Player:
    def __init__(self, name, color, dulu):
        self.name = name
        self.color = color
        self.dulu = dulu              # this player's seed
        self.score = 0
        # Becomes True the first time this dulu goes into the center gap.
        # Hits on the opponent only score once this is True.
        self.has_entered_gap = False
        # True = the gap will score for you. Dropping in sets it to False;
        # a scoring hit on the opponent sets it back to True.
        self.can_score_hole = True
        self.is_cpu = False           # True: the computer plays this player
        self.stats = MatchStats()
