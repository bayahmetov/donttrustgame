"""Тесты для game/traps.py."""

import pytest

from game import traps

EXPLANATION_KEYS = {"slang", "text", "real_life"}


@pytest.mark.parametrize("typed", ["qwerty", "что угодно", " 1 "])
def test_bonus_trap_catches_any_input(typed):
    result = traps.check_bonus_trap(typed)
    assert result["caught"] is True
    assert result["points"] < 0
    assert EXPLANATION_KEYS <= result["explanation"].keys()


@pytest.mark.parametrize("typed", ["", "   ", None])
def test_bonus_trap_rewards_closing_the_window(typed):
    result = traps.check_bonus_trap(typed)
    assert result["caught"] is False
    assert result["points"] > 0


def test_review_weak_password():
    review = traps.review_password("123456")
    assert review["seconds"] == 0
    assert "меньше секунды" in review["text"]
    assert EXPLANATION_KEYS <= review.keys()


def test_review_strong_password():
    review = traps.review_password("Zebra-Lampa-42-Oblako!")
    assert "сейф" in review["slang"]


def test_review_does_not_contain_the_password():
    password = "MoySekret2026"
    review = traps.review_password(password)
    assert all(password not in str(value) for value in review.values())


def test_review_empty_password():
    with pytest.raises(ValueError):
        traps.review_password("")
