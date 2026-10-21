"""Betal riddle bank and dialog UI."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from direct.gui.DirectGui import DirectButton, DirectFrame
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode

from game.constants import RIDDLES_FILE


@dataclass
class Riddle:
    id: str
    question: str
    choices: list[str]
    correct_index: int


class RiddleManager:
    """Loads riddles and shows checkpoint dialogs."""

    def __init__(self, on_resolved: Callable[[str], None]) -> None:
        self._riddles: dict[str, Riddle] = {}
        self._solved: set[str] = set()
        self.on_resolved = on_resolved
        self._dialog: DirectFrame | None = None
        self._taunt: OnscreenText | None = None
        self._taunt_timer = 0.0
        self._current_checkpoint: str | None = None
        self._load_riddles()

    def _load_riddles(self) -> None:
        path = Path(RIDDLES_FILE)
        with path.open(encoding="utf-8") as f:
            items = json.load(f)
        for item in items:
            r = Riddle(
                id=item["id"],
                question=item["question"],
                choices=item["choices"],
                correct_index=item["correct_index"],
            )
            self._riddles[r.id] = r

    def reset_for_level(self) -> None:
        self._solved.clear()
        self._close_dialog()

    @property
    def solved_count(self) -> int:
        return len(self._solved)

    def is_checkpoint_solved(self, riddle_id: str) -> bool:
        return riddle_id in self._solved

    def all_solved(self, riddle_ids: list[str]) -> bool:
        return all(rid in self._solved for rid in riddle_ids)

    def show_riddle(self, riddle_id: str) -> None:
        if riddle_id in self._solved:
            return
        riddle = self._riddles.get(riddle_id)
        if not riddle:
            return
        self._current_checkpoint = riddle_id
        self._close_dialog()

        self._dialog = DirectFrame(
            frameColor=(0.05, 0.05, 0.1, 0.92),
            frameSize=(-1.3, 1.3, -0.85, 0.85),
            pos=(0, 0, 0),
        )
        OnscreenText(
            text="Betal speaks:",
            parent=self._dialog,
            pos=(0, 0, 0.65),
            scale=0.06,
            fg=(0.7, 0.5, 0.9, 1),
            align=TextNode.ACenter,
        )
        OnscreenText(
            text=riddle.question,
            parent=self._dialog,
            pos=(0, 0, 0.42),
            scale=0.045,
            fg=(0.95, 0.9, 0.85, 1),
            align=TextNode.ACenter,
            wordwrap=28,
        )
        y = 0.15
        for i, choice in enumerate(riddle.choices):
            DirectButton(
                text=choice,
                parent=self._dialog,
                scale=0.045,
                pos=(0, 0, y - i * 0.14),
                command=self._on_choice,
                extraArgs=[riddle_id, i],
                frameColor=(0.2, 0.15, 0.3, 1),
                text_fg=(1, 1, 1, 1),
                pad=(0.2, 0.08),
            )

    def _on_choice(self, riddle_id: str, choice_index: int) -> None:
        riddle = self._riddles[riddle_id]
        if choice_index == riddle.correct_index:
            self._solved.add(riddle_id)
            self._close_dialog()
            self._current_checkpoint = None
            self.on_resolved(riddle_id)
        else:
            self._show_taunt("Foolish mortal! Betal is not pleased. Try again.")

    def _show_taunt(self, message: str) -> None:
        if self._taunt:
            self._taunt.destroy()
        self._taunt = OnscreenText(
            text=message,
            pos=(0, -0.75),
            scale=0.05,
            fg=(1, 0.4, 0.3, 1),
            align=TextNode.ACenter,
        )
        self._taunt_timer = 2.0

    def update(self, dt: float) -> None:
        if self._taunt_timer > 0:
            self._taunt_timer -= dt
            if self._taunt_timer <= 0 and self._taunt:
                self._taunt.destroy()
                self._taunt = None

    def is_dialog_open(self) -> bool:
        return self._dialog is not None

    def _close_dialog(self) -> None:
        if self._dialog:
            self._dialog.destroy()
            self._dialog = None

    def close_dialog(self) -> None:
        self._close_dialog()

    def destroy(self) -> None:
        self._close_dialog()
        if self._taunt:
            self._taunt.destroy()
            self._taunt = None
