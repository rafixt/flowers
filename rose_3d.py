#!/usr/bin/env python3
"""
3D Rose - Termux edition.

A glowing particle rose blooms from a bud into a full flower while
rotating, with a swirling stem and floating particles - drawn with
coloured dots in the terminal.

    python rose_3d.py
    python rose_3d.py --color purple

No packages needed - pure Python. Stop with Ctrl + C.

"""

import argparse
import math
import random
import shutil
import sys
import time

FPS = 24
PALETTES = {
    "red": [(120, 10, 40), (200, 30, 70), (255, 80, 120), (255, 170, 200)],
    "pink": [(160, 40, 110), (230, 90, 170), (255, 150, 210), (255, 215, 240)],
    "purple": [(70, 30, 140), (130, 70, 220), (190, 130, 255), (230, 210, 255)],
    "yellow": [(150, 100, 10), (230, 170, 30), (255, 215, 80), (255, 245, 190)],
}

def gradient(stops, p):
    p = max(0.0, min(0.999, p)) * (len(stops) - 1)
    i = int(p)
    f = p - i
    a, b = stops[i], stops[i + 1]
    return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))

def main():
    ap = argparse.ArgumentParser(description="Blooming 3D rose in Termux")
    ap.add_argument("--color", choices=sorted(PALETTES), default="red")
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--duration", type=float, default=0,
                    help="stop after this many seconds (0 = loop)")
    ap.add_argument("--frames", type=int, default=0,
                    help="show only this many frames (for testing)")
    args = ap.parse_args()
    stops = PALETTES[args.color]

    term = shutil.get_terminal_size((80, 24))
    cols, rows = term.columns, term.lines
    rng = random.Random(3)
    # Petal particles in a phyllotaxis spiral.
    petals = []
    total = 900
    for i in range(total):
        frac = i / total
        angle = i * 2.39996                      # golden angle
        radius = math.sqrt(frac)
        petals.append((angle, radius, frac))
    motes = [(rng.random(), rng.random(), rng.uniform(0.2, 0.7))
             for _ in range(50)]

    out = sys.stdout.buffer
    is_tty = sys.stdout.isatty()
    frame_no = 0
    try:
        if is_tty:
            out.write(b"\033[?1049h\033[?25l")
        start = time.monotonic()
        while True:
            t = time.monotonic() - start
            cycle = t % 16.0
            bloom = max(0.0, min(1.0, cycle / 7.0))
            bloom = 1 - (1 - bloom) ** 2
            if cycle > 14:
                bloom *= max(0.0, (16 - cycle) / 2)
            grid = [[" "] * cols for _ in range(rows)]
            colours = [[None] * cols for _ in range(rows)]

            def put(x, y, ch, colour):
                ix, iy = int(round(x)), int(round(y))
                if 0 <= ix < cols and 0 <= iy < rows:
                    grid[iy][ix] = ch
                    colours[iy][ix] = colour

            cx = cols / 2
            flower_y = rows * 0.36
            scale = min(cols * 0.40, rows * 0.85)
            rot = t * 0.55

            # Stem with a gentle swirl, plus two leaves.
            for i in range(60):
                p = i / 59
                y = flower_y + 2 + p * rows * 0.52
                x = cx + math.sin(p * 5 + t * 0.8) * 2.2 * p
                put(x, y, "│", (40, 170, 90))
                if 0.35 < p < 0.75:
                    leaf = math.sin((p - 0.35) / 0.4 * math.pi)
                    for s in range(int(leaf * 7)):
                        put(x - s, y - s * 0.35, "·", (50, 200, 110))
                        put(x + s, y - s * 0.35 + 2, "·", (40, 180, 95))

            # Rose head: particles sorted back-to-front.
            drawn = []
            for angle, radius, frac in petals:
                if frac > bloom:
                    continue
                open_r = radius * (0.25 + 0.75 * bloom)
                a = angle + rot
                # Cup shape: centre sits higher, edges curl down.
                lift = (1 - radius) * 0.55 - radius * radius * 0.35
                x = cx + math.cos(a) * open_r * scale
                y = flower_y + math.sin(a) * open_r * scale * 0.42 \
                    - lift * scale * 0.35
                depth = math.sin(a)
                drawn.append((depth, x, y, frac, radius))
            drawn.sort()
            for depth, x, y, frac, radius in drawn:
                shade = 0.35 + 0.65 * frac
                colour = gradient(stops, shade)
                put(x, y, "●" if radius > 0.55 else "·", colour)

            # Floating motes.
            for mx, my, speed in motes:
                y = ((my - t * speed * 0.03) % 1.0) * rows
                put(mx * cols + math.sin(t + mx * 9), y, "·",
                    (255, 190, 215))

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
