"""Per-user sliding-window rate limiter for code execution endpoints."""

import math
import time
from collections import deque
from typing import Literal

ExecutionMode = Literal["run", "submit"]
DEFAULT_LIMITS: dict[ExecutionMode, tuple[int, float]] = {
    "run": (10, 60.0),
    "submit": (3, 60.0),
}


class SlidingWindowLimiter:
    """In-memory per-user sliding-window rate limiter."""

    def __init__(
        self,
        limits: dict[ExecutionMode, tuple[int, float]] | None = None,
    ) -> None:
        self._limits = limits or dict(DEFAULT_LIMITS)
        self._events: dict[tuple[int, ExecutionMode], deque[float]] = {}

    def check_and_record(self, user_id: int, mode: ExecutionMode) -> int | None:
        """Return Retry-After seconds if rate limit exceeded, else record hit and return None."""
        max_requests, window_sec = self._limits[mode]
        now = time.monotonic()
        cutoff = now - window_sec
        bucket = self._events.setdefault((user_id, mode), deque())
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= max_requests:
            retry_after = max(1, math.ceil(bucket[0] + window_sec - now))
            return retry_after
        bucket.append(now)
        return None


_default_limiter = SlidingWindowLimiter()


def get_rate_limiter() -> SlidingWindowLimiter:
    """Dependency returning the default sliding-window rate limiter."""
    return _default_limiter
