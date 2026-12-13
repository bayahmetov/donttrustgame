"""Ветвящийся диалог босса: граф реплик. Участник 1.

Граф — словарь с ключами start и nodes. Каждый узел — реплика босса:
либо со списком choices (ответы игрока, каждый ведёт в узел next),
либо концовка с ключом ending ("safe", "partial" или "lose").
"""

import json
from collections import deque
from pathlib import Path

from game.storage import StorageError

BOSS_FILE = Path(__file__).parent.parent / "data" / "boss.json"
START_HP = 100
SAFE_ENDING = "safe"


def load_boss(path=BOSS_FILE):
    """Прочитать граф диалога из JSON и проверить его.

    Если файла нет, он испорчен или граф неправильный, будет StorageError.
    """
    try:
        with open(path, encoding="utf-8") as file:
            graph = json.load(file)
    except FileNotFoundError:
        raise StorageError(f"Не найден файл босса: {path}") from None
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise StorageError(f"Файл босса испорчен: {error}") from None
    problems = validate_graph(graph)
    if problems:
        raise StorageError("Граф босса с ошибками: " + "; ".join(problems))
    return graph


class Dialog:
    """Диалог с мошенником, где каждая реплика ведёт в свою ветку."""

    def __init__(self, graph):
        """Запомнить граф диалога и встать в начальный узел."""
        self.graph = graph
        self.node_id = graph["start"]
        self.path = [self.node_id]
        self.hp = START_HP

    @property
    def node(self):
        """Текущий узел графа."""
        return self.graph["nodes"][self.node_id]

    def choices(self):
        """Ответы, которые сейчас может выбрать игрок."""
        return self.node.get("choices", [])

    def is_over(self):
        """Дошли ли до концовки."""
        return "ending" in self.node

    def choose(self, i):
        """Выбрать реплику номер i и перейти в следующий узел.

        Возвращает новый узел. Неверный номер — ValueError.
        """
        choices = self.choices()
        if not isinstance(i, int) or not 0 <= i < len(choices):
            raise ValueError(f"Нет ответа с номером {i!r}")
        choice = choices[i]
        self.hp = max(0, self.hp - choice.get("damage", 0))
        self.node_id = choice["next"]
        self.path.append(self.node_id)
        return self.node

    def hint(self):
        """Номер ответа, который ведёт к безопасному финалу быстрее всего.

        Если безопасного финала отсюда нет, вернётся None.
        """
        path = shortest_safe_path(self.graph, self.node_id)
        if path is None or len(path) < 2:
            return None
        for index, choice in enumerate(self.choices()):
            if choice["next"] == path[1]:
                return index
        return None


def neighbours(graph, node_id):
    """Узлы, в которые можно попасть из node_id за один ответ."""
    node = graph["nodes"][node_id]
    return [choice["next"] for choice in node.get("choices", [])]


def can_reach_ending(graph, start):
    """DFS: есть ли путь из start до любой концовки.

    Обходим граф стеком. visited нужен, чтобы не ходить по кругу:
    в диалоге бывают циклы (босс возвращается к прошлой теме).
    """
    stack = [start]
    visited = set()
    while stack:
        node_id = stack.pop()
        if node_id in visited:
            continue
        visited.add(node_id)
        if "ending" in graph["nodes"][node_id]:
            return True
        stack.extend(neighbours(graph, node_id))
    return False


def shortest_safe_path(graph, start=None):
    """BFS: кратчайший путь от start до безопасной концовки.

    Возвращает список id узлов от start до концовки или None.
    BFS идёт «волнами»: сначала все узлы в 1 шаге, потом в 2 и т. д.,
    поэтому первая найденная безопасная концовка — самая близкая.
    """
    start = graph["start"] if start is None else start
    queue = deque([start])
    came_from = {start: None}
    while queue:
        node_id = queue.popleft()
        if graph["nodes"][node_id].get("ending") == SAFE_ENDING:
            path = []
            while node_id is not None:
                path.append(node_id)
                node_id = came_from[node_id]
            return path[::-1]
        for next_id in neighbours(graph, node_id):
            if next_id not in came_from:
                came_from[next_id] = node_id
                queue.append(next_id)
    return None


def validate_graph(graph):
    """Проверить граф диалога. Вернуть список ошибок (пустой — всё ок).

    Проверяем: есть start и nodes, все ссылки next ведут в существующие
    узлы, у концовки нет ответов, у обычной реплики они есть,
    и из каждой реплики есть путь до концовки (DFS).
    """
    if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), dict):
        return ["нет словаря nodes"]
    nodes = graph["nodes"]
    if graph.get("start") not in nodes:
        return ["узла start нет в nodes"]
    problems = []
    for node_id, node in nodes.items():
        choices = node.get("choices", [])
        if "ending" in node:
            if choices:
                problems.append(f"{node_id}: у концовки есть ответы")
            continue
        if not choices:
            problems.append(f"{node_id}: тупик без ответов и без концовки")
        for choice in choices:
            if choice.get("next") not in nodes:
                problems.append(
                    f"{node_id}: ответ ведёт в несуществующий узел "
                    f"{choice.get('next')!r}"
                )
    if problems:
        return problems
    for node_id in nodes:
        if not can_reach_ending(graph, node_id):
            problems.append(f"{node_id}: из этой реплики не дойти до концовки")
    return problems
