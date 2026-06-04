# Kinetix2

Kinetix2 is Joe's modified version of the Kinetix game from *Code the Classics Volume 2*. This version adds persistent high score tracking and displays the high score table in game.

Original credits:

- Code by Eben Upton and Andrew Gillett
- Graphics by Dan Malone
- Music and sound effects by Allister Brimble
- Source: https://github.com/raspberrypipress/Code-the-Classics-Vol2.git

## Requirements

- Python 3.6 or newer
- Pygame
- Pygame Zero 1.2 or newer

Install Python dependencies:

```sh
python3 -m pip install -r requirements.txt
```

## Run

From this folder:

```sh
./run.sh
```

or:

```sh
python3 -m pgzero kinetix2.py
```

## High Scores

High scores are written to `kinetix_highscores.json` in the first writable location found by `high_scores.py`. You can force a location with:

```sh
KINETIX_HIGHSCORES_PATH=/path/to/kinetix_highscores.json python3 -m pgzero kinetix2.py
```

The high score file is ignored by git so personal scores are not committed.
