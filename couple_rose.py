#!/usr/bin/env python3
"""
Couple Rose - Termux edition.

Two silhouettes face each other with a rose between them: a flash,
the outlines are traced in neon, a gradient wave fills them, they
shimmer, and a quote appears underneath.

    python couple_rose.py
    python couple_rose.py --quote "Code With Love"

No packages needed - pure Python. Stop with Ctrl + C.

"""

import argparse
import math
import random
import shutil
import sys
import termios
import time

FPS = 24
QUOTE = "Code With Love"

def inside_person(x, y, side):
    """Head-and-shoulders silhouette; side = -1 left, +1 right."""
    hx = side * 0.36
    # Head: round, slightly taller than wide.
    if ((x - hx) / 0.19) ** 2 + ((y + 0.52) / 0.26) ** 2 < 1:
        return True
    # Hair bun on the outer side.
    if ((x - side * 0.50) / 0.085) ** 2 + ((y + 0.60) / 0.11) ** 2 < 1:
        return True
    # Neck.
    if abs(x - hx) < 0.06 and -0.30 < y < -0.12:
        return True
    # Shoulders: a wide shallow ellipse, cut off at the chest.
    if ((x - side * 0.42) / 0.30) ** 2 + ((y - 0.08) / 0.32) ** 2 < 1 \
            and y > -0.18:
        return True
    return False



def draw_signature(out):
    """White RAFIxT box in the bottom-right corner."""
    term = shutil.get_terminal_size((80, 24))
    box = ["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]
    x = max(1, term.columns - len(box[0]))
    y = max(1, term.lines - 3)
    seq = "".join(
        f"\033[{y + i};{x}H\033[38;2;255;255;255m{line}"
        for i, line in enumerate(box))
    out.write((seq + "\033[0m").encode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description="Couple and rose in Termux")
    ap.add_argument("--quote", default=QUOTE)
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--duration", type=float, default=0,
                    help="stop after this many seconds (0 = loop)")
    ap.add_argument("--frames", type=int, default=0,
                    help="show only this many frames (for testing)")
    args = ap.parse_args()

    term = shutil.get_terminal_size((80, 24))
    cols, rows = term.columns, term.lines
    rng = random.Random(9)
    stars = [(rng.random(), rng.random(), rng.random()) for _ in range(70)]

    out = sys.stdout.buffer
    is_tty = sys.stdout.isatty()
    saved_tty = None
    if is_tty:
        try:
            saved_tty = termios.tcgetattr(sys.stdin.fileno())
            attrs = termios.tcgetattr(sys.stdin.fileno())
            attrs[3] &= ~termios.ECHO
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, attrs)
        except Exception:
            saved_tty = None
    frame_no = 0
    try:
        if is_tty:
            out.write(b"\033[?1049h\033[?25l")
        start = time.monotonic()
        while True:
            t = time.monotonic() - start
            cycle = t % 14.0
            grid = [[" "] * cols for _ in range(rows)]
            colours = [[None] * cols for _ in range(rows)]
            cx, cy = cols / 2, rows * 0.46
            scale = min(cols * 0.48, rows * 0.95)

            flash = max(0.0, 1 - cycle / 0.5) if cycle < 0.5 else 0
            trace = max(0.0, min(1.0, (cycle - 0.4) / 3.0))
            fill = max(0.0, min(1.0, (cycle - 3.2) / 3.5))

            for sx, sy, tw in stars:
                ix, iy = int(sx * cols), int(sy * rows)
                if math.sin(t * 2 + tw * 8) > 0:
                    grid[iy][ix] = "."
                    colours[iy][ix] = (100, 100, 160)

            for iy in range(rows):
                for ix in range(cols):
                    nx = (ix - cx) / scale
                    ny = (iy - cy) / (scale * 0.52)
                    if abs(nx) > 1 or abs(ny) > 1:
                        continue
                    inside = inside_person(nx, ny, -1) or inside_person(nx, ny, 1)
                    if not inside:
                        continue
                    # Edge cells are traced first.
                    edge = not (inside_person(nx + 0.03, ny, -1)
                                or inside_person(nx + 0.03, ny, 1)) \
                        or not (inside_person(nx, ny + 0.05, -1)
                                or inside_person(nx, ny + 0.05, 1))
                    wave = (ny + 1) / 2
                    if edge and wave <= trace:
                        grid[iy][ix] = "●"
                        colours[iy][ix] = (255, 110, 190)
                    elif wave <= fill:
                        shimmer = 0.75 + 0.25 * math.sin(t * 3 + nx * 6 + ny * 4)
                        base = (55 + int(45 * wave), 30, 95 + int(40 * wave))
                        grid[iy][ix] = "▓"
                        colours[iy][ix] = tuple(int(c * shimmer) for c in base)

            # The rose between them: layered petals, spiral centre.
            if cycle > 5:
                bloom = min(1.0, (cycle - 5) / 2.5)
                rose_y = cy + rows * 0.17
                rose_r = min(cols * 0.14, 8) * bloom
                for ring in range(12, 0, -1):
                    frac = ring / 12
                    steps = max(8, int(70 * frac))
                    for i in range(steps):
                        ang = i / steps * math.tau + t * 0.4
                        wave = math.cos(ang * 5 + frac * 8)
                        r = frac * (0.88 + 0.12 * wave) * rose_r
                        ix = int(round(cx + math.cos(ang) * r))
                        iy = int(round(rose_y + math.sin(ang) * r * 0.52))
                        if 0 <= ix < cols and 0 <= iy < rows:
                            grid[iy][ix] = "●"
                            colours[iy][ix] = (200 + int(55 * frac),
                                               40 + int(90 * frac), 110)
                for i in range(60):
                    frac = i / 60
                    ang = frac * math.tau * 3 + t * 0.4
                    r = frac * rose_r * 0.35
                    ix = int(round(cx + math.cos(ang) * r))
                    iy = int(round(rose_y - 1 + math.sin(ang) * r * 0.5))
                    if 0 <= ix < cols and 0 <= iy < rows:
                        grid[iy][ix] = "●"
                        colours[iy][ix] = (150, 25, 70)
                # Sepals, stem and a leaf.
                for dx in (-3, -2, 2, 3):
                    ix, iy = int(cx + dx), int(rose_y + rose_r * 0.52)
                    if 0 <= ix < cols and 0 <= iy < rows:
                        grid[iy][ix] = "●"
                        colours[iy][ix] = (45, 185, 100)
                for i in range(14):
                    iy = int(rose_y + rose_r * 0.52 + 1 + i)
                    if iy < rows:
                        grid[iy][int(cx)] = "│"
                        colours[iy][int(cx)] = (45, 185, 100)
                        if 4 < i < 10:
                            for k in range(1, 6 - abs(i - 7)):
                                if int(cx) + k < cols:
                                    grid[iy][int(cx) + k] = "●"
                                    colours[iy][int(cx) + k] = (45, 190, 105)

            if flash:
                for iy in range(rows):
                    for ix in range(cols):
                        if grid[iy][ix] == " ":
                            grid[iy][ix] = "·"
                            v = int(120 * flash)
                            colours[iy][ix] = (v, v, v + 40)

            if cycle > 9:
                text = args.quote
                x0 = int(cx - len(text) / 2)
                for i, ch in enumerate(text):
                    if 0 <= x0 + i < cols:
                        grid[int(rows * 0.74)][x0 + i] = ch
                        colours[int(rows * 0.74)][x0 + i] = (255, 190, 225)

            lines = []
            for y in range(rows):
                parts, last = [], None
                for x in range(cols):
                    c = colours[y][x]
                    if c and grid[y][x] != " ":
                        esc = f"\033[38;2;{c[0]};{c[1]};{c[2]}m"
                        if esc != last:
                            parts.append(esc)
                            last = esc
                    parts.append(grid[y][x])
                parts.append("\033[0m")
                lines.append("".join(parts))
            if is_tty:
                out.write(b"\033[H")
            out.write("\r\n".join(lines).encode())
            if is_tty:
                draw_signature(out)
            if not is_tty:
                out.write(b"\n")
            out.flush()
            frame_no += 1
            if args.frames and frame_no >= args.frames:
                break
            if args.duration and t >= args.duration:
                break
            delay = start + frame_no / args.fps - time.monotonic()
            if delay > 0:
                time.sleep(delay)
    except KeyboardInterrupt:
        pass
    finally:
        if saved_tty is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, saved_tty)
        if is_tty:
            out.write(b"\033[?25h\033[?1049l")
            out.flush()
    return 0

if __name__ == "__main__":
    sys.exit(main())
