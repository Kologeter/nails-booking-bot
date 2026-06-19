"""Тесты построения путей к медиа/ics-файлам (только композиция Path, без обращения к ФС)."""

import asyncio

import get_path


def run(coro):
    return asyncio.run(coro)


def test_get_path_prices_portfolio():
    p = run(get_path.get_path_prices("a.png", "portfolio"))
    assert p.parts[-3:] == ("media", "portfolio", "a.png")


def test_get_path_prices_price_default():
    p = run(get_path.get_path_prices("b.png", "price"))
    assert p.parts[-3:] == ("media", "price", "b.png")


def test_get_path_without_price_modes():
    assert run(get_path.get_path_without_price("portfolio")).name == "portfolio"
    assert run(get_path.get_path_without_price("media")).name == "price"


def test_get_path_to_ics_files():
    assert run(get_path.get_path_to_ics_files()).name == "ico_files"
