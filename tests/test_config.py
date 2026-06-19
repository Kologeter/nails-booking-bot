"""Тесты разбора булевых флагов окружения (ENABLE_CALDAV/WEATHER/AI)."""

import pytest

from data.config import _flag


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "Yes", "on", "  on  "])
def test_flag_truthy(monkeypatch, value):
    monkeypatch.setenv("X_FLAG", value)
    assert _flag("X_FLAG") is True


@pytest.mark.parametrize("value", ["0", "false", "no", "off", "", "garbage"])
def test_flag_falsy(monkeypatch, value):
    monkeypatch.setenv("X_FLAG", value)
    assert _flag("X_FLAG") is False


def test_flag_missing_defaults_to_false(monkeypatch):
    monkeypatch.delenv("X_FLAG", raising=False)
    assert _flag("X_FLAG") is False
