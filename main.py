"""
main.py - start Dulu.

Run with:   python main.py
Controls:   on your turn, press on your dulu, drag BACK and release to flick.
            H = how to play (pauses), M = sound on/off, R = new match,
            F11 = full screen on/off, Esc = back to the start screen
            (Esc there quits).

The game itself is in the dulu_game package (see dulu_game/__init__.py
for a map of the code).
"""
from dulu_game.game import Game

if __name__ == "__main__":
    Game().run()
