"""Экран «Босс»: звонок «службы безопасности банка». Участник 1."""

import streamlit as st

import ui
from game import dialog, storage

BOSS_ID = "boss"
HINT_COST = 10
SECONDS_PER_LINE = 23
ENDING_MOODS = {"safe": "good", "partial": "warn", "lose": "bad"}


def start_call():
    """Начать новый разговор с боссом."""
    try:
        graph = dialog.load_boss()
    except storage.StorageError as error:
        st.error(str(error))
        return
    talk = dialog.Dialog(graph)
    st.session_state["boss"] = talk
    st.session_state["boss_log"] = [("boss", talk.node["text"])]
    st.session_state["boss_hint"] = None
    st.session_state["boss_hints_used"] = 0
    st.session_state["boss_saved"] = False
    st.rerun()


def call_timer(talk):
    """Сколько длится звонок: растёт с каждой репликой."""
    seconds = len(talk.path) * SECONDS_PER_LINE
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def show_header(talk):
    """Шапка звонка: кто звонит и сколько идёт разговор."""
    ui.render(
        '<div class="nv-callscr nv-callmini">'
        '<div class="nv-call-avatar nv-small">🏦</div><div>'
        f'<div class="nv-call-name">{ui.esc(talk.graph["caller"])}</div>'
        f'<div class="nv-call-state">📞 {call_timer(talk)}</div></div></div>'
    )


def show_log():
    """Переписка звонка: слева босс, справа игрок."""
    bubbles = []
    for who, text in st.session_state["boss_log"]:
        side = " me" if who == "me" else ""
        bubbles.append(f'<div class="nv-bubble call{side}">{ui.esc(text)}'
                       "</div>")
    ui.render(f'<div class="nv-call-log">{"".join(bubbles)}</div>')


def show_choices(talk):
    """Кнопки ответов и подсказка (BFS ищет кратчайший безопасный путь)."""
    hint = st.session_state["boss_hint"]
    for index, choice in enumerate(talk.choices()):
        label = choice["text"]
        if index == hint:
            label = "💡 " + label
        if st.button(label, key=f"choice_{len(talk.path)}_{index}",
                     width="stretch"):
            st.session_state["boss_log"].append(("me", choice["text"]))
            talk.choose(index)
            st.session_state["boss_log"].append(
                ("boss", talk.node.get("text", "Звонок завершён."))
            )
            st.session_state["boss_hint"] = None
            st.rerun()
    if hint is None and st.button(f"Подсказка (−{HINT_COST} очков)",
                                  key="hint", width="stretch"):
        st.session_state["boss_hint"] = talk.hint()
        st.session_state["boss_hints_used"] += 1
        st.rerun()


def final_points(talk):
    """Очки за концовку минус штраф за подсказки."""
    hints = st.session_state["boss_hints_used"]
    return talk.node["points"] - HINT_COST * hints


def save_result(player, talk):
    """Записать итог босса в базу один раз."""
    if st.session_state["boss_saved"]:
        return
    st.session_state["boss_saved"] = True
    try:
        storage.save_attempt(player["id"], BOSS_ID, talk.node_id,
                             talk.node["ending"] == dialog.SAFE_ENDING,
                             final_points(talk))
    except (ValueError, storage.StorageError) as error:
        st.toast(f"Результат не сохранился: {error}", icon="⚠️")


def best_path_text(graph):
    """Ответы на кратчайшем безопасном пути (BFS) — для разбора."""
    path = dialog.shortest_safe_path(graph)
    if not path:
        return ""
    steps = []
    for node_id, next_id in zip(path, path[1:]):
        for choice in graph["nodes"][node_id]["choices"]:
            if choice["next"] == next_id:
                steps.append(f"«{ui.esc(choice['text'])}»")
                break
    return " → ".join(steps)


def show_ending(player, talk):
    """Итог разговора: концовка, разбор и лучший путь."""
    save_result(player, talk)
    node = talk.node
    mood = ENDING_MOODS[node["ending"]]
    ui.render(ui.result_card(mood, node["title"], final_points(talk),
                             node["explanation"]))
    ui.render(
        '<div class="nv-real" style="margin-top:0">'
        "<b>Кратчайший безопасный путь:</b> "
        f"{best_path_text(talk.graph)}</div>"
    )
    if mood == "good":
        st.balloons()
    if st.button("Позвонить ещё раз", key="again", width="stretch"):
        start_call()
    st.page_link("pages/4_stats.py", label="Моя статистика", icon="📊")


def show_intro():
    """Экран до звонка."""
    ui.render(
        '<div class="nv-hero"><h1>Босс 👔</h1>'
        "<p>Последний уровень. Тебе звонит «служба безопасности банка». "
        "Каждый твой ответ уводит разговор в свою ветку. Дойдёшь до "
        "безопасного финала?</p></div>"
    )
    if st.button("📞 Принять звонок", type="primary"):
        start_call()


def show_panel(talk):
    """Правая панель: HP, ход разговора, подсказки."""
    ui.render(ui.stat_card("HP аккаунта", f"{talk.hp}<small>/100</small>",
                           ui.bar(talk.hp, ui.hp_color(talk.hp))))
    ui.render(
        '<div class="nv-row">'
        + ui.stat_card("Реплик", len(talk.path) - 1)
        + ui.stat_card("Подсказок", st.session_state["boss_hints_used"])
        + "</div>"
    )
    ui.render(
        '<div class="nv-card"><div class="nv-label">Красные флаги</div>'
        '<div class="nv-tip">Звонят сами · торопят · пугают · просят '
        "номер карты, код из SMS или поставить приложение.</div></div>"
    )
    if st.button("Положить трубку и выйти", width="stretch"):
        st.session_state.pop("boss", None)
        st.rerun()


def main():
    """Собрать экран босса."""
    ui.setup("Босс", "👔")
    player = st.session_state.get("player")
    if player is None:
        st.info("Сначала войди в профиль на главном экране.")
        st.page_link("app.py", label="Ко входу", icon="🔑")
        return
    talk = st.session_state.get("boss")
    if talk is None:
        show_intro()
        return
    phone_col, panel_col = st.columns([1.25, 1], gap="large")
    with panel_col:
        show_panel(talk)
    with phone_col, st.container(key="phone"), st.container(key="screen"):
        ui.render(ui.status_bar(talk.hp, "09:41"))
        show_header(talk)
        show_log()
        if talk.is_over():
            show_ending(player, talk)
        else:
            show_choices(talk)
        ui.render(ui.home_indicator())


main()
