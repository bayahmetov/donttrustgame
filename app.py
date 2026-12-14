"""Главный экран: вход и регистрация. Участник 2."""

import streamlit as st

import ui
from game import storage, traps


def show_login_form():
    """Форма входа для игрока, у которого уже есть профиль."""
    with st.form("login"):
        nick = st.text_input("Ник")
        password = st.text_input("Пароль", type="password")
        pressed = st.form_submit_button("Войти")
    if not pressed:
        return
    try:
        player = storage.check_login(nick, password)
    except storage.StorageError as error:
        st.error(str(error))
        return
    if player is None:
        st.error("Неверный ник или пароль.")
        return
    st.session_state["player"] = player
    st.session_state["password_review"] = traps.review_password(password)
    st.rerun()


def show_register_form():
    """Форма создания нового профиля."""
    with st.form("register"):
        nick = st.text_input("Придумай ник")
        password = st.text_input(
            "Придумай пароль для игры",
            type="password",
            help="Не вводи сюда свои настоящие пароли.",
        )
        pressed = st.form_submit_button("Создать профиль")
    if not pressed:
        return
    try:
        player = storage.create_player(nick, password)
    except (ValueError, storage.StorageError) as error:
        st.error(str(error))
        return
    st.session_state["player"] = player
    st.session_state["password_review"] = traps.review_password(password)
    st.rerun()


def main():
    """Показать вход и регистрацию или приветствие, если игрок уже вошёл."""
    ui.setup("Вход", "📱")
    player = st.session_state.get("player")
    if player is not None:
        ui.render(
            '<div class="nv-hero"><h1>Привет, '
            f'{ui.esc(player["nick"])} 👋</h1>'
            "<p>Телефон уже вибрирует. Посмотрим, кто тебе пишет.</p></div>"
        )
        game_col, board_col, stats_col = st.columns(3)
        game_col.page_link("pages/1_game.py", label="Играть", icon="🎮")
        board_col.page_link("pages/3_leaderboard.py", label="Лидерборд",
                            icon="🏆")
        stats_col.page_link("pages/4_stats.py", label="Статистика",
                            icon="📊")
        st.write("")
        if st.button("Выйти из профиля"):
            del st.session_state["player"]
            st.session_state.pop("password_review", None)
            st.session_state.pop("game", None)
            st.rerun()
        return
    intro_col, form_col = st.columns([1.1, 1], gap="large")
    with intro_col:
        ui.render(
            '<div class="nv-hero"><h1>Не ведись 📱</h1>'
            "<p>Симулятор телефона, где тебя пытаются развести: письма, "
            "SMS, звонки, QR-коды. А иногда — и сама игра.</p></div>"
            '<div class="nv-card"><div class="nv-tip">'
            "🎣 Фишинг и сайты-двойники<br>"
            "🎭 Соц. инженерия и угнанные аккаунты<br>"
            "🔐 Пароли и коды из SMS<br>"
            "📶 Wi-Fi, QR и приложения<br>"
            "👔 Босс: «служба безопасности банка»</div></div>"
        )
    with form_col, st.container(border=True):
        login_tab, register_tab = st.tabs(["Вход", "Регистрация"])
        with login_tab:
            show_login_form()
        with register_tab:
            show_register_form()


main()
