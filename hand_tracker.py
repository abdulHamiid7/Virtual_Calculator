"""
hand_tracker.py
---------------
Thin wrapper around MediaPipe Hands that exposes just what the calculator
needs: fingertip positions and a simple pinch (thumb+index) detector.
"""

import math
import cv2
import mediapipe as mp

import config


class HandTracker:
    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._mp_draw = mp.solutions.drawing_utils
        self._mp_styles = mp.solutions.drawing_styles

        self.hands = self._mp_hands.Hands(
            max_num_hands=config.MAX_HANDS,
            min_detection_confidence=config.DETECTION_CONFIDENCE,
            min_tracking_confidence=config.TRACKING_CONFIDENCE,
        )

        self.results = None

    def find_hands(self, frame, draw=True):
        """Runs detection on a BGR frame and optionally draws the skeleton."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        self.results = self.hands.process(rgb)

        if draw and self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                self._mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self._mp_hands.HAND_CONNECTIONS,
                    self._mp_styles.get_default_hand_landmarks_style(),
                    self._mp_styles.get_default_hand_connections_style(),
                )
        return frame

    def get_landmark_pixels(self, frame_shape, hand_index=0):
        """Returns a dict {landmark_id: (x, y)} in pixel coords, or None."""
        if not self.results or not self.results.multi_hand_landmarks:
            return None
        if hand_index >= len(self.results.multi_hand_landmarks):
            return None

        h, w = frame_shape[:2]
        hand = self.results.multi_hand_landmarks[hand_index]
        points = {}
        for idx, lm in enumerate(hand.landmark):
            points[idx] = (int(lm.x * w), int(lm.y * h))
        return points

    @staticmethod
    def distance(p1, p2):
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    def get_pinch_state(self, points):
        """
        Given a landmark-pixel dict, returns (is_pinching, pinch_distance,
        midpoint_between_thumb_and_index).
        Landmark 4 = thumb tip, 8 = index fingertip.
        """
        if points is None or 4 not in points or 8 not in points:
            return False, None, None

        thumb_tip = points[4]
        index_tip = points[8]
        dist = self.distance(thumb_tip, index_tip)
        midpoint = (
            (thumb_tip[0] + index_tip[0]) // 2,
            (thumb_tip[1] + index_tip[1]) // 2,
        )
        is_pinching = dist < config.PINCH_THRESHOLD_PX
        return is_pinching, dist, midpoint

    def close(self):
        self.hands.close()
