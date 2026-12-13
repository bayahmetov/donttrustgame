"""Тесты для game/storage.py."""

import json
import sqlite3

import pytest

from game import storage


@pytest.fixture
def db(tmp_path):
    """Путь к пустой временной базе."""
    return tmp_path / "test.db"


@pytest.fixture
def scenarios_file(tmp_path):
    """Временный файл с тремя сообщениями."""
    path = tmp_path / "scenarios.json"
    data = [
        {"id": "d1_001", "day": 1},
        {"id": "d1_002", "day": 1},
        {"id": "d2_001", "day": 2},
    ]
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# --- load_scenarios ---

def test_load_scenarios_returns_only_that_day(scenarios_file):
    result = storage.load_scenarios(1, path=scenarios_file)
    assert [scenario["id"] for scenario in result] == ["d1_001", "d1_002"]


def test_load_scenarios_empty_day(scenarios_file):
    assert storage.load_scenarios(5, path=scenarios_file) == []


def test_load_scenarios_missing_file(tmp_path):
    with pytest.raises(storage.StorageError):
        storage.load_scenarios(1, path=tmp_path / "no_such_file.json")


def test_load_scenarios_broken_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("[{это не json", encoding="utf-8")
    with pytest.raises(storage.StorageError):
        storage.load_scenarios(1, path=path)


def test_load_scenarios_not_a_list(tmp_path):
    path = tmp_path / "dict.json"
    path.write_text('{"day": 1}', encoding="utf-8")
    with pytest.raises(storage.StorageError):
        storage.load_scenarios(1, path=path)


def test_load_scenarios_day_must_be_int(scenarios_file):
    with pytest.raises(ValueError):
        storage.load_scenarios("1", path=scenarios_file)


def test_real_scenarios_file_loads():
    assert len(storage.load_scenarios(1)) >= 1


# --- create_player ---

def test_create_player_returns_id_and_nick(db):
    player = storage.create_player("  aidar  ", "qwerty", db_path=db)
    assert player["nick"] == "aidar"
    assert isinstance(player["id"], int)


def test_create_player_duplicate_nick(db):
    storage.create_player("aidar", "qwerty", db_path=db)
    with pytest.raises(ValueError):
        storage.create_player("aidar", "another", db_path=db)


@pytest.mark.parametrize("nick", ["", "  ", "ab", "a" * 21, None])
def test_create_player_bad_nick(db, nick):
    with pytest.raises(ValueError):
        storage.create_player(nick, "qwerty", db_path=db)


@pytest.mark.parametrize("password", ["", None])
def test_create_player_empty_password(db, password):
    with pytest.raises(ValueError):
        storage.create_player("aidar", password, db_path=db)


def test_password_is_not_stored_as_text(db):
    storage.create_player("aidar", "qwerty", db_path=db)
    connection = sqlite3.connect(db)
    row = connection.execute("SELECT * FROM players").fetchone()
    connection.close()
    assert "qwerty" not in row
    assert b"qwerty" not in row


def test_same_password_gives_different_hashes(db):
    storage.create_player("aidar", "qwerty", db_path=db)
    storage.create_player("yerassyl", "qwerty", db_path=db)
    connection = sqlite3.connect(db)
    hashes = connection.execute("SELECT password_hash FROM players").fetchall()
    connection.close()
    assert hashes[0] != hashes[1]


# --- check_login ---

def test_check_login_correct_password(db):
    created = storage.create_player("aidar", "qwerty", db_path=db)
    assert storage.check_login("aidar", "qwerty", db_path=db) == created


def test_check_login_wrong_password(db):
    storage.create_player("aidar", "qwerty", db_path=db)
    assert storage.check_login("aidar", "QWERTY", db_path=db) is None


def test_check_login_unknown_nick(db):
    assert storage.check_login("nobody", "qwerty", db_path=db) is None


# --- save_attempt и get_leaderboard ---

def test_leaderboard_empty(db):
    assert storage.get_leaderboard(db_path=db) == []


def test_leaderboard_sorted_by_score(db):
    first = storage.create_player("aidar", "1", db_path=db)
    second = storage.create_player("yerassyl", "1", db_path=db)
    storage.save_attempt(first["id"], "d1_001", "open", False, -5, db_path=db)
    storage.save_attempt(first["id"], "d1_002", "ignore", True, 10, db_path=db)
    storage.save_attempt(second["id"], "d1_001", "report", True, 10,
                         db_path=db)
    assert storage.get_leaderboard(db_path=db) == [
        {"nick": "yerassyl", "score": 10, "answers": 1},
        {"nick": "aidar", "score": 5, "answers": 2},
    ]


def test_leaderboard_shows_player_without_answers(db):
    storage.create_player("aidar", "1", db_path=db)
    assert storage.get_leaderboard(db_path=db) == [
        {"nick": "aidar", "score": 0, "answers": 0}
    ]


def test_leaderboard_limit(db):
    for number in range(5):
        storage.create_player(f"player{number}", "1", db_path=db)
    assert len(storage.get_leaderboard(limit=3, db_path=db)) == 3


def test_save_attempt_unknown_player(db):
    with pytest.raises(ValueError):
        storage.save_attempt(999, "d1_001", "open", False, db_path=db)


def test_broken_database_file(tmp_path):
    path = tmp_path / "broken.db"
    path.write_text("это не база", encoding="utf-8")
    with pytest.raises(storage.StorageError):
        storage.get_leaderboard(db_path=path)
