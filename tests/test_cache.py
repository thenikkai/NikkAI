import time
import pytest
from nikkai.utils.cache import SimpleCache


class TestSimpleCache:
    def test_set_and_get(self):
        c = SimpleCache(ttl=60)
        c.set("k", "v")
        assert c.get("k") == "v"

    def test_missing_key_none(self):
        assert SimpleCache(ttl=60).get("x") is None

    def test_expired_returns_none(self):
        c = SimpleCache(ttl=1)
        c.set("k", "v")
        time.sleep(1.1)
        assert c.get("k") is None

    def test_clear(self):
        c = SimpleCache(ttl=60)
        c.set("a", 1); c.set("b", 2)
        c.clear()
        assert len(c) == 0

    def test_max_size_evicts(self):
        c = SimpleCache(ttl=60, max_size=2)
        c.set("a", 1); time.sleep(0.01)
        c.set("b", 2); c.set("c", 3)
        assert len(c) == 2
        assert c.get("a") is None

    def test_overwrite_updates(self):
        c = SimpleCache(ttl=60)
        c.set("k", "old"); c.set("k", "new")
        assert c.get("k") == "new"

    def test_len_correct(self):
        c = SimpleCache(ttl=60)
        assert len(c) == 0
        c.set("x", 1)
        assert len(c) == 1
