"""Тесты для game/engine.py."""

import pytest

from game import engine

PLAYER = {"id": 1, "nick": "tester"}
EXPLANATION = {"slang": "s", "text": "t", "real_life": "r"}


def scam(scenario_id="scam", damage=20, category="phishing"):
    """Мошенническое сообщение: верно игнорить или жаловаться."""
    return {
        "id": scenario_id, "category": category, "is_scam": True,
        "correct_actions": ["ignore", "report"], "damage": damage,
        "explanation": EXPLANATION,
    }


def normal(scenario_id="ok", damage=5, category="phishing"):
    """Нормальное сообщение: верно открыть."""
    return {
        "id": scenario_id, "category": category, "is_scam": False,
        "correct_actions": ["open"], "damage": damage,
        "explanation": EXPLANATION,
    }


def play(game, action):
    """Взять следующее сообщение и ответить на него."""
    game.next_scenario()
    return game.answer(action)


def test_new_session_starts_full():
    game = engine.GameSession(PLAYER, [scam()])
    assert game.hp == engine.START_HP
    assert game.score == 0
    assert not game.is_over()


def test_correct_answer_gives_points():
    game = engine.GameSession(PLAYER, [scam()])
    result = play(game, "report")
    assert result["is_correct"] is True
    assert result["points"] == engine.CORRECT_POINTS
    assert game.hp == engine.START_HP


def test_caught_on_scam_loses_hp_and_points():
    game = engine.GameSession(PLAYER, [scam(damage=25)])
    result = play(game, "open")
    assert result["caught"] is True
    assert game.hp == engine.START_HP - 25
    assert game.score == -25


def test_normal_marked_as_scam_loses_points_not_hp():
    game = engine.GameSession(PLAYER, [normal(damage=5)])
    result = play(game, "report")
    assert result["is_correct"] is False
    assert result["caught"] is False
    assert game.score == -5
    assert game.hp == engine.START_HP


def test_streak_bonus_every_third_correct():
    scenarios = [scam(f"s{i}") for i in range(3)]
    game = engine.GameSession(PLAYER, scenarios)
    points = [play(game, "ignore")["points"] for _ in scenarios]
    assert points[-1] == engine.CORRECT_POINTS + engine.STREAK_BONUS
    assert game.best_streak == 3


def test_mistake_resets_streak():
    game = engine.GameSession(PLAYER, [scam("a"), scam("b")])
    play(game, "ignore")
    play(game, "open")
    assert game.streak == 0
    assert game.best_streak == 1


def test_hp_never_below_zero_and_game_ends():
    scenarios = [scam("a", damage=80), scam("b", damage=80), scam("c")]
    game = engine.GameSession(PLAYER, scenarios)
    play(game, "open")
    result = play(game, "open")
    assert game.hp == 0
    assert result["game_over"] is True
    assert game.next_scenario() is None


def test_day_ends_when_inbox_is_empty():
    game = engine.GameSession(PLAYER, [scam()])
    result = play(game, "ignore")
    assert result["game_over"] is True
    assert game.next_scenario() is None


def test_unknown_action_raises():
    game = engine.GameSession(PLAYER, [scam()])
    game.next_scenario()
    with pytest.raises(ValueError):
        game.answer("delete")


def test_answer_without_scenario_raises():
    game = engine.GameSession(PLAYER, [scam()])
    with pytest.raises(RuntimeError):
        game.answer("ignore")


def test_next_scenario_repeats_until_answered():
    game = engine.GameSession(PLAYER, [scam("a"), scam("b")])
    assert game.next_scenario()["id"] == "a"
    assert game.next_scenario()["id"] == "a"


def test_mistakes_bring_category_forward():
    scenarios = [
        scam("p1", category="phishing"),
        scam("s1", category="social"),
        scam("p2", category="phishing"),
        scam("s2", category="social"),
    ]
    game = engine.GameSession(PLAYER, scenarios)
    play(game, "ignore")
    play(game, "open")
    assert game.errors_by_category == {"social": 1}
    assert game.next_scenario()["id"] == "s2"


def test_trap_caught_takes_hp():
    game = engine.GameSession(PLAYER, [scam()])
    game.apply_trap({"caught": True, "points": -30})
    assert game.hp == engine.START_HP - 30
    assert game.score == -30


def test_trap_avoided_gives_points():
    game = engine.GameSession(PLAYER, [scam()])
    game.apply_trap({"caught": False, "points": 15})
    assert game.hp == engine.START_HP
    assert game.score == 15


def test_report_on_scam_is_always_correct():
    only_ignore = dict(scam(), correct_actions=["ignore"])
    game = engine.GameSession(PLAYER, [only_ignore])
    assert play(game, "report")["is_correct"] is True


def test_report_on_normal_is_wrong():
    game = engine.GameSession(PLAYER, [normal()])
    assert play(game, "report")["is_correct"] is False


def test_session_starts_with_past_errors():
    past = {"social": 2}
    scenarios = [scam("p", category="phishing"), scam("s", category="social")]
    game = engine.GameSession(PLAYER, scenarios, past)
    assert game.next_scenario()["id"] == "s"
    play(game, "open")
    assert past == {"social": 2}
