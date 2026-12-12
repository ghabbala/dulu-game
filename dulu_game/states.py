"""
states.py - the screens and phases the game can be in (its state machine).

    TITLE          - start screen: target score, mode, computer level, ground
    HELP           - how-to-play screen (also pauses a match)
    OPENING        - opening throw: the current player aims a throw at the gap
    FLYING         - a thrown dulu is in the air
    OPENING_RESULT - both have thrown: shows who starts (or a rethrow)
    AIMING         - waiting for the current player to flick
    ROLLING        - dulus are moving; the game records hits / gap drops
    PLACING        - palm rule: the player who was hit may move their dulu,
                     or a dulu that went out early / fell into the gap must
                     be put back
    GAME_OVER      - someone has won; R or click starts a new match

A match goes:

    OPENING -> FLYING -> ROLLING -> OPENING (P2 throws) -> ... -> OPENING_RESULT
        -> AIMING -> ROLLING -> AIMING / PLACING / GAME_OVER -> ...

When ROLLING ends (every dulu has stopped), rules.judge_flick() scores the
flick and decides whether the player goes again; if the palm rule applies
the game goes to PLACING before the next flick.
"""

TITLE = "title"
HELP = "help"
OPENING = "opening"
FLYING = "flying"
OPENING_RESULT = "opening_result"
AIMING = "aiming"
ROLLING = "rolling"
PLACING = "placing"
GAME_OVER = "game_over"

MENU_STATES = (TITLE, HELP)                 # no match is being played or drawn
TAKING_SHOT = (OPENING, AIMING)             # a player may pick up their dulu
