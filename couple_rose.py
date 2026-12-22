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
import time

FPS = 24
QUOTE = "Code With Love"

def inside_person(x, y, side):
    """Silhouette test in normalised coords; side = -1 left, +1 right."""
    # Head
    if (x - side * 0.34) ** 2 + (y + 0.42) ** 2 < 0.16 ** 2:
        return True
    # Hair bun / cap bump
    if (x - side * 0.46) ** 2 + (y + 0.52) ** 2 < 0.09 ** 2:
        return True
    # Shoulders and body: a widening shape below the head.
    if y > -0.28:
        width = 0.14 + (y + 0.28) * 0.55
        centre = side * (0.36 + (y + 0.28) * 0.22)
        if abs(x - centre) < width:
            return True
    return False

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
            cx, cy = cols / 2, rows / 2
            scale = min(cols * 0.46, rows * 1.05)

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
                        base = (120 + int(90 * wave), 50, 170)
                        grid[iy][ix] = "█"
                        colours[iy][ix] = tuple(int(c * shimmer) for c in base)

            # The rose between them.
            if cycle > 5:
                bloom = min(1.0, (cycle - 5) / 2.5)
                for i in range(260):
                    frac = i / 260
                    if frac > bloom:
                        continue
                    a = i * 2.39996 + t * 0.7
                    r = math.sqrt(frac) * scale * 0.20
                    x = cx + math.cos(a) * r
                    y = cy + rows * 0.10 + math.sin(a) * r * 0.45 \
                        - (1 - math.sqrt(frac)) * 2
                    ix, iy = int(round(x)), int(round(y))
                    if 0 <= ix < cols and 0 <= iy < rows:
                        grid[iy][ix] = "●"
                        colours[iy][ix] = (255, 60 + int(120 * frac), 130)
                for i in range(12):
                    iy = int(cy + rows * 0.10 + 2 + i * 0.7)
                    if iy < rows:
                        grid[iy][int(cx)] = "│"
                        colours[iy][int(cx)] = (50, 190, 100)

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
                        grid[rows - 3][x0 + i] = ch
                        colours[rows - 3][x0 + i] = (255, 190, 225)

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
        if is_tty:
            out.write(b"\033[?25h\033[?1049l")
            out.flush()
    return 0

if __name__ == "__main__":
    sys.exit(main())
