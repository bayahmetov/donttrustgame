"""База SQLite и загрузка сообщений из JSON. Участник 2."""

import hashlib
import hmac
import json
import os
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
SCENARIOS_FILE = DATA_DIR / "scenarios.json"
DB_FILE = DATA_DIR / "game.db"

HASH_ROUNDS = 100_000
MIN_NICK_LENGTH = 3
MAX_NICK_LENGTH = 20

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nick TEXT NOT NULL UNIQUE,
    salt BLOB NOT NULL,
    password_hash BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id INTEGER NOT NULL REFERENCES players(id),
    scenario_id TEXT NOT NULL,
    action TEXT NOT NULL,
    is_correct INTEGER NOT NULL,
    points INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class StorageError(Exception):
    """Не получилось прочитать файл с сообщениями или базу."""


def load_all_scenarios(path=SCENARIOS_FILE):
    """Вернуть все сообщения из data/scenarios.json.

    Если файла нет или он испорчен, будет StorageError.
    """
    try:
        with open(path, encoding="utf-8") as file:
            scenarios = json.load(file)
    except FileNotFoundError:
        raise StorageError(f"Не найден файл с сообщениями: {path}")
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise StorageError(f"Файл с сообщениями испорчен: {error}")
    if not isinstance(scenarios, list):
        raise StorageError("В файле с сообщениями должен быть список")
    return [scenario for scenario in scenarios if isinstance(scenario, dict)]


def load_scenarios(day, path=SCENARIOS_FILE):
    """Вернуть список сообщений указанного дня.

    Если на этот день сообщений нет, вернётся пустой список.
    """
    if not isinstance(day, int):
        raise ValueError("Номер дня должен быть целым числом")
    return [
        scenario for scenario in load_all_scenarios(path)
        if scenario.get("day") == day
    ]


def create_player(nick, password, db_path=DB_FILE):
    """Создать игрока и вернуть словарь с его id и ником.

    Пароль хранится только хешем с солью.
    Если ник занят или данные пустые, будет ValueError.
    """
    nick = _clean_nick(nick)
    if not isinstance(password, str) or password == "":
        raise ValueError("Пароль не может быть пустым")
    salt = os.urandom(16)
    password_hash = _hash_password(password, salt)
    connection = _connect(db_path)
    try:
        cursor = connection.execute(
            "INSERT INTO players (nick, salt, password_hash) "
            "VALUES (?, ?, ?)",
            (nick, salt, password_hash),
        )
        connection.commit()
        return {"id": cursor.lastrowid, "nick": nick}
    except sqlite3.IntegrityError:
        raise ValueError(f"Ник «{nick}» уже занят")
    except sqlite3.Error as error:
        raise StorageError(f"Ошибка базы: {error}")
    finally:
        connection.close()


def check_login(nick, password, db_path=DB_FILE):
    """Проверить ник и пароль. Вернуть игрока или None, если не подошло."""
    if not isinstance(nick, str) or not isinstance(password, str):
        return None
    rows = _select(
        "SELECT id, nick, salt, password_hash FROM players WHERE nick = ?",
        (nick.strip(),),
        db_path,
    )
    if not rows:
        return None
    player_id, saved_nick, salt, saved_hash = rows[0]
    # compare_digest сравнивает так, что по времени ответа нельзя понять,
    # сколько первых байт хеша совпало.
    if not hmac.compare_digest(_hash_password(password, salt), saved_hash):
        return None
    return {"id": player_id, "nick": saved_nick}


def save_attempt(player_id, scenario_id, action, is_correct, points=0,
                 db_path=DB_FILE):
    """Сохранить ответ игрока на сообщение.

    points — сколько очков игрок получил (или потерял) за этот ответ.
    Если такого игрока нет, будет ValueError.
    """
    connection = _connect(db_path)
    try:
        connection.execute(
            "INSERT INTO attempts "
            "(player_id, scenario_id, action, is_correct, points) "
            "VALUES (?, ?, ?, ?, ?)",
            (player_id, scenario_id, action, int(bool(is_correct)), points),
        )
        connection.commit()
    except sqlite3.IntegrityError:
        raise ValueError(f"Игрока с id {player_id} нет в базе")
    except sqlite3.Error as error:
        raise StorageError(f"Ошибка базы: {error}")
    finally:
        connection.close()


def get_attempts(player_id, db_path=DB_FILE):
    """Вернуть все ответы игрока по порядку: список словарей."""
    rows = _select(
        "SELECT scenario_id, action, is_correct, points "
        "FROM attempts WHERE player_id = ? ORDER BY id",
        (player_id,),
        db_path,
    )
    attempts = []
    for scenario_id, action, is_correct, points in rows:
        attempts.append({
            "scenario_id": scenario_id,
            "action": action,
            "is_correct": bool(is_correct),
            "points": points,
        })
    return attempts


def get_leaderboard(limit=10, db_path=DB_FILE):
    """Вернуть лучших игроков: список словарей, сначала больше очков.

    В каждом словаре: nick, score (сумма очков), answers (сколько ответов).
    Если игроков нет, вернётся пустой список.
    """
    # LEFT JOIN оставляет в таблице и тех игроков, у кого ещё нет ответов.
    query = """
        SELECT players.nick,
               COALESCE(SUM(attempts.points), 0) AS score,
               COUNT(attempts.id) AS answers
        FROM players
        LEFT JOIN attempts ON attempts.player_id = players.id
        GROUP BY players.id
        ORDER BY score DESC, players.nick ASC
        LIMIT ?
    """
    leaders = []
    for nick, score, answers in _select(query, (limit,), db_path):
        leaders.append({"nick": nick, "score": score, "answers": answers})
    return leaders


def _connect(db_path):
    """Открыть базу и создать таблицы, если их ещё нет."""
    try:
        connection = sqlite3.connect(db_path)
    except sqlite3.Error as error:
        raise StorageError(f"Не открылась база: {error}")
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(CREATE_TABLES)
    except sqlite3.Error as error:
        connection.close()
        raise StorageError(f"Ошибка базы: {error}")
    return connection


def _select(query, values, db_path):
    """Выполнить запрос на чтение и вернуть все строки результата."""
    connection = _connect(db_path)
    try:
        return connection.execute(query, values).fetchall()
    except sqlite3.Error as error:
        raise StorageError(f"Ошибка базы: {error}")
    finally:
        connection.close()


def _hash_password(password, salt):
    """Превратить пароль и соль в хеш."""
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, HASH_ROUNDS
    )


def _clean_nick(nick):
    """Убрать пробелы по краям и проверить длину ника."""
    if not isinstance(nick, str):
        raise ValueError("Ник должен быть строкой")
    nick = nick.strip()
    if len(nick) < MIN_NICK_LENGTH or len(nick) > MAX_NICK_LENGTH:
        raise ValueError(
            f"Ник должен быть от {MIN_NICK_LENGTH} "
            f"до {MAX_NICK_LENGTH} символов"
        )
    return nick
