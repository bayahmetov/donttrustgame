"""Проверка текстов дней 1 и 2 и ловушек от разраба. Участник 1."""

from game import detector, engine, storage

CATEGORIES = {1: "phishing", 2: "social"}


def test_days_one_and_two_are_full():
    for day, category in CATEGORIES.items():
        messages = storage.load_scenarios(day)
        normal = [s for s in messages if not s["is_scam"]]
        assert len(messages) >= 8, day
        assert 2 <= len(normal) <= 3, day
        assert {s["category"] for s in messages} == {category}


def test_actions_are_known():
    for day in CATEGORIES:
        for scenario in storage.load_scenarios(day):
            assert set(scenario["correct_actions"]) <= set(engine.ACTIONS)


def test_each_day_has_a_meta_trap():
    for day in CATEGORIES:
        traps = [s for s in storage.load_scenarios(day) if s.get("meta")]
        assert len(traps) == 1, day
        assert traps[0]["is_scam"]


def test_fake_links_are_explained():
    """Хотя бы три сообщения дня 1 ловит проверка Левенштейном."""
    explained = [
        s["id"] for s in storage.load_scenarios(1)
        if detector.explain_links(s["text"])
    ]
    assert len(explained) >= 3


def test_every_scam_accepts_ignore_and_report():
    for scenario in storage.load_all_scenarios():
        if scenario["is_scam"]:
            assert {"ignore", "report"} <= set(scenario["correct_actions"]), \
                scenario["id"]
