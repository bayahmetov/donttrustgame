"""Тесты для game/detector.py."""

import pytest

from game import detector


# --- levenshtein ---

@pytest.mark.parametrize("first, second, expected", [
    ("", "", 0),
    ("abc", "abc", 0),
    ("", "abc", 3),
    ("abc", "", 3),
    ("kitten", "sitting", 3),
    ("baryspay", "barys-pay", 1),
    ("tulparmail", "tulparmai1", 1),
    ("baryspay", "barysрay", 1),  # русская «р» вместо латинской
    ("flaw", "lawn", 2),
])
def test_levenshtein(first, second, expected):
    assert detector.levenshtein(first, second) == expected


def test_levenshtein_is_symmetric():
    assert (detector.levenshtein("jetichat", "jettychat")
            == detector.levenshtein("jettychat", "jetichat"))


# --- extract_domain ---

@pytest.mark.parametrize("url, expected", [
    ("https://baryspay.kz/login", "baryspay.kz"),
    ("http://WWW.BarysPay.kz", "baryspay.kz"),
    ("baryspay.kz/pay?x=1", "baryspay.kz"),
    ("https://login.baryspay.kz:443/a", "login.baryspay.kz"),
    ("", None),
    ("просто текст", None),
    (None, None),
    ("https://[broken", None),
])
def test_extract_domain(url, expected):
    assert detector.extract_domain(url) == expected


# --- check_link ---

@pytest.mark.parametrize("url", [
    "https://baryspay.kz/login",
    "https://www.tulparmail.kz",
    "https://login.baryspay.kz/a",
])
def test_check_link_trusted(url):
    assert detector.check_link(url)["verdict"] == "trusted"


@pytest.mark.parametrize("url, closest", [
    ("https://barys-pay.co/login", "baryspay.kz"),
    ("http://tulparmai1.kz/renew", "tulparmail.kz"),
    ("https://baryspay.com", "baryspay.kz"),
    ("https://tulparmail.kz.login-bonus.net/auth", "tulparmail.kz"),
    ("https://barysрay.kz", "baryspay.kz"),
])
def test_check_link_lookalike(url, closest):
    result = detector.check_link(url)
    assert result["verdict"] == "lookalike"
    assert result["closest"] == closest
    assert result["reasons"]


def test_check_link_reports_distance():
    assert detector.check_link("https://barys-pay.kz")["distance"] == 1


@pytest.mark.parametrize("url", [
    "https://passcheck-free.com",
    "https://example.org/page",
    "http://192.168.0.1/login",
])
def test_check_link_unknown(url):
    assert detector.check_link(url)["verdict"] == "unknown"


@pytest.mark.parametrize("url", ["", "   ", "не ссылка", None, 123])
def test_check_link_invalid(url):
    result = detector.check_link(url)
    assert result["verdict"] == "invalid"
    assert result["domain"] is None


# --- explain_links ---

def test_explain_links_fake_link():
    text = "Ваш аккаунт заблокирован: https://barys-pay.co/login"
    phrases = detector.explain_links(text)
    assert len(phrases) == 1
    assert phrases[0].startswith("barys-pay.co: ")
    assert "baryspay.kz" in phrases[0]


def test_explain_links_two_fake_links():
    text = "Зайди на http://tulparmai1.kz/a или https://baryspay.com."
    assert len(detector.explain_links(text)) == 2


@pytest.mark.parametrize("text", [
    "Привет, как дела?",
    "Оплата тут: https://baryspay.kz/pay",
    "Смотри: https://example.org/page",
    "",
    None,
])
def test_explain_links_nothing_to_explain(text):
    assert detector.explain_links(text) == []


def test_explain_links_ignores_dot_after_link():
    phrases = detector.explain_links("Вход: https://barys-pay.kz.")
    assert phrases[0].startswith("barys-pay.kz: ")


# --- crack_time ---

@pytest.mark.parametrize("password", ["123456", "qwerty", "QWERTY", "пароль"])
def test_crack_time_common_password(password):
    result = detector.crack_time(password)
    assert result["is_common"] is True
    assert result["seconds"] == 0
    assert result["text"] == "меньше секунды"


def test_crack_time_longer_is_slower():
    short = detector.crack_time("kotik")["seconds"]
    long = detector.crack_time("kotikkotikkotik")["seconds"]
    assert long > short


def test_crack_time_more_kinds_of_symbols_is_slower():
    simple = detector.crack_time("abcdefghij")["seconds"]
    mixed = detector.crack_time("aB3$efGh1j")["seconds"]
    assert mixed > simple


def test_crack_time_digits_get_a_tip():
    tips = detector.crack_time("8402957")["tips"]
    assert any("цифры" in tip for tip in tips)


def test_crack_time_strong_password():
    result = detector.crack_time("Zebra-Lampa-42-Oblako!")
    assert result["text"] == "больше миллиона лет"
    assert result["tips"] == []


@pytest.mark.parametrize("password", ["", None, 12345])
def test_crack_time_bad_input(password):
    with pytest.raises(ValueError):
        detector.crack_time(password)


@pytest.mark.parametrize("number, expected", [
    (1, "1 год"), (2, "2 года"), (5, "5 лет"), (11, "11 лет"),
    (21, "21 год"), (112, "112 лет"),
])
def test_plural(number, expected):
    assert detector._plural(number, ("год", "года", "лет")) == expected
