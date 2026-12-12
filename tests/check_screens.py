"""
tests/check_screens.py - Start screen, help screen, target score, sound, window and drawing (Milestone 9).

Run all tests with:  python tests/run_tests.py
"""
# harness first: it sets up a window-less pygame
from harness import V, pr, check, section, press, key, run_until
import pygame
from dulu_game.game import Game
from dulu_game.states import OPENING, AIMING, ROLLING, PLACING, GAME_OVER

section("Start screen, help, target score and sound (Milestone 9)")


g = Game()
check("The game opens on the start screen", g.state == "title")
press(g, g.title_screen.buttons["play"].rect.center)
check("Clicking Play starts a match with the opening throw", g.state == OPENING)
key(g, pygame.K_ESCAPE)
check("Esc during a match goes back to the start screen (does not quit)",
      g.state == "title" and g.running)
key(g, pygame.K_RETURN)
check("Enter on the start screen starts a match", g.state == OPENING)
key(g, pygame.K_ESCAPE)
press(g, g.title_screen.buttons["help"].rect.center)
check("How to play opens the help screen from the start screen", g.state == "help")
press(g, (10, 10))
check("Clicking the help screen goes back to the start screen", g.state == "title")
press(g, g.title_screen.score_buttons[5].rect.center)
check("Choosing 'First to 5' sets the target score", g.options.win_score == 5)
press(g, g.title_screen.buttons["play"].rect.center)
g.opening = False
g.state, g.current = AIMING, 0
d = g.players[0].dulu
d.pos.update(300, 200)
d.vel.update(300, 0)
g.state = ROLLING
key(g, pygame.K_h)
before = V(d.pos)
for _ in range(30):
    g.update(1 / 60)
check("H during a roll opens help and pauses the game", g.state == "help" and d.pos == before)
key(g, pygame.K_ESCAPE)
check("Esc on the help screen returns to the match where it was", g.state == ROLLING)
run_until(g, [AIMING, PLACING, GAME_OVER])
p1 = g.players[0]
p1.score, p1.has_entered_gap = 4, True
g.events, g.current = ["hit"], 0
g.end_of_flick()
check("With 'First to 5', a hit from 4 points wins", g.state == GAME_OVER and g.winner is p1)
muted = g.sounds.toggle_mute()
g.sounds.play("hit")
check("M (mute) toggles sound and playing while muted is safe", muted and g.sounds.muted)
g.sounds.toggle_mute()
check("Sound effects are built in code (or the game runs silently without audio)",
      (not g.sounds.enabled) or len(g.sounds.effects) == 7,
      f"audio {'on' if g.sounds.enabled else 'off'}, {len(g.sounds.effects)} effects")
flags = pygame.display.get_surface().get_flags()
check("The window can be resized and maximised (scaled drawing)",
      bool(flags & pygame.RESIZABLE) or bool(flags & pygame.SCALED), f"flags {flags:#x}")
key(g, pygame.K_F11)
check("F11 (full screen on/off) is handled without errors", g.running)
g.new_match()
g.opening, g.state = False, ROLLING
g.players[0].dulu.vel.update(200, 0)
pygame.event.post(pygame.event.Event(pygame.WINDOWMINIMIZED))
g.handle_events()
check("Minimising the window during a roll pauses the match", g.state == "help")
key(g, pygame.K_ESCAPE)
check("...and Esc resumes it", g.state == ROLLING)
g.to_title()
pygame.event.post(pygame.event.Event(pygame.WINDOWMINIMIZED))
g.handle_events()
check("Minimising on the start screen leaves it on the start screen", g.state == "title")
key(g, pygame.K_ESCAPE)
check("Esc on the start screen quits", not g.running)

# early knock-out: only the 'put it back' message, no overlapping 'P2's turn'
g = Game()
g.new_match()
g.opening, g.state, g.current = False, AIMING, 0
a, b = g.players
b.dulu.pos.update(pr.right + 30, pr.centery)          # already pushed out
g.events = ["hit"]
g.popups = []
g.end_of_flick()
check("Early knock-out shows no extra 'P2's turn' message", g.state == PLACING and
      len(g.popups) == 2, f"{len(g.popups)} messages")

# every screen draws without errors
ok = True
for state in ("title", "help", OPENING, AIMING, PLACING, GAME_OVER):
    try:
        g.state = state
        if state == GAME_OVER:
            g.winner, g.win_reason = g.players[0], "test"
        g.draw()
    except Exception as e:  # noqa
        ok = False
        print("   draw failed in", state, e)
check("Every screen draws without errors", ok)
g.running = True
