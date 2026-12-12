"""
colors.py - every colour in the game, as (R, G, B).

Grouped by what they colour. Colours never change while the game runs,
so other modules import them by name:  from dulu_game.colors import TEXT
"""

# --- Seeds -----------------------------------------------------------------
DULU_P1 = (214, 170, 60)            # golden seed (also P1's text colour)
DULU_P2 = (150, 70, 40)             # reddish-brown seed
DULU_P2_TEXT = (220, 125, 85)       # lighter P2 colour so text is readable
DULU_OUTLINE = (60, 40, 20)
DULU_SHADOW = (70, 50, 30)          # shadow under a resting seed
DULU_HIGHLIGHT = (255, 240, 200)    # shine on a drawn seed
AIR_SHADOW = (30, 20, 10, 110)      # shadow under a thrown seed (with alpha)
HIT_FLASH = (255, 255, 255)         # ring around a seed that was just hit

# --- Ground ------------------------------------------------------------------
BG = (40, 30, 22)
DIRT = (150, 108, 70)
DIRT_SPECKLE_DARK = (120, 84, 52)
DIRT_SPECKLE_LIGHT = (176, 134, 92)
OUTSIDE = (92, 78, 52)              # rough ground outside the play area
OUTSIDE_SPECKLE = (72, 88, 46)      # tufts of grass
ROUGH = (128, 104, 62)              # rough strip just inside the line
BOUNDARY = (235, 220, 190)          # the line around the play area
THROW_LINE = (250, 245, 230)        # the throwing line
HOLE = (35, 22, 12)
HOLE_RIM = (110, 76, 46)
HOLE_DEPTH = (15, 10, 5)            # dark inner circle of the hole
PUDDLE = (92, 98, 104)              # rain water in a dip (After the rain)
PUDDLE_SHINE = (200, 214, 225)

# --- Aiming and placing --------------------------------------------------------
AIM = (255, 255, 255)
CONE = (255, 240, 200)              # wobble cone lines on the aim
POWER_BAR_BACK = (60, 60, 60)
PALM = (170, 230, 255)              # palm-distance circle
PLACE_OK = (120, 230, 120)          # ghost dulu: allowed spot
PLACE_BAD = (240, 90, 80)           # ghost dulu: not allowed

# --- Effects -----------------------------------------------------------------
DUST = (196, 158, 112)              # dust kicked up by a landing seed
DUST_DARK = (70, 48, 28)            # earth puffed out of the gap
CHIPS = (235, 225, 205)             # flecks when two seeds knock together
TRAIL = (120, 86, 55)               # faint trail behind a fast seed

# --- Text and menus ----------------------------------------------------------
TEXT = (245, 235, 215)
SCORE_POPUP = (255, 230, 120)       # "+1" messages
WARN = (255, 190, 170)              # "doesn't count" messages
OUT = (255, 110, 90)                # 'OUT' markers, near-the-edge glow
STAT_BEST = (150, 235, 140)         # better value in the match-stats table
DISABLED = (130, 118, 100)          # dimmed menu text (option not in use)
BUTTON = (52, 37, 23)
BUTTON_LIT = (95, 66, 38)           # button under the mouse, or selected
PANEL = (20, 14, 8)                 # dark panels behind text (alpha added where used)
