# Termux Flowers 🌹

Flower animations that run live inside Termux. Pure Python — nothing
to install.

## Files

| File | What it does |
|---|---|
| `rose_3d.py` | A glowing particle rose blooms from a bud into a full flower while rotating, with a swirling stem and floating particles |
| `couple_rose.py` | Two silhouettes face each other with a rose between them: flash, neon outline trace, gradient fill wave, shimmer, and a quote |

## Install (once)

```bash
pkg update
pkg upgrade -y
pkg install git python
git clone https://github.com/rafixt/termux-flowers.git
cd termux-flowers
```

## How to run

```bash
python rose_3d.py
python couple_rose.py
```

Stop with **Ctrl + C**. For the best look, shrink the Termux font
(pinch to zoom out) and use a dark background.

## Options

```bash
python rose_3d.py --color purple     # red, pink, purple or yellow
python rose_3d.py --duration 16      # stop after 16 seconds
python couple_rose.py --quote "Code With Love"
python couple_rose.py --duration 14
```
