"""The highest-value test suite in the repo (docs/09 P3) — this is the code
most likely to be exercised by a hostile demo environment."""
import time

import pytest

from app.providers.keypool import KeyPool, KeyState


def make_pool(n=3, **kwargs) -> KeyPool:
    return KeyPool([f"key-{i}" for i in range(n)], **kwargs)


def test_round_robin_across_healthy_keys():
    pool = make_pool(3)
    seen = [pool.acquire().index for _ in range(6)]
    assert seen == [1, 2, 3, 1, 2, 3]


def test_quota_error_cools_down_the_key_and_rotation_continues():
    pool = make_pool(2, base_cooldown_seconds=60)
    slot1 = pool.acquire()
    pool.report_quota_exceeded(slot1)
    assert slot1.state == KeyState.COOLING

    # The pool must keep serving from the remaining healthy key, invisibly.
    next_slot = pool.acquire()
    assert next_slot.index == 2
    assert pool.usable_count() == 1


def test_transient_failures_below_threshold_stay_degraded_not_cooling():
    pool = make_pool(1, failures_before_cooldown=3)
    slot = pool.acquire()
    pool.report_transient_failure(slot, "timeout")
    assert slot.state == KeyState.DEGRADED
    assert pool.usable_count() == 1  # still usable


def test_transient_failures_at_threshold_enter_cooldown():
    pool = make_pool(1, failures_before_cooldown=2)
    slot = pool.acquire()
    pool.report_transient_failure(slot, "timeout")
    pool.report_transient_failure(slot, "timeout")
    assert slot.state == KeyState.COOLING
    assert pool.usable_count() == 0


def test_invalid_key_is_disabled_permanently_and_never_reselected():
    pool = make_pool(2)
    slot1 = pool.acquire()
    pool.report_invalid(slot1, "401 invalid api key")
    assert slot1.state == KeyState.DISABLED

    picks = {pool.acquire().index for _ in range(4)}
    assert picks == {2}  # never key 1 again


def test_cooldown_recovers_after_expiry():
    pool = make_pool(1, base_cooldown_seconds=0)  # instant expiry for the test
    slot = pool.acquire()
    pool.report_quota_exceeded(slot)
    assert slot.state == KeyState.COOLING
    time.sleep(0.01)
    assert pool.usable_count() == 1  # reconciled back to healthy


def test_success_resets_failure_count():
    pool = make_pool(1, failures_before_cooldown=3)
    slot = pool.acquire()
    pool.report_transient_failure(slot, "timeout")
    pool.report_success(slot)
    assert slot.consecutive_failures == 0
    assert slot.state == KeyState.HEALTHY


def test_all_keys_exhausted_raises_runtime_error():
    pool = make_pool(1, failures_before_cooldown=1)
    slot = pool.acquire()
    pool.report_quota_exceeded(slot)
    with pytest.raises(RuntimeError):
        pool.acquire()


def test_empty_pool_does_not_crash_construction():
    pool = KeyPool([])
    assert pool.usable_count() == 0
    with pytest.raises(RuntimeError):
        pool.acquire()


def test_health_never_exposes_raw_key_values():
    pool = make_pool(2)
    health = pool.health()
    serialized = str(health)
    assert "key-0" not in serialized
    assert "key-1" not in serialized
    assert all("index" in h and "state" in h for h in health)
