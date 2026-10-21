"""Player (Vikram) movement on the maze grid."""

from __future__ import annotations

from typing import Callable

from panda3d.core import CardMaker, NodePath, Vec4

from game.constants import COLOR_PLAYER, STEP_DEBOUNCE_SEC, TILE_SIZE
from game.maze import Maze


class Player:
    """Grid-based player with step debounce."""

    def __init__(
        self,
        maze: Maze,
        render_parent: NodePath,
        on_land: Callable[[int, int], None] | None = None,
    ) -> None:
        self.maze = maze
        self.on_land = on_land
        self.col, self.row = maze.start_pos
        self._debounce = 0.0
        self._moving = False

        cm = CardMaker("vikram")
        cm.setFrame(-0.35, 0.35, -0.35, 0.35)
        self.node = render_parent.attachNewNode(cm.generate())
        self.node.setColor(COLOR_PLAYER)
        self.node.setP(-90)
        self._sync_position()

    def _sync_position(self) -> None:
        x, y, z = self.maze.grid_to_world(self.col, self.row)
        self.node.setPos(x, y, z)

    def try_move(self, dcol: int, drow: int, dt: float) -> bool:
        if self._debounce > 0 or self._moving:
            return False
        ncol, nrow = self.col + dcol, self.row + drow
        if not self.maze.is_walkable(ncol, nrow):
            return False
        self.col, self.row = ncol, nrow
        self._sync_position()
        self._debounce = STEP_DEBOUNCE_SEC
        if self.on_land:
            self.on_land(self.col, self.row)
        return True

    def update(self, dt: float) -> None:
        if self._debounce > 0:
            self._debounce -= dt

    def set_grid_pos(self, col: int, row: int) -> None:
        self.col, self.row = col, row
        self._sync_position()

    def destroy(self) -> None:
        self.node.removeNode()
