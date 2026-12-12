"""
tests/run_tests.py - run every automated test case for Dulu.

Run from the game folder with:   python tests/run_tests.py
Each line prints PASS or FAIL with the scenario and what actually happened,
ready to copy into the report's test-case table.

The test cases are grouped by topic in the check_*.py files next to this
one; they run in the order below.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import harness  # noqa: E402

TOPICS = [
    "check_rules",          # scoring, turns, out of bounds, palm rule, opening rules
    "check_opening",        # the opening throw in a real game
    "check_placing",        # a dulu knocked into the gap must be moved
    "check_screens",        # start screen, help, target score, sound, window
    "check_seeds",          # candlenut photos, finding files in the .exe
    "check_cpu",            # the computer opponent and its levels
    "check_liveliness",     # effects never change play
    "check_match_stats",    # the game-over stats table
    "check_grounds",        # the named grounds
    "check_balance",        # balance over many simulated openings and matches
]

if __name__ == "__main__":
    for topic in TOPICS:
        importlib.import_module(topic)      # each file runs its checks when imported
    sys.exit(harness.summary())
