import cv2
import numpy as np
import mediapipe as mp

from hand_tracking import INDEX_TIP, THUMB_TIP
from geometry import portal_width, ClosingGestureDetector, paint_filter_in_polygon, _render_glow_border
from filters import FILTROS, FILTER_NAMES
from transitions import TransitionManager
from ui import UIOverlay

mp_hands_style = mp.solutions.hands


def _draw_hand(frame, hand_landmarks, w, h, color):
    lm = hand_landmarks.landmark
    connections = mp_hands_style.HAND_CONNECTIONS
    for start, end in connections:
        x1, y1 = int(lm[start].x * w), int(lm[start].y * h)
        x2, y2 = int(lm[end].x * w), int(lm[end].y * h)
        cv2.line(frame, (x1, y1), (x2, y2), color, 2, cv2.LINE_AA)
    for i, point in enumerate(lm):
        px, py = int(point.x * w), int(point.y * h)
        if i in (INDEX_TIP, THUMB_TIP):
            cv2.circle(frame, (px, py), 8, (0, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(frame, (px, py), 8, (255, 255, 255), 2, cv2.LINE_AA)
        else:
            cv2.circle(frame, (px, py), 4, color, -1, cv2.LINE_AA)
            cv2.circle(frame, (px, py), 4, (255, 255, 255), 1, cv2.LINE_AA)


def main():
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        max_num_hands=2,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError(
            "No se pudo abrir la camara. Revisa el indice de camara o los permisos."
        )

    filtro_index = 0
    closing_detector = ClosingGestureDetector()
    transition = TransitionManager(duration=0.35)
    ui = UIOverlay()

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        left_hand = None
        right_hand = None

        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(
                results.multi_hand_landmarks, results.multi_handedness
            ):
                raw_label = handedness.classification[0].label
                label = "Right" if raw_label == "Left" else "Left"
                if label == "Left":
                    left_hand = hand_landmarks
                else:
                    right_hand = hand_landmarks

        if left_hand is not None:
            _draw_hand(frame, left_hand, w, h, (80, 200, 255))
        if right_hand is not None:
            _draw_hand(frame, right_hand, w, h, (80, 255, 160))

        if left_hand is not None and right_hand is not None:
            lm_left = left_hand.landmark
            lm_right = right_hand.landmark

            p1 = (lm_left[INDEX_TIP].x * w, lm_left[INDEX_TIP].y * h)
            p2 = (lm_left[THUMB_TIP].x * w, lm_left[THUMB_TIP].y * h)
            p3 = (lm_right[INDEX_TIP].x * w, lm_right[INDEX_TIP].y * h)
            p4 = (lm_right[THUMB_TIP].x * w, lm_right[THUMB_TIP].y * h)

            width = portal_width(p1, p2, p3, p4)

            if closing_detector.update(width, w):
                new_index = (filtro_index + 1) % len(FILTROS)
                transition.start(filtro_index, new_index)
                ui.show_filter_name(FILTER_NAMES[new_index])
                filtro_index = new_index

            full_polygon = np.array([p1, p3, p4, p2], dtype=np.int32)

            if transition.active:
                alpha = transition.alpha
                from_idx = transition.from_idx
                to_idx = transition.to_idx
                frame_copy = frame.copy()
                paint_filter_in_polygon(frame, full_polygon, FILTROS[from_idx])
                paint_filter_in_polygon(frame_copy, full_polygon, FILTROS[to_idx])
                x, y, bw, bh = cv2.boundingRect(full_polygon)
                x, y = max(x, 0), max(y, 0)
                bw = min(bw, w - x)
                bh = min(bh, h - y)
                if bw > 1 and bh > 1:
                    roi_a = frame[y:y + bh, x:x + bw]
                    roi_b = frame_copy[y:y + bh, x:x + bw]
                    blended = cv2.addWeighted(roi_a, 1.0 - alpha, roi_b, alpha, 0)
                    mask = np.zeros((h, w), dtype=np.uint8)
                    cv2.fillPoly(mask, [full_polygon], 255)
                    mask_roi = mask[y:y + bh, x:x + bw]
                    mask_3ch = cv2.cvtColor(mask_roi, cv2.COLOR_GRAY2BGR).astype(np.float32) / 255.0
                    bg_roi = roi_a.copy()
                    final = (blended * mask_3ch + bg_roi * (1.0 - mask_3ch)).astype(np.uint8)
                    frame[y:y + bh, x:x + bw] = final
                frame = _render_glow_border(frame, full_polygon)
            else:
                paint_filter_in_polygon(frame, full_polygon, FILTROS[filtro_index])
                frame = _render_glow_border(frame, full_polygon)

        frame = ui.render(frame, filtro_index, len(FILTROS))

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break

        cv2.imshow(" ", frame)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
