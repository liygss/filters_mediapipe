import time
import cv2


class UIOverlay:

    def __init__(self):
        self._filter_name = ""
        self._name_start = 0.0
        self._name_duration = 1.8

    def show_filter_name(self, name):
        self._filter_name = name
        self._name_start = time.monotonic()

    def render(self, frame, filter_index, total_filters):
        h, w = frame.shape[:2]
        self._render_counter(frame, filter_index, total_filters, w)
        self._render_filter_name(frame, w, h)
        return frame

    def _render_counter(self, frame, index, total, w):
        text = f"{index + 1}/{total}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        scale = 0.7
        thickness = 2
        (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
        x = w - tw - 20
        y = th + 20
        cv2.putText(frame, text, (x, y), font, scale, (0, 0, 0), thickness + 2, cv2.LINE_AA)
        cv2.putText(frame, text, (x, y), font, scale, (255, 255, 255), thickness, cv2.LINE_AA)

    def _render_filter_name(self, frame, w, h):
        elapsed = time.monotonic() - self._name_start
        if elapsed > self._name_duration:
            return
        t = elapsed / self._name_duration
        if t < 0.15:
            alpha = t / 0.15
        elif t > 0.7:
            alpha = max(0.0, (1.0 - t) / 0.3)
        else:
            alpha = 1.0
        if alpha <= 0:
            return
        text = self._filter_name
        font = cv2.FONT_HERSHEY_SIMPLEX
        scale = 1.2
        thickness = 3
        (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
        tx = (w - tw) // 2
        ty = h - 60
        overlay = frame.copy()
        cv2.putText(overlay, text, (tx, ty), font, scale, (0, 0, 0), thickness + 3, cv2.LINE_AA)
        cv2.putText(overlay, text, (tx, ty), font, scale, (255, 255, 255), thickness, cv2.LINE_AA)
        cv2.addWeighted(overlay, alpha, frame, 1.0 - alpha, 0, frame)
