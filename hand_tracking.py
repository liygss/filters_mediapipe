import math
import numpy as np
from collections import deque

WRIST = 0
THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20

FINGER_TIPS = [THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
FINGER_MCPS = [THUMB_MCP, INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP]
FINGER_NAMES = ["thumb", "index", "middle", "ring", "pinky"]

# PIP joints (used for curl angle detection, thumb uses IP)
FINGER_PIPS = [THUMB_IP, INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP]
# MCP joints for angle reference
FINGER_MCP_JOINTS = [THUMB_MCP, INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP]


def _dist(lm, i, j, w, h):
    a = np.array([lm[i].x * w, lm[i].y * h])
    b = np.array([lm[j].x * w, lm[j].y * h])
    return np.linalg.norm(a - b)


def _angle_between(lm, a, b, c, w, h):
    va = np.array([lm[a].x * w - lm[b].x * w, lm[a].y * h - lm[b].y * h])
    vc = np.array([lm[c].x * w - lm[b].x * w, lm[c].y * h - lm[b].y * h])
    cos_angle = np.dot(va, vc) / (np.linalg.norm(va) * np.linalg.norm(vc) + 1e-6)
    return math.degrees(math.acos(np.clip(cos_angle, -1.0, 1.0)))


def get_finger_curls(hand_landmarks, w, h):
    lm = hand_landmarks.landmark
    curls = {}
    for name, tip, pip, mcp in zip(
        FINGER_NAMES, FINGER_TIPS, FINGER_PIPS, FINGER_MCP_JOINTS
    ):
        angle = _angle_between(lm, tip, pip, mcp, w, h)
        curl = np.clip(1.0 - (angle / 180.0), 0.0, 1.0)
        curls[name] = curl
    return curls


def get_extended_fingers(hand_landmarks, w, h):
    lm = hand_landmarks.landmark
    curls = get_finger_curls(hand_landmarks, w, h)
    return {
        name: curls[name] < 0.35
        for name in FINGER_NAMES
    }


def is_pinching(hand_landmarks, w, h, threshold=None):
    lm = hand_landmarks.landmark
    dist = _dist(lm, THUMB_TIP, INDEX_TIP, w, h)
    if threshold is not None:
        return dist < threshold
    palm_size = _dist(lm, WRIST, MIDDLE_MCP, w, h)
    return dist < palm_size * 0.25


def is_fist(hand_landmarks, w, h):
    curls = get_finger_curls(hand_landmarks, w, h)
    closed_count = sum(1 for name in ["index", "middle", "ring", "pinky"] if curls[name] > 0.5)
    return closed_count >= 3


def is_pointing(hand_landmarks, w, h):
    ext = get_extended_fingers(hand_landmarks, w, h)
    return ext["index"] and not ext["middle"] and not ext["ring"] and not ext["pinky"]


def is_open_palm(hand_landmarks, w, h):
    ext = get_extended_fingers(hand_landmarks, w, h)
    return all(ext[name] for name in ["index", "middle", "ring", "pinky"])


def get_gesture_name(hand_landmarks, w, h):
    if is_pinching(hand_landmarks, w, h):
        return "Pinch"
    if is_fist(hand_landmarks, w, h):
        return "Fist"
    if is_pointing(hand_landmarks, w, h):
        return "Point"
    if is_open_palm(hand_landmarks, w, h):
        return "Open Palm"
    return "Neutral"


class LandmarkSmoother:
    def __init__(self, history_len=5):
        self.history_len = history_len
        self._hands: dict[int, deque] = {}

    def smooth(self, hand_id, landmarks, w, h):
        if hand_id not in self._hands:
            self._hands[hand_id] = deque(maxlen=self.history_len)

        pts = []
        for lm in landmarks.landmark:
            pts.append((lm.x * w, lm.y * h))
        self._hands[hand_id].append(pts)

        avg_pts = []
        history = self._hands[hand_id]
        for i in range(len(pts)):
            sx = sum(h_[i][0] for h_ in history) / len(history)
            sy = sum(h_[i][1] for h_ in history) / len(history)
            avg_pts.append((sx / w, sy / h))
        return avg_pts

    def cleanup(self, active_ids: set):
        dead = [k for k in self._hands if k not in active_ids]
        for k in dead:
            del self._hands[k]
