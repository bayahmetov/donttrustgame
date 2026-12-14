"""Оформление презентации: тёмная «стальная» тема и HTML-кусочки.

Только стили и разметка. Сами слайды — в presentation.py.
"""

import html

CSS = """
<style>
:root {
  --cx-bg: #07080a;
  --cx-line: rgba(255, 255, 255, .09);
  --cx-ice: #eef1f4;
  --cx-muted: #8b929b;
  --cx-dim: #5a6069;
  --cx-red: #ff453a;
  --cx-green: #32d583;
  --cx-amber: #ffb020;
  --cx-steel: linear-gradient(100deg, #6f757d 0%, #f4f6f8 22%,
              #a3a9b0 40%, #e9ecef 58%, #7d838b 78%, #dfe3e7 100%);
  --cx-mono: "SF Mono", ui-monospace, Menlo, Consolas, monospace;
  --cx-sans: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --cx-cut: polygon(14px 0, 100% 0, 100% calc(100% - 14px),
            calc(100% - 14px) 100%, 0 100%, 0 14px);
}
html body .stApp {
  background:
    radial-gradient(1100px 520px at 80% -12%,
                    rgba(190, 200, 215, .11), transparent 62%),
    repeating-linear-gradient(90deg, rgba(255, 255, 255, .013) 0 1px,
                              transparent 1px 4px),
    var(--cx-bg);
  color: var(--cx-ice);
}
[data-testid="stHeader"], [data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"], [data-testid="stToolbar"] {
  display: none;
}
.block-container { max-width: 1320px; padding: 1.3rem 2.4rem 1rem; }
[data-testid="stMarkdownContainer"] { color: inherit; }
.st-key-slide_body { min-height: calc(100vh - 170px); }

/* --- световая полоса сверху --- */
.cx-lightbar { position: fixed; top: 0; left: 0; right: 0; height: 2px;
  z-index: 999; background: linear-gradient(90deg, transparent,
  rgba(255, 255, 255, .95), transparent) no-repeat;
  background-size: 35% 100%; animation: cx-sweep 3.6s linear infinite;
  box-shadow: 0 0 16px rgba(255, 255, 255, .45); }
@keyframes cx-sweep { from { background-position: -40% 0; }
  to { background-position: 140% 0; } }

/* --- верхняя строка --- */
.cx-top { display: flex; justify-content: space-between;
  align-items: center; font-family: var(--cx-mono); font-size: 11px;
  letter-spacing: .3em; text-transform: uppercase; color: var(--cx-muted);
  padding-bottom: 12px; border-bottom: 1px solid var(--cx-line);
  margin-bottom: 26px; }
.cx-top b { color: var(--cx-ice); font-weight: 600; }
.cx-brand { display: flex; gap: 12px; align-items: center; }

/* --- заголовки --- */
.cx-kicker { display: flex; gap: 14px; align-items: center;
  font-family: var(--cx-mono); font-size: 12px; letter-spacing: .32em;
  text-transform: uppercase; color: var(--cx-muted);
  animation: cx-rise .6s both; }
.cx-kicker b { color: var(--cx-ice); font-weight: 600; }
.cx-kicker i { width: 46px; height: 1px; background: var(--cx-ice); }
.cx-h, .cx-hero { font-family: var(--cx-sans); font-weight: 800;
  text-transform: uppercase; background: var(--cx-steel);
  background-size: 220% 100%; -webkit-background-clip: text;
  background-clip: text; color: transparent;
  animation: cx-wipe .9s cubic-bezier(.2, .8, .2, 1) both,
             cx-shine 10s linear infinite; }
.cx-h { font-size: clamp(32px, 4vw, 58px); line-height: 1.02;
  letter-spacing: -.01em; margin: 12px 0 10px; }
.cx-hero { font-size: clamp(64px, 9.5vw, 148px); line-height: .9;
  letter-spacing: -.03em; margin: 18px 0 20px; }
.cx-sub { color: var(--cx-muted); font-size: 19px; line-height: 1.5;
  max-width: 720px; animation: cx-rise .7s .15s both; }
.cx-sub b { color: var(--cx-ice); }
.cx-owner { display: inline-block; font-family: var(--cx-mono);
  font-size: 10.5px; letter-spacing: .2em; text-transform: uppercase;
  color: #000; background: var(--cx-ice); padding: 3px 8px;
  margin-left: 6px; }

/* --- панели --- */
.cx-panel { position: relative; padding: 20px 22px; margin-bottom: 14px;
  background: linear-gradient(160deg, #15181c, #0c0e11);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .07);
  clip-path: var(--cx-cut); animation: cx-rise .7s both; }
.cx-panel::before { content: ""; position: absolute; left: 14px; right: 0;
  top: 0; height: 1px; background: var(--cx-steel); opacity: .7; }
.cx-pt { font-family: var(--cx-mono); font-size: 11px;
  letter-spacing: .28em; text-transform: uppercase;
  color: var(--cx-muted); margin-bottom: 10px; }
.cx-pv { font-size: 17px; line-height: 1.45; color: #d9dde2; }
.cx-pv b { color: #fff; }
.cx-grid { display: grid; gap: 14px; }
.cx-grid.two { grid-template-columns: 1fr 1fr; }
.cx-grid.three { grid-template-columns: repeat(3, 1fr); }
.cx-grid .cx-panel { margin: 0; }

/* --- списки, фишки, цифры --- */
.cx-list { list-style: none; padding: 0; margin: 6px 0 0; }
.cx-list li { position: relative; padding: 10px 0 10px 28px;
  border-bottom: 1px solid var(--cx-line); font-size: 17.5px;
  line-height: 1.4; color: #d3d8de; animation: cx-rise .6s both; }
.cx-list li::before { content: ""; position: absolute; left: 0; top: 21px;
  width: 14px; height: 2px; background: var(--cx-ice); }
.cx-list li b { color: #fff; }
.cx-chip { display: inline-block; font-family: var(--cx-mono);
  font-size: 11px; letter-spacing: .16em; text-transform: uppercase;
  padding: 5px 10px; border: 1px solid #3a4048; color: var(--cx-ice);
  margin: 0 6px 6px 0; }
.cx-chip.red { border-color: var(--cx-red); color: var(--cx-red); }
.cx-chip.green { border-color: var(--cx-green); color: var(--cx-green); }
.cx-chip.amber { border-color: var(--cx-amber); color: var(--cx-amber); }
.cx-chip.solid { background: var(--cx-ice); color: #000; }
.cx-stat .v { font-family: var(--cx-sans); font-weight: 800;
  font-size: 52px; line-height: 1; background: var(--cx-steel);
  -webkit-background-clip: text; background-clip: text;
  color: transparent; }
.cx-stat .l { font-family: var(--cx-mono); font-size: 11px;
  letter-spacing: .24em; text-transform: uppercase;
  color: var(--cx-muted); margin-top: 8px; }
@property --cx-n { syntax: "<integer>"; initial-value: 0;
  inherits: false; }
.cx-count { counter-reset: cxn var(--cx-n);
  animation: cx-count 1.8s cubic-bezier(.2, .8, .2, 1) both; }
.cx-count::after { content: counter(cxn); }
@keyframes cx-count { from { --cx-n: 0; } to { --cx-n: var(--cx-to); } }

/* --- код, таблицы, полоски --- */
.cx-code { font-family: var(--cx-mono); font-size: 13.5px;
  line-height: 1.65; background: #0a0b0d; color: #cfd5db;
  border-left: 2px solid var(--cx-ice); padding: 14px 16px;
  overflow-x: auto; white-space: nowrap; animation: cx-rise .7s both; }
.cx-code .c { color: var(--cx-dim); }
.cx-table { width: 100%; border-collapse: collapse; font-size: 15.5px; }
.cx-table th { font-family: var(--cx-mono); font-size: 11px;
  letter-spacing: .22em; text-transform: uppercase;
  color: var(--cx-muted); font-weight: 500; }
.cx-table th, .cx-table td { text-align: left; vertical-align: top;
  padding: 10px 12px; border-bottom: 1px solid var(--cx-line); }
.cx-table td { color: #d3d8de; }
.cx-table td:first-child { font-family: var(--cx-mono); color: #fff;
  white-space: nowrap; }
.cx-table td:nth-child(2) { font-family: var(--cx-mono); font-size: 13px;
  color: var(--cx-muted); }
.cx-table tr { animation: cx-rise .5s both; }
.cx-bar { height: 6px; background: #1a1d21; position: relative;
  overflow: hidden; margin: 6px 0 14px; }
.cx-bar i { position: absolute; left: 0; top: 0; bottom: 0;
  background: var(--cx-ice); transform-origin: left;
  animation: cx-grow 1.2s cubic-bezier(.2, .8, .2, 1) both; }
.cx-row { display: flex; justify-content: space-between;
  font-family: var(--cx-mono); font-size: 13px; color: #cfd5db; }
.cx-term { font-family: var(--cx-mono); font-size: 13.5px;
  line-height: 1.7; background: #050607; color: #cfd5db;
  padding: 16px 18px; min-height: 220px;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .08); }
.cx-term .ok { color: var(--cx-green); }
.cx-term .err { color: var(--cx-red); }
.cx-term .dim { color: var(--cx-dim); }
.cx-term div { animation: cx-rise .35s both; }

/* --- очередь кучи --- */
.cx-q { display: flex; align-items: center; gap: 14px;
  padding: 10px 14px; margin-bottom: 8px; background: #0f1114;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .07);
  clip-path: var(--cx-cut); animation: cx-slide .5s both; }
.cx-q .n { font-family: var(--cx-mono); font-size: 20px; font-weight: 700;
  color: var(--cx-ice); width: 34px; }
.cx-q .t { flex: 1; font-size: 15px; color: #d3d8de; }
.cx-q .p { font-family: var(--cx-mono); font-size: 12px;
  color: var(--cx-muted); }
.cx-q.top { background: var(--cx-ice); }
.cx-q.top .n, .cx-q.top .t, .cx-q.top .p { color: #000; }

/* --- таблица Левенштейна --- */
.cx-dp { border-collapse: collapse; font-family: var(--cx-mono);
  font-size: 12.5px; margin-top: 6px; }
.cx-dp td, .cx-dp th { width: 28px; height: 26px; text-align: center;
  padding: 0; }
.cx-dp th { color: var(--cx-ice); font-weight: 600; }
.cx-dp td { border: 1px solid #1d2126; color: #7d848c;
  animation: cx-pop .35s both; }
.cx-dp td.path { background: rgba(238, 241, 244, .14); color: #fff; }
.cx-dp td.final { background: var(--cx-ice); color: #000;
  font-weight: 800; }

/* --- граф босса --- */
.cx-graph { width: 100%; height: auto; }
.cx-graph .edge { fill: none; stroke: #3d434b; stroke-width: 1.6;
  stroke-dasharray: 900; stroke-dashoffset: 900;
  animation: cx-draw 1.3s ease forwards; }
.cx-graph .hot { fill: none; stroke: #fff; stroke-width: 2.8;
  stroke-dasharray: 9 7; animation: cx-flow .9s linear infinite;
  filter: drop-shadow(0 0 6px rgba(255, 255, 255, .8)); }
.cx-graph .dmg { font-family: var(--cx-mono); font-size: 11px;
  fill: var(--cx-red); }
.cx-graph .node polygon { fill: #111418; stroke: #4a5058;
  stroke-width: 1.4; }
.cx-graph .node text { font-family: var(--cx-mono); font-size: 11.5px;
  fill: var(--cx-ice); letter-spacing: .06em; }
.cx-graph .node { animation: cx-pop .5s both; }
.cx-graph .node.safe polygon { stroke: var(--cx-green); }
.cx-graph .node.lose polygon { stroke: var(--cx-red); }
.cx-graph .node.partial polygon { stroke: var(--cx-amber); }
.cx-graph .node.on polygon { fill: var(--cx-ice); stroke: #fff; }
.cx-graph .node.on text { fill: #000; font-weight: 700; }
.cx-graph .node.here polygon { stroke: #fff; stroke-width: 3; }

/* --- клиновидный рисунок на титуле --- */
.cx-wedge path, .cx-wedge line { fill: none; stroke-width: 1.4;
  stroke-dasharray: 1600; stroke-dashoffset: 1600;
  animation: cx-draw 2.4s cubic-bezier(.4, .1, .2, 1) forwards; }
.cx-wedge .bar { stroke: #fff; stroke-width: 3;
  filter: drop-shadow(0 0 8px #fff); animation-delay: 1.4s; }

/* --- нижняя навигация --- */
.cx-prog { display: flex; gap: 6px; margin-top: 14px; }
.cx-prog i { flex: 1; height: 3px; background: #1e2227; }
.cx-prog i.on { background: #8b929b; }
.cx-prog i.now { background: var(--cx-ice);
  box-shadow: 0 0 10px rgba(255, 255, 255, .8); }
.cx-navt { text-align: center; font-family: var(--cx-mono);
  font-size: 11px; letter-spacing: .3em; text-transform: uppercase;
  color: var(--cx-muted); margin-top: 8px; }

/* --- кнопки презентации (ключ начинается с cx) --- */
[class*="st-key-cx"] button { background: transparent !important;
  color: var(--cx-ice) !important; border: 1px solid #3a4048 !important;
  border-radius: 0 !important; clip-path: polygon(10px 0, 100% 0,
  100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
  transition: background .2s, color .2s; min-height: 42px; }
[class*="st-key-cx"] button p { font-family: var(--cx-mono);
  font-size: 12px; letter-spacing: .18em; text-transform: uppercase; }
[class*="st-key-cx"] button:hover { background: var(--cx-ice) !important;
  color: #050506 !important; }
[class*="st-key-cx"] button[data-testid="stBaseButton-primary"] {
  background: var(--cx-ice) !important; color: #050506 !important; }
[class*="st-key-cx"] a { background: var(--cx-ice) !important;
  color: #050506 !important; border-radius: 0 !important;
  clip-path: var(--cx-cut); }
[class*="st-key-cx"] a p { font-family: var(--cx-mono);
  letter-spacing: .2em; text-transform: uppercase; font-size: 14px; }

/* --- поля ввода в тёмной теме --- */
[data-testid="stWidgetLabel"] p { font-family: var(--cx-mono);
  font-size: 11px !important; letter-spacing: .24em;
  text-transform: uppercase; color: var(--cx-muted) !important; }
[data-testid="stTextInput"] [data-baseweb="input"] {
  background: #0c0e11 !important; border: 1px solid #2b3037 !important;
  border-radius: 0 !important; }
[data-testid="stTextInput"] [data-baseweb="input"] > div {
  background: transparent !important; }
[data-testid="stTextInput"] input { color: var(--cx-ice) !important;
  -webkit-text-fill-color: var(--cx-ice); font-family: var(--cx-mono);
  font-size: 17px; }
[data-testid="stSlider"] [role="slider"] { background: var(--cx-ice);
  border-radius: 0; box-shadow: none; }
[data-testid="stSliderThumbValue"] { color: var(--cx-ice);
  font-family: var(--cx-mono); }

/* --- телефон из игры на тёмном фоне --- */
[class*="st-key-phone"] { box-shadow: 0 0 0 1px #2b3037,
  0 40px 90px -30px rgba(0, 0, 0, .95); animation: cx-rise .8s both; }
[class*="st-key-screen"] { color: #1b1d29; min-height: 540px; }
.cx-cap { font-family: var(--cx-mono); font-size: 10.5px;
  letter-spacing: .22em; text-transform: uppercase;
  color: var(--cx-dim); text-align: center; margin-top: 10px; }

/* --- анимации --- */
@keyframes cx-rise { from { opacity: 0; transform: translateY(16px);
  filter: blur(4px); } to { opacity: 1; transform: none;
  filter: none; } }
@keyframes cx-slide { from { opacity: 0; transform: translateX(-24px); }
  to { opacity: 1; transform: none; } }
@keyframes cx-wipe { from { clip-path: inset(0 100% 0 0); }
  to { clip-path: inset(0 0 0 0); } }
@keyframes cx-shine { to { background-position: -220% 0; } }
@keyframes cx-grow { from { transform: scaleX(0); } }
@keyframes cx-pop { from { opacity: 0; transform: scale(.6); } }
@keyframes cx-draw { to { stroke-dashoffset: 0; } }
@keyframes cx-flow { to { stroke-dashoffset: -32; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01s !important;
    animation-iteration-count: 1 !important; }
}

/* --- режим печати: все слайды подряд, по слайду на страницу --- */
[class*="st-key-print_"] { border-bottom: 1px dashed #2b3037;
  padding-bottom: 28px; margin-bottom: 28px; }
.cx-printbar { display: flex; gap: 18px; align-items: center;
  justify-content: space-between; padding: 14px 18px; margin-bottom: 22px;
  font-family: var(--cx-mono); font-size: 12px; letter-spacing: .12em;
  color: var(--cx-muted); box-shadow: inset 0 0 0 1px #2b3037; }
.cx-printbar b { color: var(--cx-ice); }
@page { size: 1600px 900px; margin: 0; }
@media print {
  * { -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important; animation: none !important;
    transition: none !important; }
  html, body, .stApp, [data-testid="stAppViewContainer"],
  [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
    height: auto !important; min-height: 0 !important;
    overflow: visible !important; position: static !important; }
  html, body { background: #07080a !important; }
  .block-container { max-width: none !important; padding: 0 !important; }
  .cx-lightbar, .cx-printbar, .st-key-cx_print_tools, iframe,
  [data-testid="stStatusWidget"], [data-testid="stDecoration"] {
    display: none !important; }
  [class*="st-key-print_"] { height: 900px; overflow: hidden;
    box-sizing: border-box; padding: 30px 44px; margin: 0;
    border: none; break-after: page; page-break-after: always;
    break-inside: avoid; }
  .cx-count { --cx-n: var(--cx-to); }
  .cx-graph .edge, .cx-wedge path, .cx-wedge line {
    stroke-dashoffset: 0 !important; }
}
</style>
<div class="cx-lightbar"></div>
"""

LOGO_SVG = (
    '<svg width="22" height="16" viewBox="0 0 22 16">'
    '<path d="M1 14 L11 2 L21 14 Z" fill="none" stroke="#eef1f4" '
    'stroke-width="1.6"/><line x1="7" y1="10" x2="15" y2="10" '
    'stroke="#eef1f4" stroke-width="1.6"/></svg>'
)

WEDGE_SVG = (
    '<svg class="cx-wedge" viewBox="0 0 560 330" width="100%">'
    '<defs><linearGradient id="cxs" x1="0" x2="1">'
    '<stop offset="0" stop-color="#6f757d"/>'
    '<stop offset=".35" stop-color="#f4f6f8"/>'
    '<stop offset=".7" stop-color="#9aa0a7"/>'
    '<stop offset="1" stop-color="#e3e6e9"/></linearGradient></defs>'
    '<path stroke="url(#cxs)" d="M20 250 L330 70 L540 170 L540 245 '
    'L20 285 Z"/>'
    '<path stroke="url(#cxs)" d="M330 70 L300 245"/>'
    '<path stroke="#3d434b" d="M60 250 L330 95 L510 180"/>'
    '<path stroke="#3d434b" d="M0 310 L560 310"/>'
    '<line class="bar" x1="200" y1="146" x2="420" y2="118"/>'
    "</svg>"
)


def esc(text):
    """Экранировать текст, чтобы его нельзя было принять за HTML."""
    return html.escape(str(text))


def delay(seconds):
    """Атрибут style с задержкой анимации."""
    return f' style="animation-delay:{seconds:.2f}s"'


def kicker(number, label):
    """Маленькая подпись над заголовком: номер и раздел."""
    return (f'<div class="cx-kicker"><b>{esc(number)}</b><i></i>'
            f"{esc(label)}</div>")


def headline(text, sub=""):
    """Большой стальной заголовок и подзаголовок под ним (можно HTML)."""
    block = f'<div class="cx-h">{text}</div>'
    if sub:
        block += f'<div class="cx-sub">{sub}</div>'
    return block


def panel(title, body, wait=0.0, extra=""):
    """Панель со срезанными углами: подпись сверху и текст."""
    head = f'<div class="cx-pt">{esc(title)}</div>' if title else ""
    return (f'<div class="cx-panel {extra}"{delay(wait)}>{head}'
            f'<div class="cx-pv">{body}</div></div>')


def bullets(items, wait=0.2, step=0.08):
    """Список с появлением строк по очереди. Пункты могут быть HTML."""
    rows = "".join(f"<li{delay(wait + i * step)}>{item}</li>"
                   for i, item in enumerate(items))
    return f'<ul class="cx-list">{rows}</ul>'


def chip(text, tone=""):
    """Маленькая метка в рамке."""
    return f'<span class="cx-chip {tone}">{esc(text)}</span>'


def stat(value, label, wait=0.0):
    """Большое число с подписью; число «досчитывает» до value."""
    return (f'<div class="cx-stat"{delay(wait)}><div class="v cx-count" '
            f'style="--cx-to:{int(value)}"></div>'
            f'<div class="l">{esc(label)}</div></div>')


def code_block(source):
    """Код с сохранёнными отступами; строки с # выделяются серым."""
    lines = []
    for line in source.splitlines():
        text = esc(line).replace(" ", "&nbsp;")
        if line.strip().startswith("#"):
            text = f'<span class="c">{text}</span>'
        lines.append(text)
    return f'<div class="cx-code">{"<br>".join(lines)}</div>'


def owner(label):
    """Белая плашка «кто делал»."""
    return f'<span class="cx-owner">{esc(label)}</span>'


def top_bar(index, total, section):
    """Верхняя строка: логотип, раздел и номер слайда."""
    return (
        f'<div class="cx-top"><div class="cx-brand">{LOGO_SVG}'
        "<b>Don't fall for it</b></div>"
        f"<div>{esc(section)}</div>"
        f"<div><b>{index + 1:02d}</b> / {total:02d}</div></div>"
    )


def progress(index, total, title):
    """Полоска прогресса из сегментов и название слайда."""
    segments = []
    for i in range(total):
        state = "now" if i == index else ("on" if i < index else "")
        segments.append(f'<i class="{state}"></i>')
    return (f'<div class="cx-prog">{"".join(segments)}</div>'
            f'<div class="cx-navt">{esc(title)}</div>')


FULLSCREEN_HTML = """
<style>
  body { margin: 0; background: transparent; }
  button { width: 100%; height: 42px; background: transparent;
    color: #eef1f4; border: 1px solid #3a4048; cursor: pointer;
    font: 12px "SF Mono", ui-monospace, Menlo, monospace;
    letter-spacing: .18em; text-transform: uppercase;
    clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px),
      calc(100% - 10px) 100%, 0 100%, 0 10px); }
  button:hover { background: #eef1f4; color: #050506; }
</style>
<button id="go">__LABEL__</button>
<script>
  const page = window.parent.document;
  document.getElementById("go").onclick = () => {
    __ACTION__
  };
</script>
"""


def tool_button(label, action):
    """Кнопка с JavaScript внутри: полный экран или печать."""
    return (FULLSCREEN_HTML.replace("__LABEL__", esc(label))
            .replace("__ACTION__", action))


FULLSCREEN_JS = (
    "if (page.fullscreenElement) { page.exitFullscreen(); }"
    " else { page.documentElement.requestFullscreen(); }"
)
PRINT_JS = "window.parent.print();"
