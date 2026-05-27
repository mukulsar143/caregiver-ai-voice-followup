import time
from collections import defaultdict, deque


class InMemoryRateLimiter:
    def __init__(self, limit: int, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.bucket: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> bool:
        now = time.time()
        request_log = self.bucket[key]

        while request_log and now - request_log[0] > self.window_seconds:
            request_log.popleft()

        if len(request_log) >= self.limit:
            return False

        request_log.append(now)
        return True
