# Game1 — Snake Game Conventions

## Workspace Overview

A small, beginner-friendly terminal **Snake** game written in Python with zero third-party dependencies.

```text
.
├── README.md   # User-facing setup, controls, and difficulty tweaking guide
├── snake.py    # Executable single-file game (logic + curses UI)
└── GEMINI.md   # Project conventions and key commands
```

- Not currently a git repository.
- Default `python3` in PATH is `/opt/homebrew/bin/python3` (Python 3.14.6), which has `curses` (stdlib) but **does not** have `_tkinter` or `pygame`.

## Key Commands

| Task | Command |
| --- | --- |
| Run the game (interactive TTY) | `python3 snake.py` (or `./snake.py`) |
| Launch in a new macOS Terminal window | `osascript -e 'tell application "Terminal" to do script "cd /Users/priyendu/Desktop/AntiGravity/Game1 && python3 snake.py"' -e 'tell application "Terminal" to activate'` |
| Syntax check | `python3 -m py_compile snake.py` |
| Remove Python cache files | `rm -rf __pycache__` |

- There is no test suite, linter, or package manifest configured yet. When validating changes, run `python3 -m py_compile snake.py`, test `SnakeGame` logic directly via `python3 -c`, and dry-run `snake.render()` against a bounds-checking mock `stdscr` (including small terminal sizes such as `20x10`). Clean up `__pycache__/` afterward.
- Do not run `python3 snake.py` directly inside non-interactive shells—`curses` requires a real TTY.

## Architecture & Conventions

- **Standard library only:** Keep `snake.py` free of external dependencies (`curses`, `random`, `time`, `collections.deque`) so `python3 snake.py` works out of the box on macOS and Linux. (Windows users need `windows-curses`, noted in `README.md`.)
- **Keep it simple and single-file:** Maintain easy-to-read code suitable for beginners unless new features clearly justify splitting modules.
- **Top-level configuration constants:** Expose gameplay tuning at the top of `snake.py` (`BOARD_WIDTH`, `BOARD_HEIGHT`, `START_SPEED`, `SPEED_STEP`, `MIN_SPEED`, `WRAP_WALLS`). Default settings favor an easy experience (relaxed speed and wrap-around walls).
- **Separate game state from UI:**
  - `SnakeGame` owns all rules and state (`reset`, `step`, `queue_direction`, `toggle_pause`, `step_delay`) with no `curses` calls, keeping it directly testable without a terminal.
  - Keep direction constants (`UP`, `DOWN`, `LEFT`, `RIGHT`) as `(row_delta, col_delta)` tuples mapped in `OPPOSITES` and `KEY_TO_DIR`.
- **Gameplay invariants:**
  - Store `self.snake` head-first as a `collections.deque` of `(row, col)` positions.
  - Cap `self.pending_directions` at 2 queued turns and ignore duplicate or opposite directions relative to the last planned direction.
  - Allow moving into the tail cell on non-eating steps (exclude `self.snake[-1]` from collision checks when `not will_eat`).
  - `reset()` must reset round state (`score`, `game_over`, `paused`, `won`, food) while preserving `best_score` for the session.
  - Food placement must never overlap `self.snake`; filling the board sets `won = True` and `game_over = True`.
- **Terminal rendering (`curses`):**
  - Render each logical cell as 2 characters wide (`board_pixel_w = game.width * 2 + 2`) so the board looks square.
  - Route writes through `safe_addstr()` so edge writes catch `curses.error`.
  - Support both color mode (blocks with `..` / `  ` / `()`) and monochrome fallback (`@@` / `oo` / `**`) via `setup_colors()`.
  - Check minimum window size before drawing and truncate small-window messages to `max(0, max_x - 1)`.
  - Keep HUD, overlay subtitle, and footer text within `board_pixel_w` (50 columns at the default `BOARD_WIDTH = 24`).
- **Docs stay in sync:** Update `README.md` whenever controls, default constants, requirements, or files change.
