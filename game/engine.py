"""Ход игры: очки, жизни, серии. Участник 1."""

from collections import deque

from game import selector

ACTIONS = ("open", "reply", "ignore", "report")
SAFE_ACTIONS = ("ignore", "report")
START_HP = 100
CORRECT_POINTS = 10
STREAK_STEP = 3
STREAK_BONUS = 5


class GameSession:
    """Одна игровая сессия игрока: очередь сообщений, HP, очки и серия."""

    def __init__(self, player, scenarios, errors_by_category=None):
        """Запомнить игрока и сложить сообщения во входящие.

        errors_by_category — прошлые ошибки по темам (для режима
        «Работа над ошибками»), по ним куча выбирает первые сообщения.
        """
        self.player = player
        self.scenarios = list(scenarios)
        self.inbox = deque(self.scenarios)
        self.hp = START_HP
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.answered = 0
        self.errors_by_category = dict(errors_by_category or {})
        self.current = None

    def next_scenario(self):
        """Вернуть следующее сообщение или None, если игра закончилась.

        Пока игрок не ответил на текущее, возвращается оно же.
        """
        if self.current is not None:
            return self.current
        if self.hp <= 0 or not self.inbox:
            return None
        scenario = selector.pick_next(list(self.inbox),
                                      self.errors_by_category)
        self.inbox.remove(scenario)
        self.current = scenario
        return scenario

    def answer(self, action):
        """Принять действие игрока и вернуть результат с разбором.

        Верно: +CORRECT_POINTS и бонус за каждые STREAK_STEP верных подряд.
        Попался на скам: минус damage к HP и к очкам.
        Нормальное сообщение принял за скам: минус damage только к очкам.
        """
        if action not in ACTIONS:
            raise ValueError(f"Неизвестное действие: {action!r}")
        scenario = self.current
        if scenario is None:
            raise RuntimeError("Сейчас нет сообщения, на которое отвечать")
        is_correct = self.is_correct(scenario, action)
        caught = scenario["is_scam"] and not is_correct
        if is_correct:
            points = self._reward()
        else:
            points = -scenario["damage"]
            self.streak = 0
            category = scenario.get("category")
            self.errors_by_category[category] = (
                self.errors_by_category.get(category, 0) + 1
            )
        if caught:
            self.hp = max(0, self.hp - scenario["damage"])
        self.score += points
        self.answered += 1
        self.current = None
        return {
            "scenario_id": scenario["id"],
            "action": action,
            "is_correct": is_correct,
            "caught": caught,
            "points": points,
            "score": self.score,
            "hp": self.hp,
            "streak": self.streak,
            "explanation": scenario["explanation"],
            "game_over": self.is_over(),
        }

    @staticmethod
    def is_correct(scenario, action):
        """Верен ли ответ на сообщение.

        На скам игнорить и пожаловаться — оба безопасных ответа, поэтому
        оба засчитываются, даже если в тексте указан только один.
        """
        if scenario["is_scam"] and action in SAFE_ACTIONS:
            return True
        return action in scenario["correct_actions"]

    def apply_trap(self, trap_result):
        """Учесть результат ловушки от игры: очки, а если попался, ещё и HP."""
        points = trap_result["points"]
        self.score += points
        if trap_result["caught"]:
            self.hp = max(0, self.hp - abs(points))
            self.streak = 0

    def is_over(self):
        """Игра закончилась: HP кончилось или сообщений больше нет."""
        if self.hp <= 0:
            return True
        return self.current is None and not self.inbox

    def _reward(self):
        """Увеличить серию и вернуть очки за верный ответ."""
        self.streak += 1
        self.best_streak = max(self.best_streak, self.streak)
        points = CORRECT_POINTS
        if self.streak % STREAK_STEP == 0:
            points += STREAK_BONUS
        return points
