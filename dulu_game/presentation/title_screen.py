"""
title_screen.py - the start screen: target score, mode, computer level,
ground, and the Play / How to play / Quit buttons.

The screen changes the MatchOptions it is given. click() returns what the
game should do next: "play", "help" or "quit"; "tick" when an option was
changed (the game plays a click sound); or None when nothing was hit.
"""
import pygame

from dulu_game import colors, settings
from dulu_game.logic.ai import level_names
from dulu_game.presentation.ui import Button, draw_text, shade
from dulu_game.world.dulu import seed_image
from dulu_game.world.grounds import GROUNDS, ground_named

MODES = (("Two players", False), ("vs Computer", True))

# Layout: the y position of each row (all rows are centred on the screen,
# with the options nudged right to leave room for their labels).
TITLE_Y, LOGO_Y, SUBTITLE_Y = 82, 168, 212
SCORE_Y, MODE_Y, LEVEL_Y, GROUND_Y, BLURB_Y = 254, 298, 342, 386, 418
PLAY_Y, HELP_Y, QUIT_Y = 462, 516, 570
OPTIONS_X = settings.SCREEN_WIDTH // 2 + 14     # centre of the option buttons


class TitleScreen:
    def __init__(self, options):
        self.options = options
        cx = settings.SCREEN_WIDTH // 2
        self.buttons = {"play": Button("Play", (cx, PLAY_Y), (220, 46)),
                        "help": Button("How to play", (cx, HELP_Y), (220, 46)),
                        "quit": Button("Quit", (cx, QUIT_Y), (220, 46))}
        self.score_buttons = {s: Button(str(s), (OPTIONS_X + 76 * (i - 1), SCORE_Y), (64, 38))
                              for i, s in enumerate(settings.SCORE_CHOICES)}
        self.mode_buttons = {vs: Button(label, (OPTIONS_X + 150 * (i - 0.5), MODE_Y), (140, 38))
                             for i, (label, vs) in enumerate(MODES)}
        self.level_buttons = {lv: Button(lv, (OPTIONS_X + 100 * (i - 1), LEVEL_Y), (90, 38))
                              for i, lv in enumerate(level_names())}
        self.ground_button = Button("", (OPTIONS_X, GROUND_Y), (240, 38))

    # --- Input -------------------------------------------------------------
    def click(self, pos, right_button=False):
        """Handle a click. Returns "play", "help", "quit", "tick" or None."""
        opts = self.options
        if right_button:                                  # right-click: ground back
            if self.ground_button.hovered(pos):
                opts.next_ground(-1)
                return "tick"
            return None
        for action, button in self.buttons.items():
            if button.hovered(pos):
                return action
        for score, button in self.score_buttons.items():
            if button.hovered(pos):
                opts.win_score = score
                return "tick"
        for vs, button in self.mode_buttons.items():
            if button.hovered(pos):
                opts.vs_computer = vs
                return "tick"
        for level, button in self.level_buttons.items():
            if button.hovered(pos) and opts.vs_computer:  # level only matters vs CPU
                opts.cpu_level = level
                return "tick"
        if self.ground_button.hovered(pos):
            opts.next_ground()
            return "tick"
        return None

    # --- Drawing -----------------------------------------------------------
    def draw(self, screen, fonts, background):
        opts = self.options
        cx = settings.SCREEN_WIDTH // 2
        screen.blit(background, (0, 0))
        shade(screen, 185, (15, 10, 5))
        draw_text(screen, "DULU", (cx, TITLE_Y), fonts.title, colors.DULU_P1, "center")
        self._draw_logo(screen, cx)
        draw_text(screen, "A traditional Ugandan game played with candlenuts (kabakanjagala)",
                  (cx, SUBTITLE_Y), fonts.normal, colors.TEXT, "center")

        self._row_label(screen, fonts, "First to:", cx - 102, SCORE_Y)
        for score, button in self.score_buttons.items():
            button.selected = score == opts.win_score
            button.draw(screen, fonts.normal)
        draw_text(screen, "points", (cx + 132, SCORE_Y), fonts.normal, colors.TEXT, "midleft")

        self._row_label(screen, fonts, "Play:", cx - 154, MODE_Y)
        for vs, button in self.mode_buttons.items():
            button.selected = vs == opts.vs_computer
            button.draw(screen, fonts.normal)

        # computer level: only matters against the computer, so dimmed otherwise
        self._row_label(screen, fonts, "Computer:", cx - 154, LEVEL_Y, enabled=opts.vs_computer)
        for level, button in self.level_buttons.items():
            button.enabled = opts.vs_computer
            button.selected = opts.vs_computer and level == opts.cpu_level
            button.draw(screen, fonts.normal)

        self._row_label(screen, fonts, "Ground:", cx - 122, GROUND_Y)
        self.ground_button.label = f"<  {opts.ground_choice}  >"
        self.ground_button.draw(screen, fonts.normal)
        is_real_ground = opts.ground_choice in [g.name for g in GROUNDS]
        blurb = (ground_named(opts.ground_choice).blurb if is_real_ground
                 else "A different ground every match")
        draw_text(screen, blurb, (OPTIONS_X, BLURB_Y), fonts.small, colors.TEXT, "center")

        for button in self.buttons.values():
            button.draw(screen, fonts.big)
        draw_text(screen, "Enter = play     G = change ground     H = how to play     "
                  "F11 = full screen     Esc = quit", (cx, settings.SCREEN_HEIGHT - 18),
                  fonts.small, colors.TEXT, "center")

    @staticmethod
    def _row_label(screen, fonts, text, right_x, y, enabled=True):
        draw_text(screen, text, (right_x, y), fonts.normal,
                  colors.TEXT if enabled else colors.DISABLED, "midright")

    @staticmethod
    def _draw_logo(screen, cx):
        """The gap with a real candlenut on each side (drawn seeds if photos are missing)."""
        y = LOGO_Y
        pygame.draw.circle(screen, colors.HOLE_RIM, (cx, y), 22)
        pygame.draw.circle(screen, colors.HOLE, (cx, y), 17)
        for x, color, path in ((cx - 75, colors.DULU_P1, settings.SEED_IMAGES[0]),
                               (cx + 75, colors.DULU_P2, settings.SEED_IMAGES[1])):
            photo = seed_image(path, 44) if settings.USE_PHOTO_SEEDS else None
            if photo:
                pygame.draw.circle(screen, (10, 6, 3), (x + 3, y + 3), 22)
                screen.blit(photo, photo.get_rect(center=(x, y)))
            else:
                pygame.draw.circle(screen, color, (x, y), 15)
                pygame.draw.circle(screen, colors.DULU_OUTLINE, (x, y), 15, 2)
                pygame.draw.circle(screen, colors.DULU_HIGHLIGHT, (x - 5, y - 5), 3)
