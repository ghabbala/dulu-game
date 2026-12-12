"""
settings.py - every number that controls how Dulu plays.

Keeping tuning values in one place means playtesting changes
(e.g. "the flick is too strong") are a one-line edit here.
Colours are in colors.py.

Other modules always read these as  settings.NAME  (never copy them with
"from settings import NAME"), so a value changed while the game runs, for
example by an automated test, takes effect everywhere at once.
"""

# --- Window -------------------------------------------------------------
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
TITLE_TEXT = "Dulu"        # window title
START_FULLSCREEN = True    # start in full screen (F11 switches); the game is
                           # drawn at 960 x 640 and scaled to fit the screen

# --- Play area (the marked-out patch of ground) -------------------------
# A rectangle inset from the window edges: (left, top, width, height).
# The rough ground around it is where a dulu ends up when it goes out.
# A dulu whose CENTRE stops outside the play area is out.
PLAY_AREA = (120, 90, 720, 440)

# --- The dulu seed ------------------------------------------------------
DULU_RADIUS = 12          # pixels

# Real candlenut (Luganda: kabakanjagala) photos for the seeds, cut out by
# tools/make_sprites.py. If a file is missing, a drawn seed is used instead.
USE_PHOTO_SEEDS = True
SEED_IMAGES = ("assets/candlenut_p1.png", "assets/candlenut_p2.png")

# --- Flick control ------------------------------------------------------
MAX_DRAG = 150            # pixels of drag that gives full power
MAX_FLICK_SPEED = 700     # pixels per second at full power (was 900; lowered in
                          # Milestone 7b so one flick cannot cross the whole field)
AIM_WOBBLE = 3.0          # aim error (std. dev., degrees) at FULL power;
                          # grows with power squared (Milestone 7b)

# --- Ground physics -----------------------------------------------------
# Rolling friction: speed lost per second (constant deceleration).
# Higher = the dulu stops sooner. Each named ground scales this (grounds.py).
GROUND_FRICTION = 380     # pixels per second, per second
STOP_SPEED = 8            # below this speed the dulu counts as stopped
PHYSICS_STEP = 1 / 240    # small time steps so fast seeds never pass
                          # through each other between frames

# --- Collisions between dulus -------------------------------------------
DULU_RESTITUTION = 0.7    # bounciness of seed-on-seed hits (1 = perfect bounce);
                          # lowered from 0.9 in Milestone 7b: softer seeds, so
                          # the shooter keeps rolling after a hard hit

# --- The center gap (hole) ----------------------------------------------
HOLE_RADIUS = 18          # pixels (a bit bigger than the dulu)
HOLE_CAPTURE_SPEED = 220  # a dulu slower than this over the hole drops in
HOLE_PULL_RADIUS = 36     # the ground slopes into the hole within this range (tuned from 30)
HOLE_PULL = 320           # how strongly the slope pulls a passing dulu (tuned from 260)
HOLE_LIP_DRAG = 900       # extra slowing while rolling across the hole

# --- Opening throw (Milestone 8) ----------------------------------------
THROW_LINE_OFFSET = 70    # throwing line, pixels in from the left of the play area
THROW_SPOT_SPREAD = 45    # P1 stands this far above the middle, P2 this far below
THROW_MAX_REACH = 520     # how far a full-power throw goes (air + roll), pixels
THROW_AIR_SHARE = 0.65    # part of the distance flown in the air; the rest is rolled
THROW_HEIGHT = 60         # height of the arc at full power (pixels, drawing only)
THROW_WOBBLE = 12.0       # aim error (std. dev., degrees) at full power, x power^2
THROW_DIST_WOBBLE = 0.15  # distance error (fraction of reach) at full power
THROW_BOUNCE = 60         # landing bounce: random turn (std. dev., degrees),
                          # capped at 90 so a seed never bounces backwards
# Does landing in the gap on the opening throw count for more than who starts?
#   "start_only" - it only decides who starts                    (default)
#   "entered"    - also counts as having been in the gap (no point)
#   "point"      - also counts as having been in the gap AND scores 1 point
OPENING_GAP_RULE = "start_only"

# --- Match rules --------------------------------------------------------
WIN_SCORE = 25            # first to this many points wins (GDD: 25)
SCORE_CHOICES = (5, 10, 25)   # target scores offered on the start screen

# --- Palm-distance rule -------------------------------------------------
# After a hit, if the gap between the two seeds (edge to edge) is no more
# than a palm's width, the player who was hit may move their dulu.
PALM_DISTANCE = 60        # pixels (tune in playtesting)
PLACE_CLEARANCE = 6       # placed dulu must stay this far from hole / other dulu

# --- Rough edge (Milestone 7c) ------------------------------------------
# A strip of rough, grassy ground just inside the line (and all the ground
# outside it) slows rolling dulus sharply, so only a very fast dulu can
# cross the line. Makes knock-outs much harder.
EDGE_ROUGH_WIDTH = 40     # pixels inside the line (0 = off)
EDGE_ROUGH_FRICTION = 1100  # extra slowing in the rough (px/s^2)
EDGE_WARNING = 70         # a resting dulu this close to the line glows red

# --- Terrain: dips and bumps (Milestone 7) ------------------------------
# These are the values for the original ground ("School compound");
# the other named grounds in grounds.py change some of them.
TERRAIN_ENABLED = True
DIPS_PER_MATCH = 3
BUMPS_PER_MATCH = 3
TERRAIN_RADIUS_RANGE = (30, 44)   # pixels, chosen at random per feature
TERRAIN_CLEARANCE = 20    # gap kept between features, the hole and start spots
TERRAIN_CORE = 8          # flat centre (px) so a dulu can settle there
DIP_PULL = 1400           # how hard a dip pulls towards its centre (px/s^2)
DIP_FRICTION = 500        # extra slowing on the soft ground of a dip (px/s^2)
DIP_HIDE_FRACTION = 0.5   # resting within this fraction of the radius = hidden
DIP_SKIP_SPEED = 250      # faster than this, a shot rolls OVER a hidden dulu
BUMP_PUSH = 1100          # how hard a bump pushes away from its top (px/s^2)

# --- Computer opponent (CPU) ----------------------------------------------
CPU_THINK_TIME = 0.7      # seconds before the CPU starts to aim
CPU_AIM_TIME = 0.6        # seconds it spends visibly pulling back its shot
CPU_AIM_ERROR = 6.0       # its aim mistakes (std. dev., degrees); 4 = stronger, 8 = weaker
CPU_POWER_ERROR = 0.18    # its power mistakes (std. dev., fraction of power)
# Difficulty levels on the start screen (Milestone 11): each multiplies the
# two errors above.  (name, aim multiplier, power multiplier)
CPU_LEVELS = (("Easy", 1.7, 1.6), ("Normal", 1.0, 1.0), ("Hard", 0.5, 0.55))
CPU_DEFAULT_LEVEL = "Normal"
