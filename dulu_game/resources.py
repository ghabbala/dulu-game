"""
resources.py - find the game's image files, both when running from the
source folder and inside the stand-alone Dulu.exe built by PyInstaller
(which unpacks its files to a temporary folder named in sys._MEIPASS).
"""
import os
import sys

# The project folder: the one that holds main.py and assets/
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resource_path(relative):
    base = getattr(sys, "_MEIPASS", PROJECT_DIR)
    return os.path.join(base, relative)
