"""
tests/check_grounds.py - The named grounds (Milestone 11): choosing them and how they play.

Run all tests with:  python tests/run_tests.py
"""
from harness import V, pr, check, section, press, run_until  # first: sets up a window-less pygame
import pygame
from dulu_game import settings
from dulu_game.game import Game
from dulu_game.states import TITLE, AIMING, ROLLING, PLACING, GAME_OVER
from dulu_game.world.grounds import GROUNDS, SURPRISE, GROUND_CHOICES, ground_named
from dulu_game.world.terrain import Dip

section("Named grounds (Milestone 11)")
school = ground_named("School compound")
check("'School compound' is the original tuned ground",
      school.friction == settings.GROUND_FRICTION and school.dips == settings.DIPS_PER_MATCH
      and school.bumps == settings.BUMPS_PER_MATCH and school.dip_friction == settings.DIP_FRICTION)
g = Game()
g.state = TITLE
start = g.options.ground_choice
press(g, g.title_screen.ground_button.rect.center)
check("Clicking the ground button picks the next ground", g.options.ground_choice == GROUND_CHOICES[1])
press(g, g.title_screen.ground_button.rect.center, button=3)
check("Right-click goes back", g.options.ground_choice == start)
for _ in range(len(GROUND_CHOICES)):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_g))
    g.handle_events()
check("G cycles through every ground and back round", g.options.ground_choice == start)
settings.TERRAIN_ENABLED = True
for ground in GROUNDS:
    g.options.ground_choice = ground.name
    g.new_match()
    dips = [f for f in g.terrain if isinstance(f, Dip)]
    check(f"{ground.name}: its friction, dips and bumps are used",
          all(d.friction == ground.friction for d in g.dulus) and len(dips) == ground.dips
          and len(g.terrain) - len(dips) == ground.bumps
          and all(f.friction == ground.dip_friction for f in dips),
          f"{len(dips)} dips, {len(g.terrain) - len(dips)} bumps")
g.options.ground_choice = SURPRISE
seen = set()
for _ in range(40):
    g.new_match()
    seen.add(g.ground.name)
check("'Surprise me' picks a real ground each match, and not always the same",
      seen <= {gr.name for gr in GROUNDS} and len(seen) >= 3, ", ".join(sorted(seen)))
settings.TERRAIN_ENABLED = False


def roll_distance(ground_name):
    g.options.ground_choice = ground_name
    g.new_match()
    g.opening, g.state, g.current = False, AIMING, 0
    d = g.players[0].dulu
    g.players[1].dulu.pos.update(pr.right - 30, pr.top + 30)
    d.pos.update(pr.left + 100, pr.centery + 60)
    start = V(d.pos)
    d.vel.update(450, 0)
    g.state, g.events = ROLLING, []
    run_until(g, [AIMING, PLACING, GAME_OVER])
    return d.pos.distance_to(start)


mud, school_d, dry = (roll_distance(n) for n in ("After the rain", "School compound", "Dry season"))
check("The same flick rolls shortest after the rain and furthest in the dry season",
      mud < school_d < dry, f"{mud:.0f} / {school_d:.0f} / {dry:.0f} px")
