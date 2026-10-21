"""Maze grid loading and tile rendering."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from panda3d.core import CardMaker, NodePath, Vec4

from game.constants import (
    COLOR_EXIT,
    COLOR_PATH,
    COLOR_RIDDLE,
    COLOR_START,
    COLOR_WALL,
    EXIT_CHAR,
    PATH_CHAR,
    START_CHAR,
    TILE_SIZE,
    WALL_CHAR,
)


class Maze:
    """Grid maze built from level JSON."""

    def __init__(self, level_data: dict[str, Any], render_parent: NodePath) -> None:
        self.name: str = level_data["name"]
        self.width: int = level_data["width"]
        self.height: int = level_data["height"]
        self._grid: list[list[str]] = []
        self._start: tuple[int, int] = (0, 0)
        self._exit: tuple[int, int] = tuple(level_data["exit"])
        self._checkpoints: dict[tuple[int, int], str] = {}
        for cp in level_data.get("checkpoints", []):
            col, row, riddle_id = cp[0], cp[1], cp[2]
            self._checkpoints[(col, row)] = riddle_id

        self._parse_tiles(level_data["tiles"])
        self.root = render_parent.attachNewNode("maze")
        self._build_tiles()

    def _parse_tiles(self, tile_rows: list[str]) -> None:
        for row_idx, row_str in enumerate(tile_rows):
            row_cells: list[str] = []
            for col_idx, ch in enumerate(row_str):
                if ch == START_CHAR:
                    self._start = (col_idx, row_idx)
                    row_cells.append(PATH_CHAR)
                elif ch == EXIT_CHAR:
                    row_cells.append(PATH_CHAR)
                else:
                    row_cells.append(ch)
            self._grid.append(row_cells)

    def _build_tiles(self) -> None:
        for row in range(self.height):
            for col in range(self.width):
                ch = self._grid[row][col]
                pos = (col, row)
                if ch == WALL_CHAR:
                    color = COLOR_WALL
                elif pos == self._start:
                    color = COLOR_START
                elif pos == self._exit:
                    color = COLOR_EXIT
                elif pos in self._checkpoints:
                    color = COLOR_RIDDLE
                else:
                    color = COLOR_PATH
                self._make_tile(col, row, color)

    def _make_tile(self, col: int, row: int, color: Vec4) -> None:
        cm = CardMaker(f"tile_{col}_{row}")
        cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        tile = self.root.attachNewNode(cm.generate())
        tile.setPos(col * TILE_SIZE, -row * TILE_SIZE, 0)
        tile.setColor(color)
        tile.setP(-90)

    def grid_to_world(self, col: int, row: int) -> tuple[float, float, float]:
        return (col * TILE_SIZE, -row * TILE_SIZE, 0.05)

    def is_walkable(self, col: int, row: int) -> bool:
        if col < 0 or row < 0 or col >= self.width or row >= self.height:
            return False
        return self._grid[row][col] != WALL_CHAR

    def is_checkpoint(self, col: int, row: int) -> str | None:
        return self._checkpoints.get((col, row))

    def is_exit(self, col: int, row: int) -> bool:
        return (col, row) == self._exit

    @property
    def start_pos(self) -> tuple[int, int]:
        return self._start

    @property
    def checkpoint_positions(self) -> list[tuple[int, int]]:
        return list(self._checkpoints.keys())

    @property
    def checkpoint_count(self) -> int:
        return len(self._checkpoints)

    @property
    def checkpoint_riddle_ids(self) -> list[str]:
        return list(self._checkpoints.values())

    def destroy(self) -> None:
        self.root.removeNode()

    @staticmethod
    def load_from_file(path: Path, render_parent: NodePath) -> Maze:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        return Maze(data, render_parent)
