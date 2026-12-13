"""Экран «Статистика». Участник 2."""

import streamlit as st

from game import stats, storage


def main():
    """Показать цифры, график ошибок и кнопку скачивания отчёта."""
    st.title("Статистика")
    player = st.session_state.get("player")
    if player is None:
        st.info("Сначала войди в профиль на главном экране.")
        return
    try:
        summary = stats.get_summary(player["id"])
        figure = stats.plot_errors(player["id"])
    except storage.StorageError as error:
        st.error(str(error))
        return
    if summary["answers"] == 0:
        st.info("Ты ещё не ответил ни на одно сообщение.")
        return
    answers, accuracy, score = st.columns(3)
    answers.metric("Ответов", summary["answers"])
    accuracy.metric("Верных", f"{summary['accuracy']}%")
    score.metric("Очки", summary["score"])
    st.pyplot(figure)
    st.download_button(
        "Скачать отчёт",
        data=stats.export_report(player["nick"], summary),
        file_name=f"report_{player['nick']}.txt",
        mime="text/plain",
    )


main()
