"""Статистика и графики. Участник 2."""

from matplotlib.figure import Figure

from game import storage, traps

CATEGORY_NAMES = {
    "phishing": "Фишинг",
    "social": "Соц. инженерия",
    "passwords": "Пароли и 2FA",
    "devices": "Wi-Fi, QR, приложения",
    "boss": "Босс",
}
UNKNOWN_CATEGORY = "Другое"
# Ответы, которых нет в scenarios.json: ловушка от игры и босс.
SPECIAL_CATEGORIES = {
    traps.BONUS_TRAP["id"]: traps.BONUS_TRAP["category"],
    "boss": "boss",
}


def get_summary(player_id, db_path=storage.DB_FILE,
                scenarios_path=storage.SCENARIOS_FILE):
    """Собрать статистику игрока в один словарь.

    answers — сколько всего ответов, correct — сколько верных,
    accuracy — процент верных, score — сумма очков,
    errors — словарь «название категории: сколько ошибок».
    """
    attempts = storage.get_attempts(player_id, db_path=db_path)
    categories = dict(SPECIAL_CATEGORIES)
    for scenario in storage.load_all_scenarios(scenarios_path):
        categories[scenario.get("id")] = scenario.get("category")
    errors = {}
    correct = 0
    score = 0
    for attempt in attempts:
        score += attempt["points"]
        if attempt["is_correct"]:
            correct += 1
            continue
        category = categories.get(attempt["scenario_id"])
        name = CATEGORY_NAMES.get(category, category or UNKNOWN_CATEGORY)
        errors[name] = errors.get(name, 0) + 1
    answers = len(attempts)
    accuracy = round(100 * correct / answers) if answers else 0
    return {
        "answers": answers,
        "correct": correct,
        "accuracy": accuracy,
        "score": score,
        "errors": errors,
    }


def plot_errors(player_id, db_path=storage.DB_FILE,
                scenarios_path=storage.SCENARIOS_FILE):
    """Построить график ошибок игрока по категориям.

    Возвращает Figure из matplotlib. Если ошибок нет, график будет пустым
    с подписью.
    """
    errors = get_summary(player_id, db_path, scenarios_path)["errors"]
    figure = Figure(figsize=(6, 3.5))
    axes = figure.subplots()
    if not errors:
        axes.text(0.5, 0.5, "Ошибок пока нет", ha="center", va="center")
        axes.set_axis_off()
        return figure
    names = sorted(errors, key=errors.get, reverse=True)
    counts = [errors[name] for name in names]
    axes.barh(names, counts, color="#d9534f")
    axes.invert_yaxis()
    axes.set_xlabel("Сколько раз попался")
    axes.set_xticks(range(0, max(counts) + 1))
    axes.set_title("Где тебя разводят чаще всего")
    figure.tight_layout()
    return figure


def export_report(nick, summary):
    """Собрать текстовый отчёт игрока для скачивания."""
    lines = [
        f"Не ведись — отчёт игрока {nick}",
        "",
        f"Ответов: {summary['answers']}",
        f"Верных: {summary['correct']} ({summary['accuracy']}%)",
        f"Очки: {summary['score']}",
        "",
        "Ошибки по темам:",
    ]
    if summary["errors"]:
        for name, count in sorted(summary["errors"].items()):
            lines.append(f"- {name}: {count}")
    else:
        lines.append("- ошибок нет")
    return "\n".join(lines) + "\n"
