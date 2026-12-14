"""Тесты для game/stats.py."""

import json

import pytest
from matplotlib.figure import Figure

from game import stats, storage


@pytest.fixture
def db(tmp_path):
    """Путь к пустой временной базе."""
    return tmp_path / "test.db"


@pytest.fixture
def scenarios_file(tmp_path):
    """Временный файл с сообщениями трёх категорий."""
    path = tmp_path / "scenarios.json"
    data = [
        {"id": "a", "day": 1, "category": "phishing"},
        {"id": "b", "day": 3, "category": "passwords"},
        {"id": "c", "day": 9, "category": "something_new"},
    ]
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.fixture
def player(db):
    """Игрок с четырьмя ответами: один верный и три ошибки."""
    player = storage.create_player("aidar", "1", db_path=db)
    storage.save_attempt(player["id"], "a", "ignore", True, 10, db_path=db)
    storage.save_attempt(player["id"], "a", "open", False, -20, db_path=db)
    storage.save_attempt(player["id"], "b", "open", False, -30, db_path=db)
    storage.save_attempt(player["id"], "b", "reply", False, -30, db_path=db)
    return player


def test_summary_counts(db, scenarios_file, player):
    summary = stats.get_summary(player["id"], db, scenarios_file)
    assert summary["answers"] == 4
    assert summary["correct"] == 1
    assert summary["accuracy"] == 25
    assert summary["score"] == -70
    assert summary["errors"] == {"Фишинг": 1, "Пароли и 2FA": 2}


def test_summary_without_answers(db, scenarios_file):
    player = storage.create_player("newbie", "1", db_path=db)
    summary = stats.get_summary(player["id"], db, scenarios_file)
    assert summary == {
        "answers": 0, "correct": 0, "accuracy": 0, "score": 0, "errors": {},
    }


def test_summary_unknown_category_and_scenario(db, scenarios_file):
    player = storage.create_player("aidar", "1", db_path=db)
    storage.save_attempt(player["id"], "c", "open", False, db_path=db)
    storage.save_attempt(player["id"], "deleted", "open", False, db_path=db)
    errors = stats.get_summary(player["id"], db, scenarios_file)["errors"]
    assert errors == {"something_new": 1, "Другое": 1}


def test_summary_trap_and_boss_have_their_own_topics(db, scenarios_file):
    player = storage.create_player("aidar", "1", db_path=db)
    storage.save_attempt(player["id"], "trap_bonus", "reply", False, -30,
                         db_path=db)
    storage.save_attempt(player["id"], "boss", "end_code", False, -50,
                         db_path=db)
    errors = stats.get_summary(player["id"], db, scenarios_file)["errors"]
    assert errors == {"Пароли и 2FA": 1, "Босс": 1}


def test_get_attempts_keeps_order(db, player):
    attempts = storage.get_attempts(player["id"], db_path=db)
    assert [attempt["points"] for attempt in attempts] == [10, -20, -30, -30]
    assert attempts[0]["is_correct"] is True


def test_plot_errors_returns_figure_with_bars(db, scenarios_file, player):
    figure = stats.plot_errors(player["id"], db, scenarios_file)
    assert isinstance(figure, Figure)
    assert len(figure.axes[0].patches) == 2


def test_plot_errors_without_errors(db, scenarios_file):
    player = storage.create_player("newbie", "1", db_path=db)
    figure = stats.plot_errors(player["id"], db, scenarios_file)
    assert isinstance(figure, Figure)
    assert len(figure.axes[0].patches) == 0


def test_export_report(db, scenarios_file, player):
    summary = stats.get_summary(player["id"], db, scenarios_file)
    report = stats.export_report("aidar", summary)
    assert "aidar" in report
    assert "Пароли и 2FA: 2" in report
    assert "25%" in report


def test_export_report_without_errors():
    summary = {"answers": 1, "correct": 1, "accuracy": 100, "score": 10,
               "errors": {}}
    assert "ошибок нет" in stats.export_report("aidar", summary)
