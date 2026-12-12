"""
options.py - the choices made on the start screen, used for every match
until they are changed.
"""
from dulu_game import settings
from dulu_game.world.grounds import GROUNDS, GROUND_CHOICES


class MatchOptions:
    def __init__(self):
        self.win_score = settings.WIN_SCORE        # first to this many points
        self.vs_computer = False                   # False = two players on one PC
        self.cpu_level = settings.CPU_DEFAULT_LEVEL
        self.ground_choice = GROUNDS[0].name       # a ground's name, or "Surprise me"

    def next_ground(self, step=1):
        """Cycle the ground choice (step -1 goes backwards)."""
        i = GROUND_CHOICES.index(self.ground_choice)
        self.ground_choice = GROUND_CHOICES[(i + step) % len(GROUND_CHOICES)]
