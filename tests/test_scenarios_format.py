"""Проверка, что все сообщения в data/scenarios.json записаны по формату."""

import json
import re
from pathlib import Path

from game import detector

SCENARIOS_FILE = Path(__file__).parent.parent / "data" / "scenarios.json"
REQUIRED_KEYS = {
    "id", "day", "category", "sender", "text",
    "is_scam", "correct_actions", "damage", "explanation",
}
EXPLANATION_KEYS = {"slang", "text", "real_life"}


def load():
    """Прочитать файл с сообщениями."""
    with open(SCENARIOS_FILE, encoding="utf-8") as file:
        return json.load(file)


def test_file_is_not_empty():
    assert len(load()) > 0


def test_every_scenario_has_all_keys():
    for scenario in load():
        assert REQUIRED_KEYS <= scenario.keys(), scenario.get("id")
        explanation = scenario["explanation"]
        assert EXPLANATION_KEYS <= explanation.keys(), scenario["id"]


def test_ids_are_unique():
    ids = [scenario["id"] for scenario in load()]
    assert len(ids) == len(set(ids))


def test_correct_actions_not_empty():
    for scenario in load():
        assert scenario["correct_actions"], scenario["id"]


def test_days_three_and_four_are_full():
    for day in (3, 4):
        messages = [scenario for scenario in load() if scenario["day"] == day]
        normal = [scenario for scenario in messages if not scenario["is_scam"]]
        assert len(messages) >= 8, day
        assert 2 <= len(normal) <= 3, day


def test_links_in_messages_match_the_detector():
    """Ссылка в мошенническом сообщении не должна быть в белом списке."""
    for scenario in load():
        for url in re.findall(r"https?://\S+", scenario["text"]):
            verdict = detector.check_link(url)["verdict"]
            if scenario["is_scam"]:
                assert verdict != "trusted", scenario["id"]
            else:
                assert verdict != "lookalike", scenario["id"]
