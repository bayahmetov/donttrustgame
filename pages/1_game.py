"""Экран «Игра». Участник 1."""

import random

import streamlit as st

import ui
from game import detector, engine, selector, stats, storage, traps

DAYS = {
    1: ("🎣", "Фишинг",
        "Письма «аккаунт заблокирован» и сайты-двойники."),
    2: ("🎭", "Соц. инженерия",
        "«Бро, займи до завтра» и «проголосуй за племяшку»."),
    3: ("🔐", "Пароли и 2FA",
        "«Продиктуй код из SMS» и разбор твоего пароля."),
    4: ("📶", "Wi-Fi, QR, приложения",
        "Бесплатный Wi-Fi, наклейки с QR, жадные приложения."),
}
REVIEW_MODE = 0
REVIEW_INFO = ("🧠", "Работа над ошибками",
               "Все темы вперемешку. Чаще приходит то, на чём ты попадался.")
REVIEW_PER_CATEGORY = 3
ACTION_LABELS = {
    "open": "📖 Открыть",
    "reply": "💬 Ответить",
    "ignore": "🙈 Игнорить",
    "report": "🚩 Пожаловаться",
}
PASSWORD_REVIEW_DAY = 3
START_MINUTES = 9 * 60 + 41
MINUTES_PER_MESSAGE = 7


def clock(game):
    """Время на «телефоне»: с каждым сообщением день идёт дальше."""
    minutes = START_MINUTES + game.answered * MINUTES_PER_MESSAGE
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def mood_of(result):
    """Цвет итога: верно, попался или ошибся без потери HP."""
    if result["is_correct"]:
        return "good"
    return "bad" if result["caught"] else "warn"


def day_info(day):
    """Иконка, название и описание дня или режима."""
    return REVIEW_INFO if day == REVIEW_MODE else DAYS[day]


def load_review(player):
    """Сообщения для «Работы над ошибками» и прошлые ошибки игрока.

    Берём по несколько сообщений каждой темы, а ошибки из базы отдаём
    движку: куча в selector.pick_next поставит слабые темы вперёд.
    """
    everything = [s for s in storage.load_all_scenarios()
                  if s.get("day") in DAYS]
    scenarios = selector.sample_by_category(
        everything, REVIEW_PER_CATEGORY, random.Random())
    attempts = storage.get_attempts(player["id"])
    return scenarios, selector.errors_from_attempts(attempts, everything)


def start_day(player, day):
    """Загрузить сообщения дня (или режима) и начать новую сессию."""
    errors = {}
    try:
        if day == REVIEW_MODE:
            scenarios, errors = load_review(player)
        else:
            scenarios = storage.load_scenarios(day)
    except storage.StorageError as error:
        st.error(str(error))
        return
    if not scenarios:
        st.warning("На этот день сообщений пока нет.")
        return
    random.shuffle(scenarios)
    st.session_state["game"] = engine.GameSession(player, scenarios, errors)
    st.session_state["game_day"] = day
    st.session_state["last_result"] = None
    st.session_state["bonus_done"] = False
    st.session_state["history"] = []
    st.rerun()


def save(player, scenario_id, action, is_correct, points):
    """Записать ответ в базу; если база сломалась, игра идёт дальше."""
    try:
        storage.save_attempt(player["id"], scenario_id, action,
                             is_correct, points)
    except (ValueError, storage.StorageError) as error:
        st.toast(f"Ответ не сохранился: {error}", icon="⚠️")


def remember(scenario, result):
    """Положить ответ в историю и показать его разбор."""
    st.session_state["history"].append((scenario, mood_of(result)))
    st.session_state["last_result"] = result
    st.rerun()


def show_weak_topics(game):
    """Слабые темы игрока: по ним куча выбирает следующее сообщение."""
    errors = game.errors_by_category
    if errors:
        rows = "".join(
            f"<div>{ui.esc(stats.CATEGORY_NAMES.get(name, name))}: "
            f"<b>{count}</b></div>"
            for name, count in sorted(errors.items(), key=lambda x: -x[1])
        )
    else:
        rows = "<div>Ошибок пока нет — темы идут по очереди.</div>"
    current = game.current
    now = ""
    if current is not None:
        topic = stats.CATEGORY_NAMES.get(current["category"],
                                         current["category"])
        now = ('<div style="margin-top:8px">Сейчас: '
               f"<b>{ui.esc(topic)}</b></div>")
    ui.render('<div class="nv-card"><div class="nv-label">Ошибки по темам'
              f'</div><div class="nv-tip">{rows}{now}</div></div>')


def show_panel(game):
    """Правая панель: день, HP, очки, серия, прогресс по сообщениям."""
    day = st.session_state["game_day"]
    emoji, title, _ = day_info(day)
    label = "Режим" if day == REVIEW_MODE else f"День {day}"
    ui.render(f'<div class="nv-label">{label}</div>'
              f'<h3 style="margin:0 0 12px">{emoji} {title}</h3>')
    color = ui.hp_color(game.hp)
    ui.render(ui.stat_card("HP аккаунта", f"{game.hp}<small>/100</small>",
                           ui.bar(game.hp, color)))
    ui.render(
        '<div class="nv-row">'
        + ui.stat_card("Очки", game.score)
        + ui.stat_card("Серия", f"{game.streak} 🔥" if game.streak else "0")
        + "</div>"
    )
    dots = [f'<div class="nv-dot {mood}"></div>'
            for _, mood in st.session_state["history"]]
    left = len(game.scenarios) + 1 - len(dots)
    if left > 0 and not game.is_over():
        dots.append('<div class="nv-dot now"></div>')
        left -= 1
    dots.extend('<div class="nv-dot"></div>' for _ in range(max(left, 0)))
    ui.render(ui.stat_card(
        "Входящие",
        f"{game.answered}<small>/{len(game.scenarios)}</small>",
        f'<div class="nv-dots">{"".join(dots)}</div>',
    ))
    if day == REVIEW_MODE:
        show_weak_topics(game)
    ui.render(
        '<div class="nv-card"><div class="nv-label">Как играть</div>'
        '<div class="nv-tip">Скам — игнорь или жалуйся. Нормальное — '
        "открывай. Попался — минус HP. Принял нормальное за скам — "
        "минус очки.</div></div>"
    )
    if st.button("Выйти из дня", width="stretch"):
        st.session_state.pop("game", None)
        st.rerun()


def show_scenario(player, game, scenario):
    """Входящее сообщение и кнопки действий."""
    ui.render(ui.phone_screen(scenario, clock(game)))
    ui.render('<div class="nv-gap"></div>')
    for row in (engine.ACTIONS[:2], engine.ACTIONS[2:]):
        columns = st.columns(2)
        for column, action in zip(columns, row):
            if column.button(ACTION_LABELS[action], key=f"act_{action}"):
                result = game.answer(action)
                result["links"] = detector.explain_links(scenario["text"])
                result["scenario"] = scenario
                save(player, result["scenario_id"], action,
                     result["is_correct"], result["points"])
                remember(scenario, result)


def show_last_result(result):
    """Разбор последнего ответа и кнопка «Дальше»."""
    mood = mood_of(result)
    scenario = result.get("scenario")
    verdict = {"good": "✅ Верно", "bad": "💀 Попался",
               "warn": "⚠️ Мимо"}[mood]
    if mood == "warn" and scenario is not None and not scenario["is_scam"]:
        verdict = "🤔 Ложная тревога"
    if scenario is not None:
        ui.render(f'<div class="nv-quote">{ui.esc(scenario["sender"])}: '
                  f'{ui.highlight_links(scenario["text"])}</div>')
    ui.render(ui.result_card(mood, verdict, result["points"],
                             result["explanation"], result.get("links", [])))
    if st.button("Дальше →", key="next", width="stretch"):
        st.session_state["last_result"] = None
        st.rerun()


def bonus_trap_is_due(game):
    """Пора показать окно «+500 очков»: середина дня, ещё не показывали."""
    if st.session_state.get("bonus_done") or game.is_over():
        return False
    return game.answered >= max(1, len(game.scenarios) // 2)


def show_bonus_trap(player, game):
    """Ловушка «бонус за пароль» в виде окна самой игры."""
    ui.render(
        '<div class="nv-gift"><div class="nv-gift-emoji">🎁</div>'
        '<div class="nv-gift-title">+500 очков!</div>'
        f'<div class="nv-gift-text">{ui.esc(traps.BONUS_TRAP["text"])}</div>'
        "</div>"
    )
    with st.form("bonus_trap", border=False):
        typed = st.text_input("Пароль от профиля", type="password",
                              placeholder="Пароль от профиля",
                              label_visibility="collapsed")
        confirm = st.form_submit_button("Забрать +500", type="primary",
                                        width="stretch")
        close = st.form_submit_button("Закрыть", width="stretch")
    if not (confirm or close):
        return
    result = traps.check_bonus_trap(typed if confirm else "")
    game.apply_trap(result)
    save(player, traps.BONUS_TRAP["id"],
         "reply" if result["caught"] else "ignore",
         not result["caught"], result["points"])
    st.session_state["bonus_done"] = True
    trap_scenario = dict(traps.BONUS_TRAP, channel="system", meta=True)
    remember(trap_scenario, {
        "is_correct": not result["caught"],
        "caught": result["caught"],
        "points": result["points"],
        "explanation": result["explanation"],
    })


def show_password_review(game):
    """На дне 3 показать, за сколько взломали бы пароль игрока."""
    review = st.session_state.get("password_review")
    if review is None:
        return
    with st.expander("🔐 Помнишь пароль, который ты придумал при входе?",
                     expanded=game.answered == 0):
        ui.render(f'<div class="nv-slang">{ui.esc(review["slang"])}</div>'
                  f'<div class="nv-explain">{ui.esc(review["text"])}</div>'
                  f'<div class="nv-real"><b>В реале:</b> '
                  f'{ui.esc(review["real_life"])}</div>')


def show_day_over(game):
    """Итог дня внутри телефона."""
    history = st.session_state["history"]
    correct = sum(1 for _, mood in history if mood == "good")
    lost = game.hp <= 0
    emoji, title = ("💀", "Аккаунт угнали") if lost else ("🏆", "День пройден")
    ui.render(
        f'<div class="nv-summary"><div class="nv-summary-emoji">{emoji}</div>'
        f'<div class="nv-summary-title">{title}</div>'
        '<div class="nv-stats">'
        f'<div class="nv-stat"><b>{game.score}</b><span>очков</span></div>'
        f'<div class="nv-stat"><b>{correct}/{len(history)}</b>'
        "<span>верных</span></div>"
        f'<div class="nv-stat"><b>{game.best_streak}</b>'
        "<span>лучшая серия</span></div>"
        f'<div class="nv-stat"><b>{game.hp}</b><span>HP осталось</span></div>'
        "</div></div>"
    )
    if not lost:
        st.balloons()
    if st.button("Сыграть ещё раз", key="again", width="stretch"):
        start_day(game.player, st.session_state["game_day"])
    if st.button("Выбрать другой день", width="stretch"):
        st.session_state.pop("game", None)
        st.rerun()
    st.page_link("pages/4_stats.py", label="Моя статистика", icon="📊")


def choose_day(player):
    """Выбор дня: карточки с темами."""
    ui.render(
        '<div class="nv-hero"><h1>Тебе пишут 📱</h1>'
        f"<p>{ui.esc(player['nick'])}, выбери день. Не всем сообщениям "
        "можно верить, но и не все — скам.</p></div>"
    )
    days = list(DAYS.items())
    for start in range(0, len(days), 2):
        columns = st.columns(2, gap="medium")
        for column, (day, (emoji, title, text)) in zip(
                columns, days[start:start + 2]):
            with column:
                ui.render(
                    f'<div class="nv-day"><div class="nv-day-emoji">{emoji}'
                    f'</div><div class="nv-day-num">День {day}</div>'
                    f'<div class="nv-day-title">{title}</div>'
                    f'<div class="nv-day-text">{text}</div></div>'
                )
                if st.button("Играть", key=f"day_{day}", type="primary",
                             width="stretch"):
                    start_day(player, day)
    emoji, title, text = REVIEW_INFO
    ui.render(
        '<div class="nv-day" style="margin-top:14px">'
        f'<div class="nv-day-emoji">{emoji}</div><div class="nv-day-num">'
        f'Режим</div><div class="nv-day-title">{title}</div>'
        f'<div class="nv-day-text">{text}</div></div>'
    )
    if st.button("Играть", key="day_review", type="primary", width="stretch"):
        start_day(player, REVIEW_MODE)
    ui.render(
        '<div class="nv-day" style="margin-top:14px">'
        '<div class="nv-day-emoji">👔</div><div class="nv-day-num">День 5'
        '</div><div class="nv-day-title">Босс: «служба безопасности '
        'банка»</div><div class="nv-day-text">Ветвящийся звонок: каждый '
        "ответ ведёт в свою ветку.</div></div>"
    )
    if st.button("Принять звонок", key="day_5", type="primary",
                 width="stretch"):
        st.switch_page("pages/2_boss.py")


def main():
    """Собрать экран игры из частей в зависимости от состояния."""
    ui.setup("Игра", "🎮")
    player = st.session_state.get("player")
    if player is None:
        st.info("Сначала войди в профиль на главном экране.")
        st.page_link("app.py", label="Ко входу", icon="🔑")
        return
    game = st.session_state.get("game")
    if game is None:
        choose_day(player)
        return
    day = st.session_state["game_day"]
    phone_col, panel_col = st.columns([1.25, 1], gap="large")
    with phone_col, st.container(key="phone"), st.container(key="screen"):
        ui.render(ui.status_bar(game.hp, clock(game)))
        show_phone_content(player, game, day)
        ui.render(ui.home_indicator())
    with panel_col:
        show_panel(game)


def show_phone_content(player, game, day):
    """Что сейчас на экране телефона: разбор, ловушка, сообщение или итог."""
    if day == PASSWORD_REVIEW_DAY:
        show_password_review(game)
    result = st.session_state.get("last_result")
    if result is not None:
        show_last_result(result)
        return
    if bonus_trap_is_due(game):
        show_bonus_trap(player, game)
        return
    scenario = game.next_scenario()
    if scenario is None:
        show_day_over(game)
        return
    show_scenario(player, game, scenario)


main()
