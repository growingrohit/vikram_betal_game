# Vikram Betal

A top-down maze puzzle game built with [Panda3D](https://www.panda3d.org/) and Python. Guide King Vikram through cemetery mazes, answer Betal's riddles at checkpoints, and reach the exit.

## Requirements

- Python 3.10+
- [pipenv](https://pipenv.pypa.io/)

On Linux, if the game window fails to open, install OpenGL libraries:

```bash
sudo apt install libgl1 libegl1
```

## Install

```bash
pipenv install
```

## Run

```bash
pipenv run python main.py
```

## Controls

| Key | Action |
|-----|--------|
| Arrow keys | Move Vikram (one tile per press) |
| Enter | Start game / next screen |
| R | Restart current level |
| Escape | Quit |

## Adding levels

1. Create a JSON file under `data/levels/` (see `level_01.json` for format).
2. Add the filename to `LEVEL_FILES` in `game/level_manager.py`.

### Level JSON format

- `tiles`: rows of `#` (wall), `.` (path), `S` (start), `E` (exit).
- `checkpoints`: `[col, row, "riddle_id"]` — must match ids in `data/riddles.json`.
- `exit`: `[col, row]` — player must solve all riddles before completing the level.

## Project layout

```
main.py              # entry point
game/                # game logic
data/riddles.json    # riddle bank
data/levels/         # maze levels
```
