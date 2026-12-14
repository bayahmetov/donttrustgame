"""Тесты для game/selector.py."""

import random

from game import selector


def make(scenario_id, category):
    """Короткое сообщение для теста: важны только id и категория."""
    return {"id": scenario_id, "category": category}


def test_empty_list_gives_none():
    assert selector.pick_next([], {"phishing": 3}) is None


def test_without_errors_keeps_original_order():
    scenarios = [make("a", "phishing"), make("b", "social")]
    assert selector.pick_next(scenarios, {})["id"] == "a"


def test_category_with_more_errors_goes_first():
    scenarios = [
        make("a", "phishing"),
        make("b", "social"),
        make("c", "passwords"),
    ]
    errors = {"phishing": 1, "passwords": 4, "social": 2}
    assert selector.pick_next(scenarios, errors)["id"] == "c"


def test_ties_keep_original_order():
    scenarios = [make("a", "social"), make("b", "social")]
    assert selector.pick_next(scenarios, {"social": 2})["id"] == "a"


def test_does_not_change_input():
    scenarios = [make("a", "phishing"), make("b", "social")]
    selector.pick_next(scenarios, {"social": 1})
    assert [s["id"] for s in scenarios] == ["a", "b"]


def test_errors_from_attempts_counts_only_mistakes():
    scenarios = [make("a", "phishing"), make("b", "social")]
    attempts = [
        {"scenario_id": "a", "is_correct": False},
        {"scenario_id": "a", "is_correct": False},
        {"scenario_id": "b", "is_correct": True},
        {"scenario_id": "boss", "is_correct": False},
    ]
    assert selector.errors_from_attempts(attempts, scenarios) == {
        "phishing": 2}


def test_sample_by_category_takes_limit_from_each():
    scenarios = [make(f"p{i}", "phishing") for i in range(5)]
    scenarios += [make("s0", "social")]
    chosen = selector.sample_by_category(scenarios, 3, random.Random(1))
    categories = [s["category"] for s in chosen]
    assert categories.count("phishing") == 3
    assert categories.count("social") == 1


def test_past_errors_bring_weak_topic_first():
    """Режим «Работа над ошибками»: слабая тема приходит первой."""
    scenarios = [make("p", "phishing"), make("s", "social")]
    errors = selector.errors_from_attempts(
        [{"scenario_id": "s", "is_correct": False}], scenarios)
    assert selector.pick_next(scenarios, errors)["id"] == "s"
