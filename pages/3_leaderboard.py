"""Экран «Лидерборд». Участник 2."""

import streamlit as st

from game import storage


def main():
    """Показать таблицу лучших игроков."""
    st.title("Лидерборд")
    try:
        leaders = storage.get_leaderboard()
    except storage.StorageError as error:
        st.error(str(error))
        return
    if not leaders:
        st.info("Пока никто не играл. Будь первым.")
        return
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
