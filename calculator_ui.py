"""
calculator_ui.py
-----------------
Everything about drawing the glass-panel calculator and handling button
logic. No hand-tracking code lives here — main.py feeds this module a
fingertip position and a pinch flag, and this module figures out what
happened.
"""

import re
import time
import cv2
import numpy as np

import config


# ---------------------------------------------------------------------------
# Safe expression evaluation (no eval() on arbitrary input)
# ---------------------------------------------------------------------------
_ALLOWED_CHARS = re.compile(r"^[0-9+\-*/(). ]*$")


def safe_evaluate(expression: str):
    """Evaluates a restricted arithmetic expression. Returns (ok, result_str)."""
    if not expression:
        return False, ""
    if not _ALLOWED_CHARS.match(expression):
        return False, "Error"
    try:
        # eval with no builtins/names available -> only arithmetic can run
        value = eval(expression, {"__builtins__": None}, {})
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        return True, str(value)
    except ZeroDivisionError:
        return False, "Div/0 Error"
    except Exception:
        return False, "Error"


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def draw_rounded_rect(img, top_left, bottom_right, color, radius=16, thickness=-1):
    x1, y1 = top_left
    x2, y2 = bottom_right
    r = radius

    if thickness < 0:
        cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, -1)
        cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, -1)
        for cx, cy in [(x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)]:
            cv2.circle(img, (cx, cy), r, color, -1)
    else:
        cv2.line(img, (x1 + r, y1), (x2 - r, y1), color, thickness)
        cv2.line(img, (x1 + r, y2), (x2 - r, y2), color, thickness)
        cv2.line(img, (x1, y1 + r), (x1, y2 - r), color, thickness)
        cv2.line(img, (x2, y1 + r), (x2, y2 - r), color, thickness)
        cv2.ellipse(img, (x1 + r, y1 + r), (r, r), 180, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - r, y1 + r), (r, r), 270, 0, 90, color, thickness)
        cv2.ellipse(img, (x1 + r, y2 - r), (r, r), 90, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - r, y2 - r), (r, r), 0, 0, 90, color, thickness)


class Button:
    def __init__(self, label, x, y, w, h, btn_type="digit"):
        self.label = label
        self.x, self.y, self.w, self.h = x, y, w, h
        self.type = btn_type
        self.press_until = 0.0  # timestamp until which we show a "pressed" flash

    def contains(self, point):
        if point is None:
            return False
        px, py = point
        return self.x <= px <= self.x + self.w and self.y <= py <= self.y + self.h

    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

    def flash(self):
        self.press_until = time.time() + 0.15

    def is_flashing(self):
        return time.time() < self.press_until


class CalculatorUI:
    def __init__(self, frame_width, frame_height):
        self.frame_w = frame_width
        self.frame_h = frame_height

        self.panel_x = frame_width - config.PANEL_WIDTH - config.PANEL_SIDE_MARGIN
        self.panel_y = config.PANEL_TOP_MARGIN
        self.panel_w = config.PANEL_WIDTH
        # panel height = display + grid
        rows = config.GRID_ROWS
        gap = config.BUTTON_GAP
        btn_h = 70
        self.panel_h = (
            config.DISPLAY_HEIGHT
            + gap
            + rows * btn_h
            + (rows - 1) * gap
            + gap * 2
        )

        self.expression = ""
        self.result = ""
        self.last_click_time = 0.0

        self.buttons = self._build_buttons(btn_h)

    # -- layout ------------------------------------------------------------
    def _build_buttons(self, btn_h):
        buttons = []
        cols = config.GRID_COLS
        gap = config.BUTTON_GAP
        grid_top = self.panel_y + config.DISPLAY_HEIGHT + gap * 2
        grid_left = self.panel_x + gap
        btn_w = (self.panel_w - gap * (cols + 1)) // cols

        for row_idx, row in enumerate(config.BUTTON_LAYOUT):
            for col_idx, label in enumerate(row):
                bx = grid_left + col_idx * (btn_w + gap)
                by = grid_top + row_idx * (btn_h + gap)
                btn_type = config.BUTTON_TYPES.get(label, "digit")
                buttons.append(Button(label, bx, by, btn_w, btn_h, btn_type))
        return buttons

    # -- interaction ---------------------------------------------------------
    def hovered_button(self, fingertip):
        for b in self.buttons:
            if b.contains(fingertip):
                return b
        return None

    def try_click(self, fingertip):
        """Call every frame with the current fingertip pos + pinch flag
        handled by caller (caller checks pinch edge before calling)."""
        now = time.time()
        if now - self.last_click_time < config.CLICK_COOLDOWN_SEC:
            return None
        btn = self.hovered_button(fingertip)
        if btn is None:
            return None
        self.last_click_time = now
        btn.flash()
        self._apply(btn)
        return btn

    def _apply(self, btn: Button):
        label, btype = btn.label, btn.type
        if btype == "clear":
            self.expression = ""
            self.result = ""
        elif btype == "backspace":
            self.expression = self.expression[:-1]
        elif btype == "equals":
            ok, res = safe_evaluate(self.expression)
            self.result = res
            if ok:
                self.expression = res
        else:
            self.expression += label

    # -- drawing -------------------------------------------------------------
    def draw(self, frame, fingertip=None, is_pinching=False):
        overlay = frame.copy()
        draw_rounded_rect(
            overlay,
            (self.panel_x, self.panel_y),
            (self.panel_x + self.panel_w, self.panel_y + self.panel_h),
            config.COLORS["panel_bg"],
            radius=22,
        )
        cv2.addWeighted(
            overlay, config.COLORS["panel_alpha"], frame, 1 - config.COLORS["panel_alpha"], 0, frame
        )
        draw_rounded_rect(
            frame,
            (self.panel_x, self.panel_y),
            (self.panel_x + self.panel_w, self.panel_y + self.panel_h),
            config.COLORS["button_border"],
            radius=22,
            thickness=2,
        )

        self._draw_display(frame)

        hovered = self.hovered_button(fingertip) if fingertip else None
        for b in self.buttons:
            self._draw_button(frame, b, hovered is b, is_pinching and hovered is b)

        if fingertip:
            cursor_color = config.COLORS["cursor_pinch"] if is_pinching else config.COLORS["cursor_idle"]
            cv2.circle(frame, fingertip, 12, cursor_color, -1)
            cv2.circle(frame, fingertip, 16, (30, 30, 30), 2)

        return frame

    def _draw_display(self, frame):
        gap = config.BUTTON_GAP
        dx1 = self.panel_x + gap
        dy1 = self.panel_y + gap
        dx2 = self.panel_x + self.panel_w - gap
        dy2 = dy1 + config.DISPLAY_HEIGHT - gap
        draw_rounded_rect(frame, (dx1, dy1), (dx2, dy2), config.COLORS["display_bg"], radius=14)

        expr_text = self.expression if self.expression else "0"
        (tw, th), _ = cv2.getTextSize(expr_text, config.FONT, 0.9, 2)
        while tw > (dx2 - dx1 - 24) and len(expr_text) > 6:
            expr_text = expr_text[-(len(expr_text) - 4):]
            (tw, th), _ = cv2.getTextSize(expr_text, config.FONT, 0.9, 2)
        cv2.putText(
            frame, expr_text, (dx2 - tw - 16, dy1 + 42),
            config.FONT, 0.9, config.COLORS["text_secondary"], 2, cv2.LINE_AA,
        )

        result_text = self.result if self.result else ""
        if result_text:
            (rtw, rth), _ = cv2.getTextSize(result_text, config.FONT, 1.1, 3)
            cv2.putText(
                frame, result_text, (dx2 - rtw - 16, dy2 - 12),
                config.FONT, 1.1, config.COLORS["text_primary"], 3, cv2.LINE_AA,
            )

    def _draw_button(self, frame, btn: Button, is_hovered, is_pressed):
        if btn.type == "equals":
            bg = config.COLORS["equals_hover"] if (is_hovered or btn.is_flashing()) else config.COLORS["equals_bg"]
        elif btn.type in ("op", "paren"):
            bg = config.COLORS["op_button_hover"] if (is_hovered or btn.is_flashing()) else config.COLORS["op_button_bg"]
        else:
            bg = config.COLORS["button_bg_hover"] if (is_hovered or btn.is_flashing()) else config.COLORS["button_bg"]

        if btn.is_flashing():
            bg = config.COLORS["button_bg_press"]

        draw_rounded_rect(frame, (btn.x, btn.y), (btn.x + btn.w, btn.y + btn.h), bg, radius=12)
        if is_hovered:
            draw_rounded_rect(
                frame, (btn.x, btn.y), (btn.x + btn.w, btn.y + btn.h),
                config.COLORS["accent"], radius=12, thickness=2,
            )

        (tw, th), _ = cv2.getTextSize(btn.label, config.FONT, 0.9, 2)
        tx = btn.x + (btn.w - tw) // 2
        ty = btn.y + (btn.h + th) // 2
        cv2.putText(frame, btn.label, (tx, ty), config.FONT, 0.9, config.COLORS["text_primary"], 2, cv2.LINE_AA)
