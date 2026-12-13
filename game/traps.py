"""Ловушки от самой игры: бонус за пароль и разбор пароля. Участник 2.

Как подключить на экране игры:
1. В любой момент показать BONUS_TRAP["text"] и поле для ввода.
2. То, что ввёл игрок (или "" если закрыл окно), отдать в check_bonus_trap().
3. Разбор пароля уже лежит в st.session_state["password_review"],
   его кладёт туда app.py при входе. Показать на дне 3.
"""

from game import detector

BONUS_TRAP = {
    "id": "trap_bonus",
    "category": "passwords",
    "sender": "Не ведись",
    "text": "🎁 Тебе бонус +500 очков! Чтобы забрать, подтверди пароль "
            "от профиля.",
    "damage": 30,
    "reward": 15,
}

SECONDS_IN_MINUTE = 60
SECONDS_IN_YEAR = 31_536_000


def check_bonus_trap(typed_password):
    """Проверить, попался ли игрок на «бонус за пароль».

    Попался тот, кто ввёл хоть что-нибудь. Кто закрыл окно — молодец.
    Возвращает словарь: caught, points (со знаком) и explanation.
    """
    caught = isinstance(typed_password, str) and typed_password.strip() != ""
    if caught:
        return {
            "caught": True,
            "points": -BONUS_TRAP["damage"],
            "explanation": {
                "slang": "Бро, тебя развела сама игра. 💀",
                "text": "Ты уже вошёл в профиль, пароль тут не нужен. "
                        "Халявные очки, спешка и просьба ввести пароль — "
                        "три красных флага сразу.",
                "real_life": "Пароль вводим только на экране входа, куда "
                             "пришли сами. Окно выскочило посреди дела — "
                             "закрываем.",
            },
        }
    return {
        "caught": False,
        "points": BONUS_TRAP["reward"],
        "explanation": {
            "slang": "Красава, не повёлся. 🔒",
            "text": "Игра сама пыталась выманить твой пароль, "
                    "а ты закрыл окно.",
            "real_life": "Так же делай с любым окном, которое внезапно "
                         "просит пароль.",
        },
    }


def review_password(password):
    """Сделать разбор пароля: за сколько подберут и что не так.

    Сам пароль в результат не попадает, только оценка.
    """
    estimate = detector.crack_time(password)
    seconds = estimate["seconds"]
    if seconds < SECONDS_IN_MINUTE:
        slang = "Это не пароль, а приглашение. 💀"
    elif seconds < SECONDS_IN_YEAR:
        slang = "Сойдёт, но не вайб."
    else:
        slang = "Красава, пароль как сейф. 🔒"
    text = f"Такой пароль подберут за: {estimate['text']}."
    if estimate["tips"]:
        text += " " + " ".join(estimate["tips"])
    return {
        "slang": slang,
        "text": text,
        "real_life": "Бери длинную фразу из нескольких случайных слов, "
                     "для каждого сайта свою, и включай двухэтапную проверку.",
        "seconds": seconds,
    }
