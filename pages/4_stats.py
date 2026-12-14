"""Экран «Статистика». Участник 2."""

import streamlit as st

import ui
from game import stats, storage


def main():
    """Показать цифры, график ошибок и кнопку скачивания отчёта."""
    ui.setup("Статистика", "📊")
    st.title("📊 Статистика")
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
    ui.render(
        '<div class="nv-row">'
        + ui.stat_card("Ответов", summary["answers"])
        + ui.stat_card("Верных", f"{summary['accuracy']}%",
                       ui.bar(summary["accuracy"], "#16a34a"))
        + ui.stat_card("Очки", summary["score"])
        + "</div>"
    )
    st.pyplot(figure)
    st.download_button(
        "Скачать отчёт",
        data=stats.export_report(player["nick"], summary),
        file_name=f"report_{player['nick']}.txt",
        mime="text/plain",
    )


main()
