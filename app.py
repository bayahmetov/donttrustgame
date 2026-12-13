"""Главный экран: вход и регистрация. Участник 2."""

import streamlit as st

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
    st.set_page_config(page_title="Не ведись", page_icon="📱")
    st.title("Не ведись")
    player = st.session_state.get("player")
    if player is not None:
        st.success(f"Ты в игре, {player['nick']}. Открой «game» в меню слева.")
        if st.button("Выйти"):
            del st.session_state["player"]
            st.session_state.pop("password_review", None)
            st.rerun()
        return
    st.write("Тебе будут писать. Не всем можно верить.")
    login_tab, register_tab = st.tabs(["Вход", "Регистрация"])
    with login_tab:
        show_login_form()
    with register_tab:
        show_register_form()


main()
