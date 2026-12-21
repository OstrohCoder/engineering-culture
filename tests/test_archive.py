from types import SimpleNamespace

import pytest

from app import archive


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture()
def clock(monkeypatch):
    fake = FakeClock()
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=fake))
    return fake


def test_average_is_returned_on_every_third_call(clock):
    window = archive.RecentWindow()

    results = [window.observe(10), window.observe(20), window.observe(30)]

    assert results == [None, None, 15.0]


def test_window_after_rotation_keeps_accumulating(clock):
    window = archive.RecentWindow()
    clock.now = archive.WINDOW_SECONDS + 1

    results = [window.observe(value) for value in (1, 2, 3, 4, 5, 6)]

    assert results == [None, None, 1.5, None, None, 3.0]


def test_empty_window_on_sample_call_returns_none(clock):
    window = archive.RecentWindow()
    window.observe(5)
    window.observe(5)
    clock.now = archive.WINDOW_SECONDS + 1

    assert window.observe(5) is None
