"""Shared constants for Vikram Betal maze."""

from panda3d.core import Vec4

TILE_SIZE = 1.0
STEP_DEBOUNCE_SEC = 0.15

# Tile colors (RGBA)
COLOR_WALL = Vec4(0.15, 0.12, 0.2, 1.0)
COLOR_PATH = Vec4(0.25, 0.28, 0.22, 1.0)
COLOR_START = Vec4(0.35, 0.45, 0.3, 1.0)
COLOR_EXIT = Vec4(0.55, 0.35, 0.2, 1.0)
COLOR_RIDDLE = Vec4(0.4, 0.2, 0.45, 1.0)
COLOR_PLAYER = Vec4(0.85, 0.65, 0.2, 1.0)

WALL_CHAR = "#"
PATH_CHAR = "."
START_CHAR = "S"
EXIT_CHAR = "E"

DATA_DIR = "data"
RIDDLES_FILE = "data/riddles.json"
LEVELS_DIR = "data/levels"
