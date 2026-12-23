# Easy Python Snake

A simple, beginner-friendly **Snake** game with two zero-dependency versions:

- **Browser (`index.html`)** — `800×600` pixel HTML5 Canvas
- **Terminal (`snake.py`)** — runs right in your terminal

Both are set up to be **easy to run** (no extra packages needed on macOS/Linux) and **easy to play** (relaxed speed and wrap-around walls).

## Requirements

- **Browser version (`index.html`):** Any modern web browser
- **Terminal version (`snake.py`):**
  - **Python 3**
  - Built-in `curses` module (included with Python on macOS and Linux)
  - *Windows users:* run `pip install windows-curses` first.

## How to Run

### Browser (800×600 Canvas)

Open `index.html` in your browser:

```bash
open index.html
```

*(Or double-click `index.html` in Finder / File Explorer.)*

### Terminal

```bash
python3 snake.py
```

## Controls

| Key | Action |
| --- | --- |
| `Arrow Keys` or `W` `A` `S` `D` | Move the snake |
| `P` or `Space` | Pause / Resume |
| `R` | Restart game |
| `Q` or `Esc` | Quit *(terminal version)* |

## Easy Mode Defaults

- **Wrap-around walls:** Going off one edge brings the snake out the opposite side, so you only lose if you run into yourself.
- **Relaxed speed:** Starts slow and speeds up gently as your score increases.
- **Session best score:** Tracks your highest score while the game is open.

## Customize Difficulty

### Browser (`index.html`)

Edit the constants at the top of the `<script>` block in [`index.html`](index.html):

```js
const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT = 600;
const CELL_SIZE = 25;     // 800/25 = 32 cols, 600/25 = 24 rows
const START_SPEED = 160;  // Milliseconds per step (higher = slower / easier)
const SPEED_STEP = 4;     // Speed increase per apple eaten (ms)
const MIN_SPEED = 80;     // Fastest allowed speed (ms)
const WRAP_WALLS = true;  // Set to false for classic wall collisions
```

### Terminal (`snake.py`)

Open [`snake.py`](snake.py) and edit the settings at the top of the file:

```python
BOARD_WIDTH = 24
BOARD_HEIGHT = 16
START_SPEED = 0.16   # Lower = faster, higher = easier
SPEED_STEP = 0.004   # Speed increase per apple eaten
MIN_SPEED = 0.08     # Fastest allowed speed
WRAP_WALLS = True    # Set to False for classic wall collisions
```

## Files

- `index.html` — The `800×600` HTML5 Canvas Snake game
- `snake.py` — The terminal Snake game
- `README.md` — Instructions and controls
