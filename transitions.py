import time
import math


class TransitionManager:

    def __init__(self, duration=0.35):
        self.duration = duration
        self._active = False
        self._start = 0.0
        self._from_idx = 0
        self._to_idx = 0

    @property
    def active(self):
        return self._active

    @property
    def from_idx(self):
        return self._from_idx

    @property
    def to_idx(self):
        return self._to_idx

    def start(self, from_idx, to_idx):
        self._from_idx = from_idx
        self._to_idx = to_idx
        self._start = time.monotonic()
        self._active = True

    def update(self):
        if not self._active:
            return 1.0
        elapsed = time.monotonic() - self._start
        t = min(elapsed / self.duration, 1.0)
        t = t * t * (3.0 - 2.0 * t)
        if t >= 1.0:
            self._active = False
            return 1.0
        return t

    @property
    def alpha(self):
        return self.update()

    @property
    def current_idx(self):
        if self._active and self.alpha < 1.0:
            return self._to_idx
        return self._to_idx if not self._active else self._to_idx
