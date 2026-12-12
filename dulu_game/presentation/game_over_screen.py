"""
game_over_screen.py - who won, and the match stats for both players
(drawn over the finished match).
"""
import pygame

from dulu_game import colors, settings
from dulu_game.presentation.ui import draw_text, panel, shade


def stat_rows(players):
    """(label, P1 value, P2 value, higher is better?) for the stats table.
    'higher is better' is None for a row where neither value is better."""
    a, b = (p.stats for p in players)
    return [
        ("Points", players[0].score, players[1].score, True),
        ("Into the gap", a.gap_points, b.gap_points, True),
        ("Scoring hits", a.hit_points, b.hit_points, True),
        ("Flicks taken", a.flicks, b.flicks, None),
        ("Accuracy", f"{a.accuracy} %", f"{b.accuracy} %", True),
        ("Best streak", a.best_streak, b.best_streak, True),
    ]


def _number(value):
    """The number in a table value such as 83 or "83 %"."""
    return int(str(value).split()[0])


def draw_game_over(screen, fonts, players, winner, win_reason, summary):
    """summary = one line about the match, e.g. 'Village path - first to 5'."""
    shade(screen, 185)
    cx = settings.SCREEN_WIDTH // 2
    draw_text(screen, f"{winner.name} wins!", (cx, 128), fonts.huge, winner.color, "center")
    draw_text(screen, win_reason, (cx, 168), fonts.normal, colors.TEXT, "center")

    # match stats: one column per player, the better value in green
    box = pygame.Rect(0, 0, 420, 222)
    box.midtop = (cx, 196)
    panel(screen, box, 210)
    pygame.draw.rect(screen, colors.BOUNDARY, box, 2, border_radius=8)
    col_label, col_a, col_b = box.left + 24, box.left + 260, box.left + 360
    y = box.top + 22
    draw_text(screen, "Match stats", (col_label, y), fonts.normal, colors.DULU_P1, "midleft")
    for player, x in zip(players, (col_a, col_b)):
        draw_text(screen, player.name, (x, y), fonts.normal, player.color, "center")
    y += 34
    for label, va, vb, higher_better in stat_rows(players):
        draw_text(screen, label, (col_label, y), fonts.normal, colors.TEXT, "midleft")
        for value, other, x in ((va, vb, col_a), (vb, va, col_b)):
            best = higher_better and _number(value) > _number(other)
            draw_text(screen, str(value), (x, y), fonts.normal,
                      colors.STAT_BEST if best else colors.TEXT, "center")
        y += 28
    draw_text(screen, summary, (cx, box.bottom + 22), fonts.small, colors.TEXT, "center")
    draw_text(screen, "Click or press R to play again   -   Esc for the menu",
              (cx, box.bottom + 58), fonts.normal, colors.TEXT, "center")
