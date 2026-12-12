"""
help_screen.py - the How-to-play screen (also used to pause a match).
"""
from dulu_game import colors, settings
from dulu_game.presentation.ui import draw_text, shade

# How-to-play text: (heading, lines). Kept short so it fits on one screen.
HOW_TO_PLAY = [
    ("Goal", [
        "Be first to the target score, or knock the other dulu out of the play area.",
    ]),
    ("Controls", [
        "Press on your dulu, drag BACK and release. Longer drag = harder flick,",
        "but a hard flick is less accurate (watch the white cone).",
    ]),
    ("Rules", [
        "1.  Opening throw: both throw from the line. Closest to the gap starts;",
        "     one dulu in the gap starts; both in the gap = throw again.",
        "2.  Roll into the gap for 1 point. The gap then locks for you.",
        "3.  After you have been in the gap, hit the other dulu for 1 point;",
        "     that also unlocks the gap. Before that, hits do not count.",
        "4.  Score and you flick again. Miss and it is the other player's turn.",
        "5.  Palm rule: after a hit, if the seeds end close together,",
        "     the player who was hit may move their dulu. If your dulu is",
        "     knocked into the gap, you must place it somewhere else.",
        "6.  Knock the other dulu out (after being in the gap) and you win.",
        "     If your own dulu goes out, you lose.",
    ]),
    ("Ground", [
        "Dips trap and hide seeds. Bumps bend shots. The grassy edge slows seeds.",
        "Pick a ground on the start screen: muddy ground is slow, dry ground is fast.",
    ]),
    ("Keys", [
        "H  help (pauses)    M  sound on/off    F11  full screen    R  new match    Esc  menu",
    ]),
]


def draw_help(screen, fonts, background, back_to_match):
    """The rules over a darkened field; back_to_match changes the last line."""
    screen.blit(background, (0, 0))
    shade(screen, 225, (15, 10, 5))
    draw_text(screen, "How to play", (settings.SCREEN_WIDTH // 2, 42), fonts.big,
              colors.DULU_P1, "center")
    y = 78
    for heading, lines in HOW_TO_PLAY:
        draw_text(screen, heading, (90, y), fonts.normal, colors.DULU_P1)
        y += 26
        for line in lines:
            draw_text(screen, line, (110, y), fonts.small, colors.TEXT)
            y += 20
        y += 6
    back = "back to the game" if back_to_match else "back"
    draw_text(screen, f"Click or press Esc to go {back}",
              (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT - 24), fonts.normal,
              colors.TEXT, "center")
