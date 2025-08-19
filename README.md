## Snake Game (Pygame)

### Setup

1. Create a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Run

```bash
python game.py
```

At launch, choose a difficulty:

- 1: Easy — small grid
- 2: Medium — medium grid
- 3: Hard — current size grid (default)

You can also switch difficulties in-game with keys 1/2/3 (the game will restart).

### Controls

- Arrow Keys or WASD to move
- P to pause
- R to restart
- Esc to quit

### Notes

- The snake grows by 1 for every apple eaten and speeds up slightly.
- The grid is visible; the head is slightly brighter than the body.

