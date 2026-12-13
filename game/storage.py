"""База SQLite и загрузка сообщений из JSON. Участник 2."""


def load_scenarios(day):
    """Вернуть список сообщений указанного дня из data/scenarios.json."""
    raise NotImplementedError


def create_player(nick, password):
    """Создать игрока. Пароль хранится только хешем с солью."""
    raise NotImplementedError


def check_login(nick, password):
    """Проверить ник и пароль, вернуть игрока или None."""
    raise NotImplementedError


def save_attempt(player_id, scenario_id, action, is_correct):
    """Сохранить ответ игрока на сообщение.

    Аргументы договариваем на стартовой встрече.
    """
    raise NotImplementedError


def get_leaderboard():
    """Вернуть список игроков, отсортированный по очкам."""
    raise NotImplementedError
