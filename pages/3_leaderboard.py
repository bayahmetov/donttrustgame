"""Экран «Лидерборд». Участник 2."""

import streamlit as st

import ui
from game import storage


MEDALS = ("🥇", "🥈", "🥉")


def show_podium(top):
    """Карточки первых трёх мест."""
    columns = st.columns(3)
    for column, medal, leader in zip(columns, MEDALS, top):
        column.markdown(
            ui.stat_card(f"{medal} {leader['nick']}", leader["score"],
                         f"<div class='nv-tip'>ответов: "
                         f"{leader['answers']}</div>"),
            unsafe_allow_html=True,
        )


def main():
    """Показать таблицу лучших игроков."""
    ui.setup("Лидерборд", "🏆")
    st.title("🏆 Лидерборд")
    try:
        leaders = storage.get_leaderboard()
    except storage.StorageError as error:
        st.error(str(error))
        return
    if not leaders:
        st.info("Пока никто не играл. Будь первым.")
        return
    show_podium(leaders[:3])
    rows = [
        {
            "Место": place,
            "Ник": leader["nick"],
            "Очки": leader["score"],
            "Ответов": leader["answers"],
        }
        for place, leader in enumerate(leaders, start=1)
    ]
    st.dataframe(rows, hide_index=True)


main()
