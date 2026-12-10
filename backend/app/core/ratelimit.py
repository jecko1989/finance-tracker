"""Limite ai tentativi di login falliti (in memoria, finestra scorrevole, thread-safe).

Conta solo i fallimenti: un login riuscito azzera la chiave. Sufficiente per un'istanza
singola del backend (ponytail: con piu' processi serve uno store condiviso, es. Redis).
"""
import threading
import time
from collections import defaultdict, deque


class FailureLimiter:
    def __init__(self, limit: int, window_seconds: float) -> None:
        self.limit = limit
        self.window = window_seconds
        self._fails: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def blocked(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            bucket = self._fails[key]
            while bucket and now - bucket[0] > self.window:
                bucket.popleft()
            if not bucket:
                self._fails.pop(key, None)  # niente chiavi vuote che crescono all'infinito
            return len(bucket) >= self.limit

    def fail(self, key: str) -> None:
        with self._lock:
            self._fails[key].append(time.monotonic())

    def reset(self, key: str) -> None:
        with self._lock:
            self._fails.pop(key, None)
