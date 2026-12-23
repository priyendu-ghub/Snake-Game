#!/usr/bin/env python3
"""A simple, beginner-friendly Snake game for the terminal."""

import curses
import random
import time
from collections import deque

# --- Easy-to-tweak game settings ---
BOARD_WIDTH = 24
BOARD_HEIGHT = 16
START_SPEED = 0.16   # Seconds per step (higher = slower / easier)
SPEED_STEP = 0.004   # Tiny speedup per apple eaten
MIN_SPEED = 0.08     # Fastest speed allowed (still comfortable)
WRAP_WALLS = True    # True = pass through walls (easier); False = hit walls to lose

# Directions as (row_delta, col_delta)
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

OPPOSITES = {
    UP: DOWN,
    DOWN: UP,
    LEFT: RIGHT,
    RIGHT: LEFT,
}

KEY_TO_DIR = {
    curses.KEY_UP: UP,
    ord("w"): UP,
    ord("W"): UP,
    curses.KEY_DOWN: DOWN,
    ord("s"): DOWN,
    ord("S"): DOWN,
    curses.KEY_LEFT: LEFT,
    ord("a"): LEFT,
    ord("A"): LEFT,
    curses.KEY_RIGHT: RIGHT,
    ord("d"): RIGHT,
    ord("D"): RIGHT,
}


class SnakeGame:
    """Holds all game state and rules, independent of terminal drawing."""

    def __init__(self, width=BOARD_WIDTH, height=BOARD_HEIGHT, wrap_walls=WRAP_WALLS):
        self.width = width
        self.height = height
        self.wrap_walls = wrap_walls
        self.best_score = 0
        self.reset()

    def reset(self):
        mid_row = self.height // 2
        mid_col = self.width // 2
        # Snake is stored head-first as a deque of (row, col) positions.
        self.snake = deque([
            (mid_row, mid_col),
            (mid_row, mid_col - 1),
            (mid_row, mid_col - 2),
        ])
        self.direction = RIGHT
        self.pending_directions = deque()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.won = False
        self.food = self._spawn_food()

    @property
    def step_delay(self):
        return max(MIN_SPEED, START_SPEED - self.score * SPEED_STEP)

    def _spawn_food(self):
        occupied = set(self.snake)
        empty_cells = [
            (r, c)
            for r in range(self.height)
            for c in range(self.width)
            if (r, c) not in occupied
        ]
        if not empty_cells:
            return None
        return random.choice(empty_cells)

    def queue_direction(self, new_dir):
        if self.game_over or self.paused:
            return
        last_planned = self.pending_directions[-1] if self.pending_directions else self.direction
        if new_dir == last_planned or new_dir == OPPOSITES[last_planned]:
            return
        # Cap buffer at 2 turns so quick corner presses feel responsive.
        if len(self.pending_directions) < 2:
            self.pending_directions.append(new_dir)

    def toggle_pause(self):
        if not self.game_over:
            self.paused = not self.paused

    def step(self):
        if self.game_over or self.paused:
            return

        if self.pending_directions:
            self.direction = self.pending_directions.popleft()

        head_r, head_c = self.snake[0]
        dr, dc = self.direction
        new_r = head_r + dr
        new_c = head_c + dc

        if self.wrap_walls:
            new_r %= self.height
            new_c %= self.width
        elif not (0 <= new_r < self.height and 0 <= new_c < self.width):
            self.game_over = True
            return

        new_head = (new_r, new_c)
        will_eat = new_head == self.food

        # Tail moves out of the way on non-eating steps, so moving into it is allowed.
        body_to_check = set(self.snake)
        if not will_eat:
            body_to_check.discard(self.snake[-1])

        if new_head in body_to_check:
            self.game_over = True
            return

        self.snake.appendleft(new_head)

        if will_eat:
            self.score += 1
            if self.score > self.best_score:
                self.best_score = self.score
            self.food = self._spawn_food()
            if self.food is None:
                self.won = True
                self.game_over = True
        else:
            self.snake.pop()


def safe_addstr(stdscr, row, col, text, attr=0):
    """Write text safely without crashing at terminal edges."""
    try:
        stdscr.addstr(row, col, text, attr)
    except curses.error:
        pass


def draw_centered_text(stdscr, row, text, width, offset_x=0, attr=0):
    col = offset_x + max(0, (width - len(text)) // 2)
    safe_addstr(stdscr, row, col, text, attr)


def setup_colors():
    """Initialize terminal colors if supported. Returns a dict of attributes."""
    styles = {
        "head": curses.A_BOLD | curses.A_REVERSE,
        "body": curses.A_REVERSE,
        "food": curses.A_BOLD,
        "border": curses.A_DIM,
        "hud": curses.A_BOLD,
        "overlay": curses.A_BOLD | curses.A_REVERSE,
        "use_color": False,
    }
    if not curses.has_colors():
        return styles

    try:
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_GREEN)   # snake head
        curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_GREEN)   # snake body
        curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_RED)     # food
        curses.init_pair(4, curses.COLOR_CYAN, -1)                    # border
        curses.init_pair(5, curses.COLOR_YELLOW, -1)                  # HUD
        curses.init_pair(6, curses.COLOR_BLACK, curses.COLOR_YELLOW)  # overlay
        styles.update({
            "head": curses.color_pair(1) | curses.A_BOLD,
            "body": curses.color_pair(2),
            "food": curses.color_pair(3) | curses.A_BOLD,
            "border": curses.color_pair(4),
            "hud": curses.color_pair(5) | curses.A_BOLD,
            "overlay": curses.color_pair(6) | curses.A_BOLD,
            "use_color": True,
        })
    except curses.error:
        pass

    return styles


def render(stdscr, game, styles):
    stdscr.erase()
    max_y, max_x = stdscr.getmaxyx()

    # Each game cell is 2 characters wide so the board looks square.
    board_pixel_w = game.width * 2 + 2
    needed_h = game.height + 5
    needed_w = board_pixel_w

    if max_y < needed_h or max_x < needed_w:
        msg = f"Window too small! Resize to at least {needed_w}x{needed_h}."[: max(0, max_x - 1)]
        hint = "Press Q to quit."[: max(0, max_x - 1)]
        safe_addstr(stdscr, max_y // 2, max(0, (max_x - len(msg)) // 2), msg, styles["hud"])
        safe_addstr(stdscr, min(max_y - 1, max_y // 2 + 1), max(0, (max_x - len(hint)) // 2), hint)
        stdscr.refresh()
        return

    offset_x = (max_x - board_pixel_w) // 2
    offset_y = (max_y - needed_h) // 2

    # Header HUD
    mode_label = "Easy (Wrap)" if game.wrap_walls else "Classic"
    status = "  [PAUSED]" if game.paused else ""
    hud = f"Score: {game.score}   Best: {game.best_score}   Mode: {mode_label}{status}"
    draw_centered_text(stdscr, offset_y, hud, board_pixel_w, offset_x, styles["hud"])

    # Board border
    top_y = offset_y + 1
    border_line = "+" + "-" * (game.width * 2) + "+"
    safe_addstr(stdscr, top_y, offset_x, border_line, styles["border"])
    for r in range(game.height):
        safe_addstr(stdscr, top_y + 1 + r, offset_x, "|", styles["border"])
        safe_addstr(stdscr, top_y + 1 + r, offset_x + board_pixel_w - 1, "|", styles["border"])
    safe_addstr(stdscr, top_y + 1 + game.height, offset_x, border_line, styles["border"])

    # Cell glyphs (2 chars wide for square proportions)
    use_color = styles["use_color"]
    head_glyph = ".." if use_color else "@@"
    body_glyph = "  " if use_color else "oo"
    food_glyph = "()" if use_color else "**"

    # Draw food
    if game.food is not None:
        fr, fc = game.food
        safe_addstr(stdscr, top_y + 1 + fr, offset_x + 1 + fc * 2, food_glyph, styles["food"])

    # Draw snake
    for idx, (sr, sc) in enumerate(game.snake):
        glyph = head_glyph if idx == 0 else body_glyph
        attr = styles["head"] if idx == 0 else styles["body"]
        safe_addstr(stdscr, top_y + 1 + sr, offset_x + 1 + sc * 2, glyph, attr)

    # Center overlay for Pause / Game Over / Win
    center_y = top_y + 1 + game.height // 2
    if game.game_over:
        title = "  YOU WIN!  " if game.won else "  GAME OVER  "
        subtitle = f" Score: {game.score} | R: Restart  Q: Quit "
        draw_centered_text(stdscr, center_y - 1, title, board_pixel_w, offset_x, styles["overlay"])
        draw_centered_text(stdscr, center_y + 1, subtitle, board_pixel_w, offset_x, styles["hud"])
    elif game.paused:
        draw_centered_text(stdscr, center_y, "  PAUSED  (Press P or Space)  ", board_pixel_w, offset_x, styles["overlay"])

    # Footer controls hint
    footer = "Arrows/WASD: Move  P: Pause  R: Restart  Q: Quit"
    draw_centered_text(stdscr, top_y + 2 + game.height, footer, board_pixel_w, offset_x)

    stdscr.refresh()


def run(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)
    styles = setup_colors()

    game = SnakeGame()
    last_step = time.monotonic()

    while True:
        # Drain all pending keys for responsive controls.
        while True:
            key = stdscr.getch()
            if key == -1:
                break
            if key in (ord("q"), ord("Q"), 27):  # Q or Esc
                return
            if key in (ord("r"), ord("R")):
                game.reset()
                last_step = time.monotonic()
            elif key in (ord("p"), ord("P"), ord(" ")):
                game.toggle_pause()
                last_step = time.monotonic()
            elif key in KEY_TO_DIR:
                game.queue_direction(KEY_TO_DIR[key])

        now = time.monotonic()
        if now - last_step >= game.step_delay:
            game.step()
            last_step = now

        render(stdscr, game, styles)
        time.sleep(0.015)


def main():
    try:
        curses.wrapper(run)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
