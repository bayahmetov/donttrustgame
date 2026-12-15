"""Презентация проекта «Не ведись» прямо в Streamlit. Участник 1.

Запуск:  streamlit run presentation.py --server.port 8502
Листать: кнопки внизу или стрелки ← → на клавиатуре.
По умолчанию 5-минутная версия (9 слайдов), все 13 — ?full=1.
Для PDF: кнопка «PDF» или ?print=1 — все слайды подряд.

Слайды на английском. Живые блоки вызывают настоящий код игры
из game/ и ui.py, поэтому всё, что видно на слайдах, — реальная работа
программы, а не картинки.
"""

import copy
import hashlib
import inspect
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import streamlit as st

import deck_style as ds
import ui
from game import detector, dialog, engine, selector, storage

ROOT = Path(__file__).parent
GAME_URL = "http://localhost:8501"
REPO_URL = "https://github.com/bayahmetov/donttrustgame"
TEAM = (
    ("Yerassyl Nurpeissov", "Participant 1",
     "Game engine · heap · boss graph · game & boss screens · design"),
    ("Aidar Sartayev", "Participant 2",
     "SQLite storage · Levenshtein · passwords · stats & charts"),
)
CATEGORIES = (
    ("phishing", "Phishing", "Day 1"),
    ("social", "Social engineering", "Day 2"),
    ("passwords", "Passwords & 2FA", "Day 3"),
    ("devices", "Wi-Fi, QR & apps", "Day 4"),
)
ACTION_LABELS = {
    "open": "📖 Открыть",
    "reply": "💬 Ответить",
    "ignore": "🙈 Игнорить",
    "report": "🚩 Пожаловаться",
}
DEMO_IDS = ("d1_001", "d2_001", "d1_004", "d3_001", "d4_001")
TEST_NOTES = {
    "test_detector": "Levenshtein, fake links, password strength",
    "test_storage": "sign-up, login, salted hash, leaderboard",
    "test_engine": "points, streaks, HP, report-on-scam rule",
    "test_dialog": "boss graph, DFS, BFS, hint",
    "test_traps": "+500 bonus trap, password review",
    "test_stats": "summary by topic, chart, report",
    "test_selector": "heap order, weak topics first",
    "test_scenarios_format": "message format, unique ids",
    "test_content": "all days complete, every fake link explained",
}
HEAP_DEMO_PER_DAY = 2
NODE_BOX = (132, 36)
NODE_POSITIONS = {
    "hello": (90, 250),
    "end_safe_fast": (310, 50),
    "panic": (310, 170),
    "suspect": (310, 410),
    "card": (560, 60),
    "check": (560, 180),
    "dodge": (560, 300),
    "pressure": (720, 430),
    "end_app": (880, 40),
    "end_partial": (880, 120),
    "end_safe": (880, 250),
    "end_code": (880, 370),
}
TIME_UNITS = (
    (31_536_000, "year"),
    (86_400, "day"),
    (3_600, "hour"),
    (60, "minute"),
    (1, "second"),
)


# ---------- данные для живых блоков ----------

@st.cache_data(show_spinner=False)
def load_scenarios():
    """Все сообщения игры по id; пустой словарь, если файл недоступен."""
    try:
        return {s["id"]: s for s in storage.load_all_scenarios()}
    except storage.StorageError:
        return {}


@st.cache_data(show_spinner=False)
def load_boss_graph():
    """Граф босса из data/boss.json."""
    return dialog.load_boss()


@st.cache_data(show_spinner=False)
def collect_tests():
    """Сколько тестов в каждом файле, по данным pytest --collect-only."""
    try:
        run = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", "-q"],
            cwd=ROOT, capture_output=True, text=True, timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {}
    counts = {}
    for line in run.stdout.splitlines():
        if "::" in line:
            name = Path(line.split("::")[0]).stem
            counts[name] = counts.get(name, 0) + 1
    return counts


def source_of(function):
    """Исходный код функции без докстринга — показываем на слайде."""
    result, in_doc, done = [], False, False
    for line in inspect.getsource(function).splitlines():
        text = line.strip()
        if not done and not in_doc and text.startswith('"""'):
            done = len(text) > 3 and text.endswith('"""')
            in_doc = not done
            continue
        if in_doc:
            if text.endswith('"""'):
                in_doc, done = False, True
            continue
        result.append(line)
    return "\n".join(result)


def english_time(seconds):
    """Перевести секунды в «3 hours», «2 years» и т. п."""
    if seconds >= detector.MILLION_YEARS:
        return "over a million years"
    for size, name in TIME_UNITS:
        if seconds >= size:
            value = seconds // size
            return f"{value:,} {name}{'' if value == 1 else 's'}"
    return "instantly"


# ---------- общие кусочки ----------

def phone(scenario, hp=100, clock="09:41", inside=None, key=""):
    """Нарисовать телефон из игры с сообщением; inside — что ещё внутри.

    key — хвост ключа, чтобы на одной странице печати было два телефона.
    """
    with st.container(key=f"phone{key}"), st.container(key=f"screen{key}"):
        ui.render(ui.status_bar(hp, clock))
        ui.render(ui.phone_screen(scenario, clock))
        if inside is not None:
            inside()
        ui.render(ui.home_indicator())


def show(markup):
    """Короткое имя для вывода HTML."""
    st.markdown(markup, unsafe_allow_html=True)


# ---------- слайды ----------

def slide_title():
    """Титул: название, тема, команда."""
    scenarios = load_scenarios()
    tests = sum(collect_tests().values())
    left, right = st.columns([1.3, 1], gap="large")
    with left:
        show(ds.kicker("Final project", "Title 12 · Intermediate · Python"))
        show('<div class="cx-hero">Don\'t<br>fall<br>for it</div>')
        show('<div class="cx-sub"><b>«Не ведись»</b> — a phone simulator '
             "that trains people to spot scams before the scams spot "
             "them.</div>")
        cards = "".join(
            ds.panel(role, f"<b>{ds.esc(name)}</b><br>"
                     f'<span style="color:#8b929b;font-size:14px">'
                     f"{ds.esc(work)}</span>", 0.5 + i * 0.15)
            for i, (name, role, work) in enumerate(TEAM)
        )
        show(f'<div class="cx-grid two" style="margin-top:28px">'
             f"{cards}</div>")
    with right:
        show(f"<div>{ds.WEDGE_SVG}</div>")
        show('<div class="cx-grid three" style="margin-top:20px">'
             + ds.stat(5, "game days", 0.6)
             + ds.stat(len(scenarios), "messages", 0.75)
             + ds.stat(tests, "tests", 0.9) + "</div>")


def slide_problem():
    """Проблема: мошенники ломают не телефоны, а людей."""
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        show(ds.kicker(number(), "The problem"))
        show(ds.headline(
            "Scams don't hack phones.<br>They hack people.",
            "Phishing links, calls from a «bank security service», "
            "fake giveaways. Antivirus can't stop you from "
            "<b>typing the code yourself</b>. Only practice can."))
        levers = (
            ("Urgency", "«Confirm within 30 minutes»"),
            ("Authority", "«Security service of your bank»"),
            ("Greed", "«+500 points for your password»"),
            ("Fear", "«Your account is blocked»"),
        )
        show('<div class="cx-grid two" style="margin-top:26px">' + "".join(
            ds.panel(title, ds.esc(text), 0.35 + i * 0.1)
            for i, (title, text) in enumerate(levers)) + "</div>")
    with right:
        scenario = load_scenarios().get("d1_001")
        if scenario:
            phone(scenario, key="_problem")
            show('<div class="cx-cap">Day 1 · real in-game message · '
                 "content in Russian</div>")


def slide_game():
    """Как устроена игра + живой мини-раунд на настоящем движке."""
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        show(ds.kicker(number(), "The game"))
        show(ds.headline("Five days.<br>Four buttons.<br>One scammer."))
        days = "".join(ds.chip(f"{day} · {name}")
                       for _, name, day in CATEGORIES)
        show(f"<div>{days}{ds.chip('Day 5 · Boss call', 'solid')}</div>")
        show(ds.bullets([
            "<b>Open · Reply · Ignore · Report</b> — four choices for "
            "every message",
            "Right → <b>+10</b> and an explanation. Scammed → you lose "
            "<b>HP</b>, the battery",
            "<b>Meta-traps:</b> the game itself tries to scam you — "
            "fake update, cheat code, «+500 for your password»",
        ]))
    with right:
        live_round()


def live_round():
    """Мини-раунд: одно сообщение, четыре кнопки, разбор от GameSession."""
    scenarios = load_scenarios()
    ids = [i for i in DEMO_IDS if i in scenarios]
    if not ids:
        st.warning("scenarios.json not available")
        return
    index = st.session_state.get("demo_index", 0) % len(ids)
    scenario = scenarios[ids[index]]
    answer = st.session_state.get("demo_answer")

    def inside():
        """Кнопки ответа или разбор внутри экрана телефона."""
        if answer is None:
            ui.render('<div class="nv-gap"></div>')
            for row in (engine.ACTIONS[:2], engine.ACTIONS[2:]):
                for column, action in zip(st.columns(2), row):
                    if column.button(ACTION_LABELS[action],
                                     key=f"act_{action}"):
                        st.session_state["demo_answer"] = action
                        st.rerun()
            return
        game = engine.GameSession({"id": 0, "nick": "demo"}, [scenario])
        game.next_scenario()
        result = game.answer(answer)
        mood = ("good" if result["is_correct"]
                else "bad" if result["caught"] else "warn")
        verdict = {"good": "✅ Верно", "bad": "💀 Попался",
                   "warn": "⚠️ Мимо"}[mood]
        if mood == "warn" and not scenario["is_scam"]:
            verdict = "🤔 Ложная тревога"
        ui.render(ui.result_card(mood, verdict, result["points"],
                                 result["explanation"],
                                 detector.explain_links(scenario["text"])))

    phone(scenario, inside=inside)
    if st.button("Next message  →", key="cx_demo_next", width="stretch"):
        st.session_state["demo_index"] = index + 1
        st.session_state["demo_answer"] = None
        st.rerun()
    show('<div class="cx-cap">Live · real GameSession.answer() · '
         "detector.explain_links()</div>")


def slide_architecture():
    """Архитектура слоями и кто что делал."""
    show(ds.kicker(number(), "Architecture & team"))
    show(ds.headline("Three layers. Two people.",
                     "<b>game/</b> never imports Streamlit, so all logic "
                     "is plain Python and can be tested without the UI."))
    p1 = ds.owner("P1")
    p2 = ds.owner("P2")
    layers = (
        ("Interface · Streamlit",
         f"app.py — login {p2}<br>1_game.py — phone {p1}<br>"
         f"2_boss.py — boss call {p1}<br>3_leaderboard · 4_stats {p2}<br>"
         f"ui.py — design system {p1}"),
        ("Logic · game/",
         f"engine.py — score, HP, streaks {p1}<br>"
         f"selector.py — heap {p1}<br>dialog.py — graph, DFS, BFS {p1}<br>"
         f"storage.py — SQLite, hashing {p2}<br>"
         f"detector.py — Levenshtein {p2}<br>"
         f"stats.py — charts {p2}<br>traps.py {p2}"),
        ("Data",
         "scenarios.json — 40 messages, 4 days<br>"
         "boss.json — dialog graph<br>game.db — SQLite: players, "
         "attempts<br><br>Texts: days 1–2 + boss " + p1
         + "<br>Texts: days 3–4 " + p2),
    )
    show('<div class="cx-grid three" style="margin-top:22px">' + "".join(
        ds.panel(f"{i + 1:02d} · {title}", body, 0.25 + i * 0.15)
        for i, (title, body) in enumerate(layers)) + "</div>")
    show('<div class="cx-sub" style="margin-top:12px">Libraries: '
         "<b>streamlit</b>, <b>matplotlib</b>, <b>pytest</b>. Everything "
         "else is the Python standard library: heapq, collections, "
         "sqlite3, hashlib, json, re.</div>")


def slide_structures():
    """Какие структуры данных и почему именно они."""
    show(ds.kicker(number(), "Data structures"))
    show(ds.headline("The right structure for each job."))
    rows = (
        ("deque", "engine · inbox", "The queue of incoming messages"),
        ("dict", "errors_by_category", "Count mistakes per topic in O(1)"),
        ("heap", "selector.pick_next",
         "Always get the weakest topic first"),
        ("stack", "dialog · DFS", "Go deep to prove an ending is reachable"),
        ("set", "DFS visited · trusted domains",
         "O(1) «seen it?» — stops loops on the cycle"),
        ("queue + dict", "dialog · BFS",
         "Level by level → shortest path; came_from rebuilds it"),
        ("2-D table", "detector.levenshtein",
         "Dynamic programming, O(n·m)"),
        ("classes", "GameSession · Dialog",
         "State and rules in one place, easy to test"),
        ("SQLite", "storage", "Players and answers survive restarts"),
        ("JSON", "scenarios · boss", "Content is separate from code"),
    )
    body = "".join(
        f"<tr{ds.delay(0.15 + i * 0.05)}><td>{ds.esc(a)}</td>"
        f"<td>{ds.esc(b)}</td><td>{ds.esc(c)}</td></tr>"
        for i, (a, b, c) in enumerate(rows))
    show('<table class="cx-table"><tr><th>Structure</th><th>Where</th>'
         f"<th>Why</th></tr>{body}</table>")


def slide_heap():
    """Куча: адаптивный выбор сообщения, с живой очередью."""
    left, right = st.columns([1, 1.05], gap="large")
    with left:
        show(ds.kicker(number(), "Algorithm 1 · Heap") + ds.owner("P1"))
        show(ds.headline("Train the weakest skill first.",
                         "After every mistake the game re-ranks the inbox. "
                         "The topic you fail most comes next."))
        show(ds.code_block(source_of(selector.pick_next)))
        show(ds.bullets([
            "<b>(-errors, index)</b>: heapq pops the smallest, so the "
            "minus puts the most mistakes on top",
            "Ties keep the original order (by index)",
            "<b>O(n log n)</b> per pick, n ≤ 10 per day — instant",
        ], wait=0.4))
    with right:
        show('<div class="cx-pt" style="margin-top:6px">Live · set past '
             "mistakes per topic</div>")
        errors = {}
        columns = st.columns(4)
        for column, (category, name, _) in zip(columns, CATEGORIES):
            errors[category] = column.slider(name, 0, 5, 0,
                                             key=f"heap_{category}")
        show(heap_queue(errors))


def heap_queue(errors):
    """Порядок, в котором selector.pick_next выдаст сообщения."""
    scenarios = list(load_scenarios().values())
    inbox = []
    for category, _, _ in CATEGORIES:
        same = [s for s in scenarios if s["category"] == category]
        inbox.extend(same[:HEAP_DEMO_PER_DAY])
    names = {category: name for category, name, _ in CATEGORIES}
    rows = []
    while inbox:
        picked = selector.pick_next(inbox, errors)
        inbox.remove(picked)
        position = len(rows)
        top = " top" if position == 0 else ""
        priority = -errors.get(picked["category"], 0)
        rows.append(
            f'<div class="cx-q{top}"{ds.delay(position * 0.06)}>'
            f'<div class="n">{position + 1:02d}</div>'
            f'<div class="t"><b>{ds.esc(names[picked["category"]])}</b>'
            f" · {ds.esc(picked['sender'])}</div>"
            f'<div class="p">priority {priority}</div></div>'
        )
    return "".join(rows)


def slide_boss():
    """Граф босса: DFS-проверка и BFS-подсказка на живом графе."""
    graph = load_boss_graph()
    left, right = st.columns([1, 1.55], gap="large")
    with left:
        show(ds.kicker(number(), "Algorithms 2 & 3 · Graph") + ds.owner("P1"))
        show(ds.headline("The boss is a graph.",
                         "Day 5: a call from «bank security». Every reply "
                         "is an edge, every ending is a node."))
        nodes = graph["nodes"]
        edges = sum(len(n.get("choices", [])) for n in nodes.values())
        show(ds.bullets([
            f"<b>{len(nodes)} nodes · {edges} edges · 1 cycle</b> "
            "(dodge ↔ pressure)",
            "<b>DFS</b> on load: from every node an ending must be "
            "reachable. <b>visited</b> stops it looping on the cycle. "
            "O(V + E)",
            "<b>BFS</b> for the hint button (−10 points): the first safe "
            "ending found is the closest one. O(V + E)",
            "Broken graph → <b>StorageError</b>, not a crash",
        ]))
        problems = dialog.validate_graph(graph)
        verdict = ("DFS check: graph valid" if not problems
                   else f"DFS check: {len(problems)} problems")
        show(ds.chip(verdict, "green" if not problems else "red"))
    with right:
        starts = [n for n in NODE_POSITIONS if "ending" not in
                  graph["nodes"][n]]
        current = st.session_state.get("boss_start", "hello")
        show('<div class="cx-pt">Live · BFS shortest safe path from</div>')
        for row in (starts[:4], starts[4:]):
            for column, node_id in zip(st.columns(4), row):
                kind = "primary" if node_id == current else "secondary"
                if column.button(node_id, key=f"cx_start_{node_id}",
                                 type=kind, width="stretch"):
                    st.session_state["boss_start"] = node_id
                    st.rerun()
        path = dialog.shortest_safe_path(graph, current) or []
        show(graph_svg(graph, path))
        show(f'<div class="cx-cap">BFS path: '
             f'{ds.esc(" → ".join(path) or "none")}</div>')


def border_point(center, other):
    """Точка на краю прямоугольника узла по направлению к other."""
    (x, y), (ox, oy) = center, other
    dx, dy = ox - x, oy - y
    half_w, half_h = NODE_BOX[0] / 2 + 4, NODE_BOX[1] / 2 + 4
    scale = min(half_w / abs(dx) if dx else float("inf"),
                half_h / abs(dy) if dy else float("inf"))
    return x + dx * scale, y + dy * scale


def edge_path(start, end):
    """Изогнутая линия от узла к узлу (встречные рёбра не слипаются)."""
    x1, y1 = border_point(start, end)
    x2, y2 = border_point(end, start)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    length = max(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5, 1)
    cx = mx - (y2 - y1) / length * 22
    cy = my + (x2 - x1) / length * 22
    return f"M{x1:.0f} {y1:.0f} Q{cx:.0f} {cy:.0f} {x2:.0f} {y2:.0f}", (
        (mx + cx) / 2, (my + cy) / 2)


def graph_svg(graph, path):
    """Граф босса в SVG; рёбра пути BFS светятся."""
    hot_pairs = set(zip(path, path[1:]))
    edges, hot, labels = [], [], []
    number = 0
    for node_id, node in graph["nodes"].items():
        for choice in node.get("choices", []):
            start = NODE_POSITIONS[node_id]
            end = NODE_POSITIONS[choice["next"]]
            d, (lx, ly) = edge_path(start, end)
            edges.append(f'<path class="edge" d="{d}" marker-end="url(#a)"'
                         f'{ds.delay(number * 0.05)}/>')
            if (node_id, choice["next"]) in hot_pairs:
                hot.append(f'<path class="hot" d="{d}" '
                           'marker-end="url(#h)"/>')
            if choice.get("damage"):
                labels.append(f'<text class="dmg" x="{lx:.0f}" '
                              f'y="{ly:.0f}">−{choice["damage"]}</text>')
            number += 1
    nodes = []
    w, h = NODE_BOX
    for i, (node_id, (x, y)) in enumerate(NODE_POSITIONS.items()):
        kind = graph["nodes"][node_id].get("ending", "")
        state = " on" if node_id in path else ""
        state += " here" if path and node_id == path[0] else ""
        left, top = x - w / 2, y - h / 2
        cut = 9
        points = (f"{left + cut},{top} {left + w},{top} "
                  f"{left + w},{top + h - cut} {left + w - cut},{top + h} "
                  f"{left},{top + h} {left},{top + cut}")
        nodes.append(
            f'<g class="node {kind}{state}"{ds.delay(0.3 + i * 0.04)}>'
            f'<polygon points="{points}"/>'
            f'<text x="{x}" y="{y + 4}" text-anchor="middle">'
            f"{node_id.upper()}</text></g>")
    markers = (
        '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto">'
        '<path d="M0 0 L10 5 L0 10 z" fill="#4a5058"/></marker>'
        '<marker id="h" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto">'
        '<path d="M0 0 L10 5 L0 10 z" fill="#fff"/></marker></defs>'
    )
    return (f'<div><svg class="cx-graph" viewBox="0 0 980 480">{markers}'
            f'{"".join(edges)}{"".join(hot)}{"".join(labels)}'
            f'{"".join(nodes)}</svg></div>')


def slide_levenshtein():
    """Левенштейн: живая проверка ссылки и таблица динамики."""
    left, right = st.columns([1, 1.15], gap="large")
    with left:
        show(ds.kicker(number(), "Algorithm 4 · Levenshtein") + ds.owner("P2"))
        show(ds.headline("One letter away from your money.",
                         "Fake domains copy real ones with 1–2 edits. "
                         "The edit distance catches them."))
        show(ds.code_block(
            "# table[i][j] = edits to turn first[:i] into second[:j]\n"
            "table[i][j] = min(\n"
            "    table[i - 1][j] + 1,         # delete\n"
            "    table[i][j - 1] + 1,         # insert\n"
            "    table[i - 1][j - 1] + cost,  # replace / keep\n"
            ")"))
        show(ds.bullets([
            "Compare with a <b>whitelist</b> of real domains (frozenset)",
            "Distance <b>1–2</b> → «lookalike», 0 with another zone → fake",
            "<b>O(n·m)</b> time and memory, n, m = domain lengths",
            "Passwords: never stored — only a <b>salted PBKDF2 hash</b>",
        ], wait=0.4))
    with right:
        url = st.text_input("Live · paste a link",
                            "https://barys-pay.co/login", key="lev_url")
        show(link_report(url))


def link_report(url):
    """Вердикт detector.check_link и таблица расстояния для ссылки."""
    result = detector.check_link(url)
    tone = {"trusted": "green", "lookalike": "red",
            "unknown": "amber"}.get(result["verdict"], "")
    head = ds.chip(result["verdict"], tone)
    if result["domain"] is None:
        return head + ds.panel("", "That is not a link.")
    name = result["domain"].split(".")[-2] if "." in result[
        "domain"] else result["domain"]
    targets = [d.split(".")[0] for d in sorted(detector.TRUSTED_DOMAINS)]
    target = (result["closest"].split(".")[0] if result["closest"]
              else min(targets, key=lambda t: detector.levenshtein(name, t)))
    distance = detector.levenshtein(name, target)
    info = (f"domain <b>{ds.esc(result['domain'])}</b> · closest real "
            f"<b>{ds.esc(target)}</b> · distance <b>{distance}</b>")
    reasons = "".join(f"<div>{ds.esc(r)}</div>" for r in result["reasons"])
    if reasons:
        info += '<div style="color:#8b929b;font-size:14px;margin-top:6px">'
        info += f"detector (RU): {reasons}</div>"
    return head + ds.panel("", info) + dp_table(name[:16], target[:16])


def dp_table(first, second):
    """HTML-таблица Левенштейна с подсвеченным путём правок.

    Только для показа на слайде: та же формула, что в detector.levenshtein,
    но сохраняем всю таблицу, чтобы нарисовать её.
    """
    rows, cols = len(first) + 1, len(second) + 1
    table = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        table[i][0] = i
    for j in range(cols):
        table[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if first[i - 1] == second[j - 1] else 1
            table[i][j] = min(table[i - 1][j] + 1, table[i][j - 1] + 1,
                              table[i - 1][j - 1] + cost)
    path, i, j = set(), rows - 1, cols - 1
    while i > 0 or j > 0:
        path.add((i, j))
        cost = 1 if i and j and first[i - 1] != second[j - 1] else 0
        if i and j and table[i][j] == table[i - 1][j - 1] + cost:
            i, j = i - 1, j - 1
        elif i and table[i][j] == table[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    path.add((0, 0))
    head = "<tr><th></th><th></th>" + "".join(
        f"<th>{ds.esc(c)}</th>" for c in second) + "</tr>"
    body = []
    for i in range(rows):
        label = ds.esc(first[i - 1]) if i else ""
        cells = []
        for j in range(cols):
            css = "final" if (i, j) == (rows - 1, cols - 1) else (
                "path" if (i, j) in path else "")
            cells.append(f'<td class="{css}"{ds.delay((i + j) * 0.025)}>'
                         f"{table[i][j]}</td>")
        body.append(f"<tr><th>{label}</th>{''.join(cells)}</tr>")
    return f'<table class="cx-dp">{head}{"".join(body)}</table>'


def slide_passwords():
    """Пароли: хеш с солью и оценка времени подбора."""
    left, right = st.columns([1, 1.1], gap="large")
    with left:
        show(ds.kicker(number(), "Passwords") + ds.owner("P2"))
        show(ds.headline("We never store your password.",
                         "Only a salted hash. Even we can't read it."))
        show(ds.bullets([
            "<b>salt</b> = 16 random bytes (os.urandom), new for every "
            "player",
            f"<b>PBKDF2-HMAC-SHA256 × {storage.HASH_ROUNDS:,}</b> rounds — "
            "slow on purpose",
            "Login compares hashes with <b>hmac.compare_digest</b>",
            "Crack time = alphabet<sup>length</sup> ÷ 2 ÷ 10<sup>10</sup> "
            "guesses/s, common passwords → instantly",
        ]))
    with right:
        password = st.text_input("Live · demo password (never a real one)",
                                 "almaty2024", key="pw_demo")
        if not password:
            show(ds.panel("", "Type something to analyse."))
            return
        estimate = detector.crack_time(password)
        tone = ("red" if estimate["seconds"] < 3_600
                else "amber" if estimate["seconds"] < 31_536_000
                else "green")
        show(ds.chip("in the top common list", "red")
             if estimate["is_common"] else "")
        show(ds.panel("Time to crack",
                      f'<span class="cx-chip {tone}" style="font-size:22px;'
                      f'padding:8px 14px">{english_time(estimate["seconds"])}'
                      "</span>"))
        hashes = []
        for _ in range(2):
            salt = os.urandom(16)
            digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                         salt, storage.HASH_ROUNDS)
            hashes.append(f'<span class="dim">salt</span> {salt.hex()[:16]}… '
                          f'<span class="dim">hash</span> '
                          f"{digest.hex()[:24]}…")
        show('<div class="cx-term"><div class="dim"># same password, two '
             "players</div>" + "".join(f"<div>{h}</div>" for h in hashes)
             + '<div class="ok">→ different hashes: a leaked database '
             "reveals nothing</div></div>")


def slide_errors():
    """Обработка ошибок: ломаем программу вживую."""
    left, right = st.columns([1, 1.1], gap="large")
    with left:
        show(ds.kicker(number(), "Validation & errors"))
        show(ds.headline("Try to break it.",
                         "Bad input gets a clear message instead of a "
                         "crash."))
        show(ds.bullets([
            "<b>StorageError</b> — missing or broken JSON, database errors",
            "<b>ValueError</b> — unknown action, bad nickname, empty "
            "password, wrong choice number",
            "Boss graph checked on load: dead ends, missing nodes, "
            "unreachable endings",
            "UI catches errors → toast message, game continues",
        ]))
    with right:
        attacks = (
            ("Point an answer to a missing node", attack_missing_node),
            ("Make a dead end in the boss graph", attack_dead_end),
            ("Send an unknown action «hack»", attack_action),
            ("Register nickname «ab»", attack_nick),
            ("Load a corrupted boss.json", attack_file),
        )
        log = st.session_state.setdefault("error_log", [])
        for i, (label, attack) in enumerate(attacks):
            if st.button(label, key=f"cx_attack_{i}", width="stretch"):
                log.append(f'<div class="dim">&gt; {ds.esc(label)}</div>')
                log.append(attack())
        lines = "".join(log[-8:]) or ('<div class="dim">&gt; waiting for '
                                      "an attack…</div>")
        show(f'<div class="cx-term">{lines}</div>')


def caught(error):
    """Строка лога о пойманной ошибке."""
    return (f'<div class="ok">✓ handled: {type(error).__name__}: '
            f"{ds.esc(error)}</div>")


def attack_missing_node():
    """Ответ ведёт в узел, которого нет."""
    graph = copy.deepcopy(load_boss_graph())
    graph["nodes"]["hello"]["choices"][0]["next"] = "nowhere"
    problems = dialog.validate_graph(graph)
    return f'<div class="ok">✓ validate_graph: {ds.esc(problems[0])}</div>'


def attack_dead_end():
    """Реплика без ответов и без концовки."""
    graph = copy.deepcopy(load_boss_graph())
    graph["nodes"]["check"]["choices"] = []
    problems = dialog.validate_graph(graph)
    return f'<div class="ok">✓ validate_graph: {ds.esc(problems[0])}</div>'


def attack_action():
    """Неизвестное действие игрока."""
    scenario = next(iter(load_scenarios().values()))
    game = engine.GameSession({"id": 0, "nick": "demo"}, [scenario])
    game.next_scenario()
    try:
        game.answer("hack")
    except ValueError as error:
        return caught(error)
    return '<div class="err">✗ not rejected</div>'


def attack_nick():
    """Слишком короткий ник; база временная, настоящая не трогается."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            storage.create_player("ab", "secret123",
                                  Path(folder) / "demo.db")
        except (ValueError, storage.StorageError) as error:
            return caught(error)
    return '<div class="err">✗ not rejected</div>'


def attack_file():
    """Испорченный файл босса."""
    with tempfile.TemporaryDirectory() as folder:
        broken = Path(folder) / "boss.json"
        broken.write_text('{"start": "hello", "nodes": ', encoding="utf-8")
        try:
            dialog.load_boss(broken)
        except storage.StorageError as error:
            return caught(error)
    return '<div class="err">✗ not rejected</div>'


def slide_testing():
    """Тесты: сколько и где, и прогон всего набора вживую."""
    counts = collect_tests()
    total = sum(counts.values())
    left, right = st.columns([1, 1.1], gap="large")
    with left:
        show(ds.kicker(number(), "Testing"))
        show(ds.headline(f"{total} automated tests.",
                         "pytest checks the rules, the algorithms, the "
                         "database and the game content itself."))
        show('<div class="cx-grid three" style="margin:18px 0">'
             + ds.stat(total, "test cases", 0.2)
             + ds.stat(len(counts), "test files", 0.35)
             + ds.stat(len(load_scenarios()), "messages checked", 0.5)
             + "</div>")
        show(ds.bullets([
            "Edge cases: empty inbox, HP = 0, cycles in the graph, "
            "missing files, duplicate nicknames",
            "Content tests: every scam accepts Ignore and Report, every "
            "fake link is explained",
            "Bad input → <b>clear message, not a crash</b> "
            "(StorageError, ValueError)",
        ], wait=0.6))
    with right:
        biggest = max(counts.values(), default=1)
        bars = []
        for i, (name, count) in enumerate(sorted(
                counts.items(), key=lambda item: -item[1])):
            note = TEST_NOTES.get(name, "")
            bars.append(
                f'<div class="cx-row"><span>{ds.esc(name)}.py '
                f'<span style="color:var(--cx-dim)">· {ds.esc(note)}'
                f"</span></span><span>{count}</span></div>"
                f'<div class="cx-bar"><i style="width:'
                f'{count / biggest * 100:.0f}%;animation-delay:'
                f'{0.2 + i * 0.07:.2f}s"></i></div>')
        show("".join(bars))
        if st.button("Run the whole suite live", key="cx_run_tests",
                     width="stretch"):
            st.session_state["test_run"] = run_tests()
        if st.session_state.get("test_run"):
            show('<div class="cx-term" style="min-height:0">'
                 f'{st.session_state["test_run"]}</div>')
        else:
            show('<div class="cx-term" style="min-height:0">'
                 f"{sample_checks_html()}</div>")


def run_tests():
    """Запустить pytest и вернуть результат по файлам в виде HTML."""
    started = time.perf_counter()
    try:
        run = subprocess.run([sys.executable, "-m", "pytest", "-v"],
                             cwd=ROOT, capture_output=True, text=True,
                             timeout=300)
    except (OSError, subprocess.TimeoutExpired) as error:
        return f'<div class="err">✗ {ds.esc(error)}</div>'
    seconds = time.perf_counter() - started
    passed = {}
    failed = {}
    for line in run.stdout.splitlines():
        if "::" not in line:
            continue
        name = Path(line.split("::")[0]).stem
        if " PASSED" in line:
            passed[name] = passed.get(name, 0) + 1
        elif " FAILED" in line or " ERROR" in line:
            failed[name] = failed.get(name, 0) + 1
    files = []
    for name in sorted(set(passed) | set(failed),
                       key=lambda item: -passed.get(item, 0)):
        bad = failed.get(name, 0)
        tone, mark = ("err", "✗") if bad else ("ok", "✓")
        result = f"{passed.get(name, 0)} passed"
        if bad:
            result += f", {bad} failed"
        files.append(f'<div class="{tone}">{mark} {ds.esc(name)} '
                     f"— {result}</div>")
    lines = [line for line in run.stdout.splitlines() if line.strip()]
    summary = lines[-1].strip("= ") if lines else "no output"
    tone = "ok" if run.returncode == 0 else "err"
    grid = ('<div style="display:grid;grid-template-columns:1fr 1fr;'
            f'column-gap:18px">{"".join(files)}</div>')
    return ('<div class="dim">$ pytest -v</div>' + grid
            + f'<div class="{tone}"><b>{ds.esc(summary)}</b></div>'
            + f'<div class="dim">wall time {seconds:.1f}s</div>')


def sample_checks():
    """Несколько проверок, посчитанных прямо сейчас: что, ждём, получили."""
    boss = load_boss_graph()
    game = engine.GameSession({"id": 0, "nick": "demo"}, [{
        "id": "x", "category": "phishing", "is_scam": True, "damage": 20,
        "correct_actions": ["ignore"], "explanation": {},
    }])
    game.next_scenario()
    answer = game.answer("open")
    return (
        ('levenshtein("baryspay", "barys-pay")', 1,
         detector.levenshtein("baryspay", "barys-pay")),
        ('check_link("https://barys-pay.co")', "lookalike",
         detector.check_link("https://barys-pay.co")["verdict"]),
        ('check_link("https://baryspay.kz")', "trusted",
         detector.check_link("https://baryspay.kz")["verdict"]),
        ('check_link("not a link")', "invalid",
         detector.check_link("not a link")["verdict"]),
        ('crack_time("123456"), seconds', 0,
         detector.crack_time("123456")["seconds"]),
        ("open a scam with damage 20 → HP", 80, answer["hp"]),
        ("shortest safe path of the boss, steps", 1,
         len(dialog.shortest_safe_path(boss) or []) - 1),
    )


def sample_checks_html():
    """Таблица проверок для слайда."""
    rows = []
    for text, expected, got in sample_checks():
        tone, mark = ("ok", "✓") if expected == got else ("err", "✗")
        rows.append(
            f'<div class="{tone}">{mark} {ds.esc(text)} '
            f'<span class="dim">expected</span> {ds.esc(expected)} '
            f'<span class="dim">got</span> {ds.esc(got)}</div>')
    return ('<div class="dim">what one test looks like — computed live'
            "</div>" + "".join(rows))


def slide_demo():
    """Живое демо: план и кнопка в игру."""
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        show(ds.kicker(number(), "Live demo"))
        show('<div class="cx-hero" style="font-size:clamp(56px,8vw,120px)">'
             "Let's<br>play.</div>")
        st.link_button("Open the game  ↗", GAME_URL, key="cx_open_game")
    with right:
        steps = (
            ("Register & log in", "password saved as a salted hash"),
            ("Day 1 · phishing email", "report it → explanation + links"),
            ("Bonus trap +500", "the game itself asks for a password"),
            ("Boss call", "hint button = BFS shortest safe path"),
            ("Stats", "mistakes by topic, matplotlib chart"),
        )
        show("".join(
            ds.panel(f"Step {i + 1:02d}", f"<b>{ds.esc(a)}</b> — "
                     f"{ds.esc(b)}", 0.2 + i * 0.1)
            for i, (a, b) in enumerate(steps)))


def slide_closing():
    """Ограничения, планы, ИИ и вопросы."""
    show(ds.kicker(number(), "Wrap-up"))
    show('<div class="cx-hero" style="font-size:clamp(52px,7vw,108px)">'
         "Questions?</div>")
    blocks = (
        ("Limitations", ds.bullets([
            "Content is in Russian only",
            "40 hand-written messages — a fixed set",
            "Link check knows 4 fictional brands (whitelist)",
            "Local SQLite — one machine, no online leaderboard",
        ], wait=0.3)),
        ("Next steps", ds.bullets([
            "English and Kazakh versions",
            "More days and generated messages",
            "Online leaderboard, teacher mode for classes",
        ], wait=0.45)),
        ("AI usage · declared", ds.bullets([
            "AI assistant used for explanations, debugging and parts "
            "of the code and design",
            "Every use logged in <b>docs/AI_USAGE.md</b>",
            "We can explain every line we submitted",
        ], wait=0.6)),
    )
    show('<div class="cx-grid three">' + "".join(
        ds.panel(title, body, 0.2 + i * 0.15)
        for i, (title, body) in enumerate(blocks)) + "</div>")
    show(f'<div class="cx-cap" style="text-align:left">'
         f"{ds.esc(REPO_URL)}</div>")


SLIDES = (
    ("Title", slide_title),
    ("Problem", slide_problem),
    ("The game", slide_game),
    ("Architecture", slide_architecture),
    ("Data structures", slide_structures),
    ("Heap", slide_heap),
    ("Boss graph", slide_boss),
    ("Levenshtein", slide_levenshtein),
    ("Passwords", slide_passwords),
    ("Errors", slide_errors),
    ("Testing", slide_testing),
    ("Live demo", slide_demo),
    ("Questions", slide_closing),
)

SHORT_DECK = ("Title", "Problem", "The game", "Heap", "Boss graph",
              "Levenshtein", "Testing", "Live demo", "Questions")


# ---------- навигация ----------

def active_slides():
    """Слайды показа: 5-минутная версия, или все 13 с ?full=1 в адресе."""
    if st.query_params.get("full") == "1":
        return SLIDES
    return tuple(s for s in SLIDES if s[0] in SHORT_DECK)


def number():
    """Номер текущего слайда для подписи над заголовком."""
    if "print_number" in st.session_state:
        return f"{st.session_state['print_number'] + 1:02d}"
    return f"{current_slide() + 1:02d}"


def printing():
    """Открыт ли режим печати (?print=1): все слайды подряд для PDF."""
    return st.query_params.get("print") == "1"


def print_link():
    """Адрес режима печати для текущей версии презентации."""
    full = "&full=1" if st.query_params.get("full") == "1" else ""
    return f"?print=1{full}"


def current_slide():
    """Номер текущего слайда: из памяти сессии или из ?slide= в адресе."""
    if "slide" not in st.session_state:
        try:
            start = int(st.query_params.get("slide", 1)) - 1
        except ValueError:
            start = 0
        last = len(active_slides()) - 1
        st.session_state["slide"] = min(max(start, 0), last)
    return st.session_state["slide"]


def go(step):
    """Перейти на step слайдов вперёд или назад."""
    index = min(max(current_slide() + step, 0), len(active_slides()) - 1)
    st.session_state["slide"] = index
    st.query_params["slide"] = str(index + 1)


def navigation(index):
    """Нижняя панель: назад, прогресс, вперёд (и стрелки на клавиатуре)."""
    slides = active_slides()
    back, screen, middle, pdf, forward = st.columns([1, 1.1, 5, 1.1, 1])
    back.button("←  Back", key="cx_prev", on_click=go, args=(-1,),
                disabled=index == 0, shortcut="Left", width="stretch")
    with screen:
        st.iframe(ds.tool_button("⛶ Full screen", ds.FULLSCREEN_JS),
                  height=44)
    pdf.link_button("PDF ↗", print_link(), key="cx_pdf", width="stretch")
    forward.button("Next  →", key="cx_next", on_click=go, args=(1,),
                   disabled=index == len(slides) - 1, shortcut="Right",
                   width="stretch")
    with middle:
        show(ds.progress(index, len(slides), slides[index][0]))


def print_deck():
    """Все слайды подряд, каждый на своей странице PDF."""
    slides = active_slides()
    show('<div class="cx-printbar"><span><b>PDF mode</b> · '
         f"{len(slides)} slides · wait 3 seconds for the animations, then "
         "save. Chrome: Destination <b>Save as PDF</b>, Margins "
         "<b>None</b>, <b>Background graphics</b> on.</span></div>")
    with st.container(key="cx_print_tools"):
        st.iframe(ds.tool_button("🖨 Save as PDF", ds.PRINT_JS),
                  height=44)
    for index, (title, draw) in enumerate(slides):
        st.session_state["print_number"] = index
        with st.container(key=f"print_{index}"):
            show(ds.top_bar(index, len(slides), title))
            draw()
    del st.session_state["print_number"]


def deck():
    """Одна страница-презентация."""
    st.markdown(ui.CSS + ds.CSS, unsafe_allow_html=True)
    if printing():
        print_deck()
        return
    index = current_slide()
    title, draw = active_slides()[index]
    show(ds.top_bar(index, len(active_slides()), title))
    with st.container(key="slide_body"):
        draw()
    navigation(index)


def main():
    """Запустить презентацию. Своя навигация, чтобы не показывать pages/."""
    st.set_page_config(page_title="Don't fall for it · Presentation",
                       page_icon="▲", layout="wide",
                       initial_sidebar_state="collapsed")
    st.navigation([st.Page(deck, title="Presentation", default=True)],
                  position="hidden").run()


main()
