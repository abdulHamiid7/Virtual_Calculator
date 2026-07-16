"""
main.py
-------
Virtual AI Calculator
Point your index finger at a button, pinch (thumb + index finger touch)
to "click" it. The calculator panel is docked to the right edge of the
frame so your face and the rest of the camera view stay fully visible.

Controls:
  q       quit
  c       clear the expression
  d       toggle hand-skeleton debug drawing
"""

import time
import cv2

import config
from hand_tracker import HandTracker
from calculator_ui import CalculatorUI


def open_camera():
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open camera index {config.CAMERA_INDEX}. "
            "Try a different CAMERA_INDEX in config.py."
        )
    return cap


def draw_fps(frame, fps):
    text = f"FPS: {fps:.0f}"
    cv2.putText(frame, text, (20, 40), config.FONT, 0.8, (255, 255, 255), 2, cv2.LINE_AA)


def draw_hint(frame, ui):
    hint = "Pinch (thumb + index) over a button to click"
    (tw, _), _ = cv2.getTextSize(hint, config.FONT, 0.6, 1)
    x = ui.panel_x + (ui.panel_w - tw) // 2
    y = ui.panel_y + ui.panel_h + 30
    if y < frame.shape[0] - 10:
        cv2.putText(frame, hint, (x, y), config.FONT, 0.6, config.COLORS["text_secondary"], 1, cv2.LINE_AA)


def main():
    cap = open_camera()
    tracker = HandTracker()

    ret, first_frame = cap.read()
    if not ret:
        raise RuntimeError("Camera opened but returned no frame.")
    h, w = first_frame.shape[:2]

    ui = CalculatorUI(frame_width=w, frame_height=h)

    show_skeleton = True
    was_pinching = False
    prev_time = time.time()

    print("Virtual AI Calculator running — press 'q' in the window to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Warning: failed to read frame from camera.")
            break

        if config.MIRROR_CAMERA:
            frame = cv2.flip(frame, 1)

        frame = tracker.find_hands(frame, draw=show_skeleton)
        points = tracker.get_landmark_pixels(frame.shape)

        fingertip = points[8] if points and 8 in points else None
        is_pinching, pinch_dist, midpoint = tracker.get_pinch_state(points)

        # Register a click only on the rising edge of a pinch (prevents
        # a held pinch from firing the same button repeatedly).
        if is_pinching and not was_pinching:
            ui.try_click(fingertip)
        was_pinching = is_pinching

        frame = ui.draw(frame, fingertip=fingertip, is_pinching=is_pinching)
        draw_hint(frame, ui)

        now = time.time()
        fps = 1.0 / max(now - prev_time, 1e-6)
        prev_time = now
        draw_fps(frame, fps)

        cv2.imshow(config.WINDOW_NAME, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("c"):
            ui.expression = ""
            ui.result = ""
        elif key == ord("d"):
            show_skeleton = not show_skeleton

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
