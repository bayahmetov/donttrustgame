"""Выбор следующего сообщения через кучу. Участник 1."""

import heapq


def pick_next(scenarios, errors_by_category):
    """Выбрать сообщение из категории, где игрок ошибается чаще.

    scenarios — список ещё не показанных сообщений.
    errors_by_category — словарь «категория: сколько ошибок».

    В кучу кладём пары (приоритет, номер). heapq достаёт наименьшее,
    поэтому приоритет — число ошибок со знаком минус: больше ошибок,
    значит раньше достанем. При равенстве побеждает меньший номер,
    то есть сообщения идут в исходном порядке.
    Если сообщений нет, вернётся None.
    """
    heap = []
    for index, scenario in enumerate(scenarios):
        errors = errors_by_category.get(scenario.get("category"), 0)
        heapq.heappush(heap, (-errors, index))
    if not heap:
        return None
    _, best_index = heapq.heappop(heap)
    return scenarios[best_index]


def errors_from_attempts(attempts, scenarios):
    """Посчитать прошлые ошибки игрока по категориям.

    attempts — ответы из базы (scenario_id, is_correct),
    scenarios — все сообщения, чтобы узнать категорию по id.
    Ответы на то, чего нет в сообщениях (босс, ловушки), пропускаем.
    """
    category_of = {s.get("id"): s.get("category") for s in scenarios}
    errors = {}
    for attempt in attempts:
        category = category_of.get(attempt["scenario_id"])
        if category is None or attempt["is_correct"]:
            continue
        errors[category] = errors.get(category, 0) + 1
    return errors


def sample_by_category(scenarios, per_category, rng):
    """Взять до per_category случайных сообщений из каждой категории.

    rng — объект random.Random, чтобы в тестах выбор был предсказуемым.
    """
    groups = {}
    for scenario in scenarios:
        groups.setdefault(scenario.get("category"), []).append(scenario)
    chosen = []
    for category in sorted(groups, key=str):
        group = groups[category]
        chosen.extend(rng.sample(group, min(per_category, len(group))))
    rng.shuffle(chosen)
    return chosen
