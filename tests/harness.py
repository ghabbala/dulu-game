"""
tests/harness.py - shared tools for the test files.

Importing this module:
  * runs pygame without a window or sound card (so tests run anywhere),
  * makes the dulu_game package importable from the tests folder,
  * turns dips and bumps off, so shots in the tests roll predictably
    (check_grounds.py turns them on where it needs them).

check() prints one PASS/FAIL line per test case, ready to copy into the
report's test-case table. The helpers below drive a Game the way a player
would: pressing and releasing the mouse, pressing keys, and letting time
pass until the game reaches a given state.
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"      # run without opening a window
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame                                       # noqa: E402  (after the setup above)
from dulu_game import settings                      # noqa: E402

settings.TERRAIN_ENABLED = False

V = pygame.Vector2
pr = pygame.Rect(settings.PLAY_AREA)                # the play area, for placing seeds
results = []                                        # True/False for every check so far


# --- Reporting ---------------------------------------------------------------
def check(name, condition, actual=""):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name + (f"   [{actual}]" if actual else ""))


def section(title):
    print("\n--- " + title + " ---")


def summary():
    """Print the totals; returns the exit code (0 = everything passed)."""
    print(f"\n{sum(results)}/{len(results)} tests passed")
    return 0 if all(results) else 1


# --- Playing the game like a player -------------------------------------------
def press(g, pos, button=1):
    """Press a mouse button at pos."""
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=button, pos=tuple(pos)))
    g.handle_events()


def release(g, pos):
    """Release the left mouse button at pos."""
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=tuple(pos)))
    g.handle_events()


def key(g, k):
    """Press a key, e.g. key(g, pygame.K_ESCAPE)."""
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=k))
    g.handle_events()


def throw_at(g, target, power):
    """Press on the current player's dulu and drag back away from target."""
    start = V(g.player.dulu.pos)
    press(g, start)
    release(g, start - (V(target) - start).normalize() * settings.MAX_DRAG * power)


def run_until(g, states, limit=60 * 30):
    """Let time pass (1/60 s steps) until the game is in one of these states.
    Returns False if it did not get there within 'limit' frames."""
    for _ in range(limit):
        if g.state in states:
            return True
        g.update(1 / 60)
    return False


def power_for(distance):
    """The throwing power that reaches this far."""
    return min(distance / settings.THROW_MAX_REACH, 1.0)
