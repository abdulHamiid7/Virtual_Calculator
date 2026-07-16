"""
config.py
---------
Central place for every tunable setting in the Virtual Calculator app.
Change values here instead of hunting through the rest of the code.
"""

# ---------------------------------------------------------------------------
# Camera / window
# ---------------------------------------------------------------------------
CAMERA_INDEX = 0
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
WINDOW_NAME = "Virtual AI Calculator"
MIRROR_CAMERA = True          # flip horizontally so movement feels natural

# ---------------------------------------------------------------------------
# Layout — the calculator panel is pinned to the RIGHT edge of the frame so
# the center/left of the frame (where a user's face usually sits) is always
# left completely uncovered.
# ---------------------------------------------------------------------------
PANEL_WIDTH = 400
PANEL_TOP_MARGIN = 40
PANEL_SIDE_MARGIN = 30          # gap from the right edge of the frame

GRID_COLS = 4
GRID_ROWS = 5
BUTTON_GAP = 12
DISPLAY_HEIGHT = 110             # height of the expression / result readout

# ---------------------------------------------------------------------------
# Hand tracking (MediaPipe)
# ---------------------------------------------------------------------------
MAX_HANDS = 1
DETECTION_CONFIDENCE = 0.7
TRACKING_CONFIDENCE = 0.7

# Pinch = thumb tip (landmark 4) close to index tip (landmark 8)
PINCH_THRESHOLD_PX = 38          # distance below this counts as a pinch
CLICK_COOLDOWN_SEC = 0.45        # min time between two accepted clicks

# ---------------------------------------------------------------------------
# Theme — soft dark glass-morphism look
# ---------------------------------------------------------------------------
COLORS = {
    "panel_bg": (28, 24, 22),        # BGR
    "panel_alpha": 0.55,             # transparency of the panel background
    "button_bg": (58, 48, 44),
    "button_bg_hover": (90, 70, 60),
    "button_bg_press": (60, 190, 120),
    "button_border": (110, 95, 88),
    "op_button_bg": (70, 60, 130),
    "op_button_hover": (100, 85, 175),
    "equals_bg": (60, 160, 90),
    "equals_hover": (70, 200, 115),
    "text_primary": (245, 245, 245),
    "text_secondary": (170, 170, 170),
    "display_bg": (18, 15, 14),
    "cursor_idle": (255, 255, 255),
    "cursor_pinch": (60, 220, 130),
    "accent": (60, 190, 255),
    "error": (60, 60, 235),
}

FONT = 0  # cv2.FONT_HERSHEY_SIMPLEX (kept as int to avoid importing cv2 here)

# ---------------------------------------------------------------------------
# Button layout definition: label + type
# type: "digit" | "op" | "equals" | "clear" | "backspace" | "paren"
# ---------------------------------------------------------------------------
BUTTON_LAYOUT = [
    ["C", "(", ")", "DEL"],
    ["7", "8", "9", "/"],
    ["4", "5", "6", "*"],
    ["1", "2", "3", "-"],
    ["0", ".", "=", "+"],
]

BUTTON_TYPES = {
    "C": "clear",
    "DEL": "backspace",
    "(": "paren",
    ")": "paren",
    "=": "equals",
    "+": "op",
    "-": "op",
    "*": "op",
    "/": "op",
}
