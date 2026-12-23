# Termux Flowers 🌹

Flower animations that run live inside Termux. Pure Python — nothing
to install.

## Files

| File | What it does |
|---|---|
| `rose_3d.py` | A glowing particle rose blooms from a bud into a full flower while rotating, with a swirling stem and floating particles |
| `ice_flower.py` | A crystal blooms into an ice flower on a frozen lake |
| `flame_lily.py` | Two sparks weave a burning bouquet |
| `higanbana.py` | Red spider lilies made of points, swaying |
| `couple_rose.py` | Two silhouettes face each other with a rose between them: flash, neon outline trace, gradient fill wave, shimmer, and a quote |
| `garden.py` | Moonlit garden grows from seeds with fireflies |
| `bouquet_3d.py` | Roses and tulips in wrapping paper with a bow |
| `rose_dust.py` | A rose blooms from swirling dust |

## Install (once)

```bash
pkg update
pkg upgrade -y
pkg install git python
git clone https://github.com/rafixt/flowers.git
cd flowers
```

## How to run

```bash
python rose_3d.py
python rose_dust.py
python bouquet_3d.py
python garden.py
python higanbana.py
python flame_lily.py
python ice_flower.py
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
