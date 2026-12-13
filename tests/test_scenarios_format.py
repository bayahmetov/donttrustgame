"""Проверка, что все сообщения в data/scenarios.json записаны по формату."""

import json
from pathlib import Path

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
        assert EXPLANATION_KEYS <= scenario["explanation"].keys(), scenario["id"]


def test_ids_are_unique():
    ids = [scenario["id"] for scenario in load()]
    assert len(ids) == len(set(ids))


def test_correct_actions_not_empty():
    for scenario in load():
        assert scenario["correct_actions"], scenario["id"]
