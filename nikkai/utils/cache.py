from __future__ import annotations

import os
import time
from typing import Any, Optional


class SimpleCache:
    def __init__(self, ttl: Optional[int] = None, max_size: int = 1000) -> None:
        self._ttl = ttl or int(os.getenv("CACHE_TTL", "300"))
        self._max_size = max_size
        self._store: dict[str, tuple[Any, float]] = {}

    def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, ts = entry
        if time.time() - ts > self._ttl:
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        if len(self._store) >= self._max_size:
            oldest = min(self._store.items(), key=lambda x: x[1][1])
            del self._store[oldest[0]]
        self._store[key] = (value, time.time())

    def clear(self) -> None:
        self._store.clear()

    def __len__(self) -> int:
        return len(self._store)
