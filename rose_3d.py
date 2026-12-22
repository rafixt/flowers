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
import termios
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
            flower_y = rows * 0.38
            scale = min(cols * 0.37, rows * 0.68)
            rot = t * 0.35

            # Stem: thicker, longer, gentle swirl. Leaves: filled shapes.
            for i in range(90):
                pr = i / 89
                y = flower_y + scale * 0.30 + pr * rows * 0.34
                x = cx + math.sin(pr * 4.5 + t * 0.8) * 2.0 * pr
                put(x - 0.5, y, "│", (35, 160, 85))
                put(x + 0.5, y, "│", (45, 185, 100))
                for leaf_side, leaf_at in ((-1, 0.38), (1, 0.62)):
                    d = (pr - leaf_at) / 0.20
                    if abs(d) < 1:
                        width = math.sqrt(1 - d * d) * min(7, cols * 0.15)
                        for k in range(int(width)):
                            put(x + leaf_side * (1 + k),
                                y - k * 0.32, "●", (45, 190, 105))

            # Rose head: layered petals with wavy edges, dark spiral
            # centre, lighter outer petals. Drawn ring by ring.
            rings = 26
            for ring in range(rings, 0, -1):
                frac = ring / rings
                if frac > bloom:
                    continue
                steps = max(10, int(150 * frac))
                petals_n = 5 + int((1 - frac) * 4)
                for i in range(steps):
                    ang = i / steps * math.tau + rot * (0.4 + frac)
                    wave = math.cos(ang * petals_n + frac * 9)
                    if wave < -0.72 and frac > 0.55:
                        continue
                    r = frac * (0.86 + 0.14 * wave)
                    x = cx + math.cos(ang) * r * scale
                    y = flower_y + math.sin(ang) * r * scale * 0.50 \
                        - (1 - frac) * scale * 0.10
                    shade = 0.10 + 0.80 * frac + 0.22 * wave
                    colour = gradient(stops, shade)
                    put(x, y, "●" if frac > 0.45 else "·", colour)
            # Tight dark spiral in the middle.
            for i in range(140):
                frac = i / 140
                ang = frac * math.tau * 3.2 + rot
                r = frac * scale * 0.16 * bloom
                put(cx + math.cos(ang) * r,
                    flower_y - scale * 0.08 + math.sin(ang) * r * 0.5,
                    "●", gradient(stops, 0.08 + frac * 0.25))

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
