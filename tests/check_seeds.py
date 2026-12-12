"""
tests/check_seeds.py - The candlenut photo seeds and finding image files (also inside the .exe).

Run all tests with:  python tests/run_tests.py
"""
import sys
import os

from harness import check, section  # first: sets up a window-less pygame
import pygame
from dulu_game import settings
from dulu_game.resources import resource_path
from dulu_game.world import dulu as dulu_module

section("Candlenut photo seeds")
for path in settings.SEED_IMAGES:
    img = dulu_module.seed_image(path, 24)
    check(f"Seed photo {path} loads with a transparent background",
          img is not None and img.get_size() == (24, 24) and img.get_at((0, 0)).a == 0)
d = dulu_module.Dulu(300, 300, (200, 160, 60), "P1", image="assets/missing.png")
surf = pygame.Surface((600, 600))
d.draw(surf)
check("If a photo is missing the drawn seed is used instead (no crash)",
      dulu_module.seed_image("assets/missing.png", 24) is None)
d = dulu_module.Dulu(300, 300, (200, 160, 60), "P1", image=settings.SEED_IMAGES[0])
d.vel.update(300, 0)
for _ in range(30):
    d.update(1 / 60, pygame.Rect(0, 0, 960, 640))
check("The photo turns as the seed rolls", abs(d.spin) > 30, f"turned {d.spin:.0f} degrees")
sys._MEIPASS = "/packed"
check("Inside the packaged .exe, files are found in the unpacked folder",
      resource_path("assets/x.png") == os.path.join("/packed", "assets/x.png"))
del sys._MEIPASS
