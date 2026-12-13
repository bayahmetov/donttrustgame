"""Ветвящийся диалог босса: граф реплик. Участник 1."""


class Dialog:
    """Диалог с мошенником, где каждая реплика ведёт в свою ветку."""

    def __init__(self, graph):
        """Запомнить граф диалога."""
        self.graph = graph

    def choose(self, i):
        """Выбрать реплику номер i и перейти в следующий узел."""
        raise NotImplementedError


def validate_graph(graph):
    """Проверить, что из каждой реплики есть путь до концовки."""
    raise NotImplementedError
