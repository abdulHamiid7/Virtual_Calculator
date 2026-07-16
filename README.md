# Virtual AI Calculator

A hand-gesture calculator: point at a button with your index finger and
pinch (touch thumb + index finger together) to "click" it — no mouse,
no keyboard, no touchscreen.

The calculator panel is docked to the **right edge** of the frame, so it
never covers your face — the rest of the camera view stays fully visible.

## How it works

- **MediaPipe Hands** tracks 21 landmarks on your hand in real time.
- Your **index fingertip** (landmark 8) acts as the cursor.
- A **pinch** — thumb tip (landmark 4) within ~38px of the index
  fingertip — counts as a click. Clicks only fire on the *start* of a
  pinch (not while held), so you won't spam a button by holding the
  pinch.
- A short cooldown (0.45s) between accepted clicks avoids accidental
  double-taps.
- Expressions are evaluated with a restricted, safe evaluator — only
  digits, `+ - * / ( ) .` are ever allowed through, so nothing besides
  arithmetic can run.

## Project structure

```
virtual_calculator/
├── main.py            # camera loop, glue code, keyboard shortcuts
├── hand_tracker.py     # MediaPipe wrapper: landmarks + pinch detection
├── calculator_ui.py    # button layout, rendering, safe expression eval
├── config.py           # all tunable settings (colors, sizes, thresholds)
├── requirements.txt
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
python main.py
```

Requires a working webcam. On first run, MediaPipe will download its hand
landmark model automatically (needs an internet connection once).

## Controls

| Key | Action |
|-----|--------|
| `q` | Quit |
| `c` | Clear the expression |
| `d` | Toggle the hand-skeleton debug overlay |

## Gesture cheat sheet

1. Hold your hand up so it's visible to the camera.
2. Move your index finger over a button — it highlights with a blue
   outline when hovered.
3. Pinch thumb + index finger together to click it. The cursor dot turns
   green while pinching.
4. `=` evaluates the expression, `C` clears, `DEL` removes the last
   character.

## Customizing

Everything visual/behavioral lives in `config.py`:

- `PANEL_WIDTH`, `PANEL_SIDE_MARGIN` — panel size/position (keep these
  reasonable if you want the panel to stay clear of the face area).
- `PINCH_THRESHOLD_PX` — increase if pinches aren't registering,
  decrease if clicks fire too easily.
- `CLICK_COOLDOWN_SEC` — time between accepted clicks.
- `COLORS` — full theme palette (currently a dark glass-morphism look).
- `BUTTON_LAYOUT` / `BUTTON_TYPES` — change the calculator's key layout.

## Known limitations

- Single-hand tracking only (`MAX_HANDS = 1` in `config.py`) — raise
  this if you want two-hand support, though only the first detected
  hand drives the cursor.
- Works best with decent, even lighting; low light reduces MediaPipe's
  landmark accuracy.
- The safe evaluator supports `+ - * / ( ) .` only — no exponents,
  square roots, or memory functions in this version.
- If your webcam isn't index `0`, change `CAMERA_INDEX` in `config.py`
  (try `1`, `2`, etc.).
