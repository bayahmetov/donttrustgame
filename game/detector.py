"""Проверка ссылок и паролей. Участник 2."""

import re
from urllib.parse import urlsplit

TRUSTED_DOMAINS = frozenset({
    "baryspay.kz",
    "tulparmail.kz",
    "jetichat.kz",
    "shanyraqmarket.kz",
})
MAX_DISTANCE = 2
LINK_PATTERN = re.compile(r"https?://\S+")

COMMON_PASSWORDS = frozenset({
    "123456", "1234567", "12345678", "123456789", "1234567890", "111111",
    "000000", "123123", "654321", "qwerty", "qwerty123", "qwertyuiop",
    "password", "password1", "admin", "iloveyou", "abc123", "1q2w3e4r",
    "1q2w3e", "zxcvbnm", "dragon", "monkey", "йцукен", "пароль", "привет",
    "любовь", "almaty", "astana", "kazakhstan",
})
GUESSES_PER_SECOND = 10_000_000_000
GOOD_LENGTH = 12

SECONDS_IN = (
    (31_536_000, ("год", "года", "лет")),
    (86_400, ("день", "дня", "дней")),
    (3_600, ("час", "часа", "часов")),
    (60, ("минуту", "минуты", "минут")),
    (1, ("секунду", "секунды", "секунд")),
)
MILLION_YEARS = 31_536_000 * 1_000_000


def levenshtein(first, second):
    """Посчитать, сколько правок превращают строку first в second.

    Правка — это вставка, удаление или замена одного символа.
    Таблица table[i][j] хранит ответ для первых i символов first
    и первых j символов second. Сложность O(n * m).
    """
    rows = len(first) + 1
    columns = len(second) + 1
    table = [[0] * columns for _ in range(rows)]
    for i in range(rows):
        table[i][0] = i
    for j in range(columns):
        table[0][j] = j
    for i in range(1, rows):
        for j in range(1, columns):
            cost = 0 if first[i - 1] == second[j - 1] else 1
            table[i][j] = min(
                table[i - 1][j] + 1,         # удалить символ
                table[i][j - 1] + 1,         # вставить символ
                table[i - 1][j - 1] + cost,  # заменить или оставить
            )
    return table[-1][-1]


def extract_domain(url):
    """Достать из ссылки адрес сайта без «www.». Не вышло — вернуть None."""
    if not isinstance(url, str) or url.strip() == "":
        return None
    url = url.strip()
    if "://" not in url:
        url = "http://" + url
    try:
        host = urlsplit(url).hostname
    except ValueError:
        return None
    if host is None or "." not in host:
        return None
    host = host.lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def check_link(url):
    """Сравнить адрес сайта из ссылки с белым списком.

    Возвращает словарь:
    domain   — адрес сайта или None;
    verdict  — "trusted" (свой), "lookalike" (подделка под свой),
               "unknown" (незнакомый) или "invalid" (это не ссылка);
    closest  — на какой настоящий адрес похоже, или None;
    distance — расстояние Левенштейна до него, или None;
    reasons  — список причин простыми словами.
    """
    result = {
        "domain": extract_domain(url),
        "verdict": "invalid",
        "closest": None,
        "distance": None,
        "reasons": [],
    }
    domain = result["domain"]
    if domain is None:
        result["reasons"].append("Это не похоже на ссылку.")
        return result

    labels = domain.split(".")
    registered = ".".join(labels[-2:])
    if registered in TRUSTED_DOMAINS:
        result["verdict"] = "trusted"
        result["closest"] = registered
        result["distance"] = 0
        return result

    result["verdict"] = "unknown"
    for trusted in sorted(TRUSTED_DOMAINS):
        trusted_name = trusted.split(".")[0]
        if trusted_name in labels[:-2]:
            result["verdict"] = "lookalike"
            result["closest"] = trusted
            result["reasons"].append(
                f"«{trusted_name}» стоит в начале для вида, "
                f"а сайт на самом деле {registered}."
            )
            return result

    name, zone = labels[-2], labels[-1]
    closest, distance = _closest_trusted(name)
    if distance <= MAX_DISTANCE:
        result["verdict"] = "lookalike"
        result["closest"] = closest
        result["distance"] = distance
        if distance == 0:
            real_zone = closest.split(".")[1]
            result["reasons"].append(
                f"Название как у {closest}, "
                f"но зона .{zone} вместо .{real_zone}."
            )
        else:
            result["reasons"].append(
                f"Похоже на {closest}, но отличается на "
                f"{_plural(distance, ('символ', 'символа', 'символов'))}."
            )
    return result


def explain_links(text):
    """Найти в тексте сообщения ссылки и объяснить поддельные.

    Возвращает список готовых фраз для разбора, по одной на каждую
    поддельную ссылку. Если таких ссылок нет, список пустой.
    """
    if not isinstance(text, str):
        return []
    phrases = []
    for url in LINK_PATTERN.findall(text):
        result = check_link(url.rstrip(".,!?)"))
        if result["verdict"] == "lookalike":
            reasons = " ".join(result["reasons"])
            phrases.append(f"{result['domain']}: {reasons}")
    return phrases


def crack_time(password):
    """Оценить, за сколько времени подберут такой пароль.

    Возвращает словарь:
    seconds   — оценка в секундах;
    text      — то же словами («3 часа», «меньше секунды»);
    is_common — пароль есть в списке самых частых;
    tips      — список советов, что не так.
    """
    if not isinstance(password, str) or password == "":
        raise ValueError("Пароль должен быть непустой строкой")
    tips = []
    if password.lower() in COMMON_PASSWORDS:
        tips.append(
            "Этот пароль есть в списке самых частых, его пробуют первым."
        )
        return {
            "seconds": 0,
            "text": "меньше секунды",
            "is_common": True,
            "tips": tips,
        }
    alphabet = _alphabet_size(password)
    combinations = alphabet ** len(password)
    seconds = combinations // (2 * GUESSES_PER_SECOND)
    if len(password) < GOOD_LENGTH:
        tips.append(f"Короче {GOOD_LENGTH} символов.")
    if password.isdigit():
        tips.append("Одни цифры: вариантов слишком мало.")
    elif alphabet <= 33:
        tips.append(
            "Только один вид символов. Добавь заглавные, цифры, знаки."
        )
    if len(set(password)) <= 2:
        tips.append("Почти все символы одинаковые.")
    return {
        "seconds": seconds,
        "text": _seconds_to_text(seconds),
        "is_common": False,
        "tips": tips,
    }


def _closest_trusted(name):
    """Найти настоящий адрес с самым похожим названием."""
    best_domain = None
    best_distance = None
    for trusted in sorted(TRUSTED_DOMAINS):
        distance = levenshtein(name, trusted.split(".")[0])
        if best_distance is None or distance < best_distance:
            best_domain = trusted
            best_distance = distance
    return best_domain, best_distance


def _alphabet_size(password):
    """Посчитать, из скольких разных символов надо перебирать."""
    size = 0
    if any(char.isdigit() for char in password):
        size += 10
    if any("a" <= char <= "z" for char in password):
        size += 26
    if any("A" <= char <= "Z" for char in password):
        size += 26
    if any("а" <= char <= "я" or char == "ё" for char in password):
        size += 33
    if any("А" <= char <= "Я" or char == "Ё" for char in password):
        size += 33
    if any(not char.isalnum() for char in password):
        size += 33
    return max(size, 10)


def _seconds_to_text(seconds):
    """Превратить секунды в понятный текст."""
    if seconds < 1:
        return "меньше секунды"
    if seconds >= MILLION_YEARS:
        return "больше миллиона лет"
    for unit_seconds, forms in SECONDS_IN:
        if seconds >= unit_seconds:
            return _plural(seconds // unit_seconds, forms)
    return "меньше секунды"


def _plural(number, forms):
    """Подобрать форму слова к числу: 1 год, 2 года, 5 лет."""
    if number % 10 == 1 and number % 100 != 11:
        word = forms[0]
    elif number % 10 in (2, 3, 4) and number % 100 not in (12, 13, 14):
        word = forms[1]
    else:
        word = forms[2]
    return f"{number} {word}"
