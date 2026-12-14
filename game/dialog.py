"""Dialog logic and graph algorithms for the game."""

import json
from collections import deque
from pathlib import Path

from game.storage import StorageError


BOSS_FILE = Path(__file__).resolve().parent.parent / "data" / "boss.json"
START_HP = 100
SAFE_ENDING = "safe"


def load_boss(path=BOSS_FILE):
    """Load the boss dialog and validate its graph."""
    try:
        with open(path, encoding="utf-8") as file:
            graph = json.load(file)

    except FileNotFoundError as error:
        raise StorageError("Файл босса не найден") from error

    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise StorageError("Ошибка чтения файла босса") from error

    errors = validate_graph(graph)

    if errors:
        raise StorageError("; ".join(errors))

    return graph


class Dialog:
    """Manage the current state of a boss dialog."""

    def __init__(self, graph):
        """Initialize the dialog at its starting node."""
        self.graph = graph
        self.node_id = graph["start"]
        self.path = [self.node_id]
        self.hp = START_HP

    @property
    def node(self):
        """Return the current dialog node."""
        return self.graph["nodes"][self.node_id]

    def choices(self):
        """Return available answers in the current node."""
        return self.node.get("choices", [])

    def is_over(self):
        """Check whether the dialog has reached an ending."""
        return "ending" in self.node

    def choose(self, index):
        """Choose an answer and move to the next dialog node.

        A wrong index raises ValueError.
        """
        choices = self.choices()
        if not isinstance(index, int) or not 0 <= index < len(choices):
            raise ValueError(f"Нет ответа с номером {index!r}")

        option = choices[index]
        self.hp = max(0, self.hp - option.get("damage", 0))
        self.node_id = option["next"]
        self.path.append(self.node_id)
        return self.node

    def hint(self):
        """Return the index of the answer on the shortest safe path (BFS).

        None if no safe ending can be reached from here.
        """
        path = shortest_safe_path(self.graph, self.node_id)
        if path is None or len(path) < 2:
            return None

        for index, option in enumerate(self.choices()):
            if option["next"] == path[1]:
                return index
        return None


def neighbours(graph, node_id):
    """Return all nodes reachable through the current node's answers."""
    node = graph["nodes"][node_id]

    return [
        option["next"]
        for option in node.get("choices", [])
        if "next" in option
    ]


def can_reach_ending(graph, start):
    """Check whether DFS can find an ending from the given node."""
    nodes = graph["nodes"]

    # Стек хранит узлы, которые DFS ещё должен проверить.
    stack = [start]
    visited = set()

    while stack:
        current = stack.pop()

        if current in visited:
            continue

        visited.add(current)

        # Если нашли концовку, путь существует.
        if "ending" in nodes[current]:
            return True

        # Добавляем соседей в стек для дальнейшего обхода.
        for next_node in neighbours(graph, current):
            if next_node not in visited:
                stack.append(next_node)

    return False


def shortest_safe_path(graph, start=None):
    """Find the shortest path to a safe ending using BFS."""
    if start is None:
        start = graph["start"]

    # Очередь обеспечивает обход в ширину.
    queue = deque([start])

    # Запоминаем, откуда пришли в каждый узел.
    # Это позволяет восстановить путь после поиска.
    came_from = {start: None}

    while queue:
        current = queue.popleft()

        node = graph["nodes"][current]

        if node.get("ending") == SAFE_ENDING:
            path = []
            step = current

            # Восстанавливаем путь от концовки к старту.
            while step is not None:
                path.append(step)
                step = came_from[step]

            path.reverse()
            return path

        for next_node in neighbours(graph, current):
            if next_node not in came_from:
                came_from[next_node] = current
                queue.append(next_node)

    return None


def validate_graph(graph):
    """Check the dialog graph and return a list of validation errors."""
    if not isinstance(graph, dict) or "nodes" not in graph:
        return ["нет словаря nodes"]

    nodes = graph["nodes"]

    if not isinstance(nodes, dict):
        return ["нет словаря nodes"]

    if graph.get("start") not in nodes:
        return ["узла start нет в nodes"]

    errors = []

    for node_id, node in nodes.items():
        if not isinstance(node, dict):
            errors.append(f"{node_id}: некорректный узел")
            continue

        options = node.get("choices", [])

        if "ending" in node and options:
            errors.append(f"{node_id}: у концовки есть ответы")

        if "ending" not in node and not options:
            errors.append(
                f"{node_id}: тупик без ответов и без концовки"
            )

        for option in options:
            next_node = option.get("next")

            if next_node not in nodes:
                errors.append(
                    f"{node_id}: ссылка на несуществующий узел "
                    f"{next_node!r}"
                )

    # С битыми ссылками DFS упал бы, поэтому сначала их.
    if errors:
        return errors

    # Проверяем, можно ли из каждого узла дойти до концовки.
    for node_id in nodes:
        if not can_reach_ending(graph, node_id):
            errors.append(
                f"{node_id}: из этой реплики не дойти до концовки"
            )

    return errors
