"""Ход игры: очки, жизни, серии. Участник 1."""


class GameSession:
    """Одна игровая сессия игрока."""

    def __init__(self, player, scenarios):
        """Запомнить игрока и список сообщений на этот день."""
        self.player = player
        self.scenarios = scenarios

    def next_scenario(self):
        """Вернуть следующее сообщение или None, если они закончились."""
        raise NotImplementedError

    def answer(self, action):
        """Принять действие игрока и вернуть результат с разбором."""
        raise NotImplementedError
