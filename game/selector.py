"""Functions for selecting scenarios based on previous mistakes."""

import heapq


def pick_next(scenarios, errors_by_category):
    """Return the scenario from the category with the most errors."""
    heap = []

    for index, scenario in enumerate(scenarios):
        category = scenario.get("category")
        errors = errors_by_category.get(category, 0)

        # Heap хранит ошибки с минусом, чтобы получить максимум.
        # Индекс нужен для сохранения исходного порядка при равенстве.
        heapq.heappush(heap, (-errors, index))

    if not heap:
        return None

    _, best_index = heapq.heappop(heap)
    return scenarios[best_index]


def errors_from_attempts(attempts, scenarios):
    """Count incorrect attempts for each scenario category."""
    category_of = {
        scenario.get("id"): scenario.get("category")
        for scenario in scenarios
    }

    errors = {}

    for attempt in attempts:
        category = category_of.get(attempt["scenario_id"])

        if category is None or attempt["is_correct"]:
            continue

        errors[category] = errors.get(category, 0) + 1

    return errors


def sample_by_category(scenarios, per_category, rng):
    """Select a random number of scenarios from each category."""
    groups = {}

    for scenario in scenarios:
        category = scenario.get("category")
        groups.setdefault(category, []).append(scenario)

    chosen = []

    for category in sorted(groups, key=str):
        group = groups[category]
        amount = min(per_category, len(group))

        chosen.extend(rng.sample(group, amount))

    rng.shuffle(chosen)
    return chosen
