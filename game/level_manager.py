"""Level list and file paths."""

from pathlib import Path

from game.constants import LEVELS_DIR

LEVEL_FILES = [
    "level_01.json",
]


def level_path(index: int) -> Path:
    if index < 0 or index >= len(LEVEL_FILES):
        raise IndexError(f"No level at index {index}")
    return Path(LEVELS_DIR) / LEVEL_FILES[index]


def level_count() -> int:
    return len(LEVEL_FILES)
