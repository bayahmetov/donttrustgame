"""Тесты для game/dialog.py."""

import json

import pytest

from game import dialog
from game.storage import StorageError


def ending(kind):
    """Концовка нужного вида."""
    return {"ending": kind, "points": 0, "title": kind,
            "explanation": {"slang": "", "text": "", "real_life": ""}}


def small_graph():
    """a → b → safe, a → lose, b → a (цикл)."""
    return {
        "start": "a",
        "nodes": {
            "a": {"text": "A", "choices": [
                {"text": "в b", "next": "b", "damage": 0},
                {"text": "проиграть", "next": "lose", "damage": 40},
            ]},
            "b": {"text": "B", "choices": [
                {"text": "назад", "next": "a", "damage": 10},
                {"text": "спастись", "next": "safe", "damage": 0},
            ]},
            "safe": ending("safe"),
            "lose": ending("lose"),
        },
    }


def test_real_boss_graph_is_valid():
    graph = dialog.load_boss()
    assert dialog.validate_graph(graph) == []


def test_valid_graph_has_no_problems():
    assert dialog.validate_graph(small_graph()) == []


def test_missing_next_node_is_found():
    graph = small_graph()
    graph["nodes"]["b"]["choices"][1]["next"] = "nowhere"
    problems = dialog.validate_graph(graph)
    assert any("nowhere" in problem for problem in problems)


def test_dead_end_is_found():
    graph = small_graph()
    graph["nodes"]["b"]["choices"] = []
    assert any("тупик" in problem for problem in dialog.validate_graph(graph))


def test_loop_without_ending_is_found():
    """Цикл a ↔ b, из которого не выйти: DFS не должен зависнуть."""
    graph = small_graph()
    graph["nodes"]["a"]["choices"] = [{"text": "в b", "next": "b"}]
    graph["nodes"]["b"]["choices"] = [{"text": "в a", "next": "a"}]
    problems = dialog.validate_graph(graph)
    assert any(problem.startswith("a:") for problem in problems)
    assert any(problem.startswith("b:") for problem in problems)


def test_bad_start_is_found():
    graph = small_graph()
    graph["start"] = "zzz"
    assert dialog.validate_graph(graph)


def test_not_a_dict_is_found():
    assert dialog.validate_graph([]) == ["нет словаря nodes"]


def test_shortest_safe_path():
    assert dialog.shortest_safe_path(small_graph()) == ["a", "b", "safe"]


def test_shortest_safe_path_in_boss_is_one_step():
    graph = dialog.load_boss()
    path = dialog.shortest_safe_path(graph)
    assert path == ["hello", "end_safe_fast"]


def test_no_safe_path_gives_none():
    graph = small_graph()
    graph["nodes"]["safe"] = ending("lose")
    assert dialog.shortest_safe_path(graph) is None


def test_choose_moves_and_takes_damage():
    talk = dialog.Dialog(small_graph())
    talk.choose(1)
    assert talk.node_id == "lose"
    assert talk.hp == dialog.START_HP - 40
    assert talk.is_over()
    assert talk.path == ["a", "lose"]


def test_choose_wrong_index_raises():
    talk = dialog.Dialog(small_graph())
    with pytest.raises(ValueError):
        talk.choose(5)
    with pytest.raises(ValueError):
        talk.choose("0")


def test_hint_points_to_safe_branch():
    talk = dialog.Dialog(small_graph())
    assert talk.hint() == 0
    talk.choose(0)
    assert talk.hint() == 1


def test_load_boss_broken_file(tmp_path):
    broken = tmp_path / "boss.json"
    broken.write_text("{не json", encoding="utf-8")
    with pytest.raises(StorageError):
        dialog.load_boss(broken)


def test_load_boss_missing_file(tmp_path):
    with pytest.raises(StorageError):
        dialog.load_boss(tmp_path / "nope.json")


def test_load_boss_invalid_graph(tmp_path):
    graph = small_graph()
    graph["nodes"]["b"]["choices"] = []
    path = tmp_path / "boss.json"
    path.write_text(json.dumps(graph), encoding="utf-8")
    with pytest.raises(StorageError):
        dialog.load_boss(path)
