
from __future__ import annotations

from enum import Enum, auto
from pathlib import Path

from direct.gui.OnscreenText import OnscreenText
from panda3d.core import (
    AmbientLight,
    DirectionalLight,
    OrthographicLens,
    TextNode,
    Vec3,
    loadPrcFileData,
)
from direct.showbase.ShowBase import ShowBase

from game.constants import TILE_SIZE
from game.level_manager import level_count, level_path
from game.maze import Maze
from game.player import Player
from game.riddles import RiddleManager

loadPrcFileData("", "window-title Vikram Betal")
loadPrcFileData("", "win-size 1024 768")
loadPrcFileData("", "show-frame-rate-meter 0")


class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    RIDDLE = auto()
    LEVEL_COMPLETE = auto()


class VikramBetalApp(ShowBase):
    """Top-down maze game with Betal riddles."""

    INTRO = (
        "King Vikramaditya walks the cemetery paths.\n"
        "Betal waits at crossroads with riddles.\n"
        "Answer wisely, then find the way out."
    )

    WIN_TEXT = (
        "Vikram solved Betal's riddles and reached the path's end.\n"
        "The spirit laughs — and flies to the next crossroad.\n"
        "Press Enter to continue."
    )

    def __init__(self) -> None:
        super().__init__()
        self.disableMouse()
        self.setBackgroundColor(0.05, 0.04, 0.08)

        self.state = GameState.MENU
        self.level_index = 0
        self.maze: Maze | None = None
        self.player: Player | None = None
        self._level_riddle_ids: list[str] = []

        self.world = self.render.attachNewNode("world")
        self._setup_lights()

        self.riddle_manager = RiddleManager(on_resolved=self._on_riddle_solved)

        self.menu_title: OnscreenText | None = None
        self.menu_sub: OnscreenText | None = None
        self.menu_hint: OnscreenText | None = None
        self.hud_level: OnscreenText | None = None
        self.hud_riddles: OnscreenText | None = None
        self.hint_text: OnscreenText | None = None
        self._hint_timer = 0.0

        self.accept("escape", self.userExit)
        self.accept("enter", self._on_enter)
        self.accept("r", self._restart_level)

        self._bind_movement_keys()
        self.taskMgr.add(self.update, "gameUpdate")
        self._show_menu()

    def _setup_lights(self) -> None:
        amb = AmbientLight("amb")
        amb.setColor((0.35, 0.32, 0.4, 1))
        self.render.setLight(self.render.attachNewNode(amb))
        sun = DirectionalLight("sun")
        sun.setColor((0.5, 0.45, 0.55, 1))
        sun_np = self.render.attachNewNode(sun)
        sun_np.setHpr(45, -60, 0)
        self.render.setLight(sun_np)

    def _bind_movement_keys(self) -> None:
        self.accept("arrow_up", self._move, [0, -1])
        self.accept("arrow_down", self._move, [0, 1])
        self.accept("arrow_left", self._move, [-1, 0])
        self.accept("arrow_right", self._move, [1, 0])

    def _clear_ui(self) -> None:
        for attr in (
            "menu_title",
            "menu_sub",
            "menu_hint",
            "hud_level",
            "hud_riddles",
            "hint_text",
        ):
            txt = getattr(self, attr)
            if txt:
                txt.destroy()
                setattr(self, attr, None)

    def _show_menu(self) -> None:
        self.state = GameState.MENU
        self._teardown_level()
        self._clear_ui()
        self.menu_title = OnscreenText(
            text="Vikram Betal",
            pos=(0, 0.35),
            scale=0.14,
            fg=(0.9, 0.75, 0.35, 1),
            align=TextNode.ACenter,
            mayChange=False,
        )
        self.menu_sub = OnscreenText(
            text=self.INTRO,
            pos=(0, 0.05),
            scale=0.045,
            fg=(0.75, 0.7, 0.8, 1),
            align=TextNode.ACenter,
            mayChange=False,
        )
        self.menu_hint = OnscreenText(
            text="Press Enter to start",
            pos=(0, -0.35),
            scale=0.055,
            fg=(0.6, 0.85, 0.6, 1),
            align=TextNode.ACenter,
            mayChange=False,
        )

    def _on_enter(self) -> None:
        if self.state == GameState.MENU:
            self.level_index = 0
            self._load_level(self.level_index)
        elif self.state == GameState.LEVEL_COMPLETE:
            self.level_index += 1
            if self.level_index >= level_count():
                self._show_menu()
            else:
                self._load_level(self.level_index)

    def _load_level(self, index: int) -> None:
        self._teardown_level()
        self._clear_ui()
        self.riddle_manager.reset_for_level()

        path = level_path(index)
        self.maze = Maze.load_from_file(path, self.world)
        self._level_riddle_ids = self.maze.checkpoint_riddle_ids

        self.player = Player(
            self.maze,
            self.world,
            on_land=self._on_player_land,
        )
        self._setup_camera()
        self._show_hud()
        self.state = GameState.PLAYING

    def _setup_camera(self) -> None:
        assert self.maze is not None
        lens = OrthographicLens()
        margin = 1.5
        film_w = self.maze.width * TILE_SIZE + margin
        film_h = self.maze.height * TILE_SIZE + margin
        lens.setFilmSize(film_w, film_h)
        self.cam.node().setLens(lens)
        cx = (self.maze.width - 1) * TILE_SIZE / 2
        cy = -(self.maze.height - 1) * TILE_SIZE / 2
        self.camera.setPos(cx, cy, 20)
        self.camera.lookAt(cx, cy, 0)

    def _show_hud(self) -> None:
        assert self.maze is not None
        self.hud_level = OnscreenText(
            text=self.maze.name,
            pos=(-1.25, 0.92),
            scale=0.05,
            fg=(0.85, 0.8, 0.7, 1),
            align=TextNode.ALeft,
            mayChange=False,
        )
        self.hud_riddles = OnscreenText(
            text=self._riddle_hud_text(),
            pos=(-1.25, 0.85),
            scale=0.045,
            fg=(0.7, 0.55, 0.85, 1),
            align=TextNode.ALeft,
            mayChange=True,
        )

    def _riddle_hud_text(self) -> str:
        total = len(self._level_riddle_ids)
        done = self.riddle_manager.solved_count
        return f"Riddles: {done}/{total}"

    def _update_hud(self) -> None:
        if self.hud_riddles:
            self.hud_riddles.setText(self._riddle_hud_text())

    def _move(self, dcol: int, drow: int) -> None:
        if self.state != GameState.PLAYING or not self.player:
            return
        self.player.try_move(dcol, drow, globalClock.getDt())

    def _on_player_land(self, col: int, row: int) -> None:
        assert self.maze is not None
        riddle_id = self.maze.is_checkpoint(col, row)
        if riddle_id and not self.riddle_manager.is_checkpoint_solved(riddle_id):
            self.state = GameState.RIDDLE
            self.riddle_manager.show_riddle(riddle_id)
            return

        if self.maze.is_exit(col, row):
            if not self.riddle_manager.all_solved(self._level_riddle_ids):
                self._show_hint("Betal blocks the way — answer his riddles.")
            else:
                self._level_complete()

    def _on_riddle_solved(self, _riddle_id: str) -> None:
        self.state = GameState.PLAYING
        self._update_hud()

    def _show_hint(self, message: str) -> None:
        if self.hint_text:
            self.hint_text.destroy()
        self.hint_text = OnscreenText(
            text=message,
            pos=(0, -0.85),
            scale=0.05,
            fg=(1, 0.5, 0.35, 1),
            align=TextNode.ACenter,
        )
        self._hint_timer = 2.5

    def _level_complete(self) -> None:
        self.state = GameState.LEVEL_COMPLETE
        self._clear_ui()
        self.menu_title = OnscreenText(
            text="Path Cleared",
            pos=(0, 0.25),
            scale=0.1,
            fg=(0.9, 0.75, 0.35, 1),
            align=TextNode.ACenter,
        )
        self.menu_sub = OnscreenText(
            text=self.WIN_TEXT,
            pos=(0, 0),
            scale=0.045,
            fg=(0.8, 0.75, 0.7, 1),
            align=TextNode.ACenter,
            wordwrap=32,
        )
        if self.level_index + 1 >= level_count():
            extra = "Press Enter to return to menu."
        else:
            extra = "Press Enter for the next path."
        self.menu_hint = OnscreenText(
            text=extra,
            pos=(0, -0.35),
            scale=0.05,
            fg=(0.6, 0.85, 0.6, 1),
            align=TextNode.ACenter,
        )

    def _restart_level(self) -> None:
        if self.state in (GameState.PLAYING, GameState.RIDDLE, GameState.LEVEL_COMPLETE):
            self._load_level(self.level_index)

    def _teardown_level(self) -> None:
        if self.player:
            self.player.destroy()
            self.player = None
        if self.maze:
            self.maze.destroy()
            self.maze = None
        self.riddle_manager.close_dialog()

    def update(self, task):  # noqa: ANN001, ARG002
        dt = globalClock.getDt()
        if self.player:
            self.player.update(dt)
        self.riddle_manager.update(dt)
        if self._hint_timer > 0:
            self._hint_timer -= dt
            if self._hint_timer <= 0 and self.hint_text:
                self.hint_text.destroy()
                self.hint_text = None
        return task.cont
