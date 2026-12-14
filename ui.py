"""Общий внешний вид экранов: стили, «телефон», карточки сообщений.

Здесь только вёрстка для Streamlit, логики игры тут нет.
"""

import datetime
import html
import re

import streamlit as st

LINK_PATTERN = re.compile(r"(https?://\S+)")

CHANNELS = {
    "email": ("✉️", "Письмо", "#5b5bf7"),
    "sms": ("💬", "SMS", "#22a06b"),
    "messenger": ("🗨️", "Jeti Chat", "#0ea5e9"),
    "push": ("🔔", "Уведомление", "#f59e0b"),
    "call": ("📞", "Звонок", "#ef4444"),
    "wifi": ("📶", "Wi-Fi", "#6366f1"),
    "qr": ("🔳", "QR-код", "#111827"),
    "app": ("📲", "Приложение", "#8b5cf6"),
    "popup": ("🪟", "Всплывающее окно", "#f97316"),
    "found": ("🧩", "Находка", "#78716c"),
    "system_os": ("⚙️", "Система", "#64748b"),
    "system": ("🎮", "Не ведись", "#5b5bf7"),
}
DEFAULT_CHANNEL = ("💬", "Сообщение", "#64748b")
CHAT_CHANNELS = {"messenger", "sms"}
ALERT_CHANNELS = {"popup", "app"}
AVATAR_COLORS = ("#f97316", "#0ea5e9", "#8b5cf6", "#22a06b", "#ef4444",
                 "#eab308", "#ec4899", "#14b8a6")
WEEKDAYS = ("понедельник", "вторник", "среда", "четверг", "пятница",
            "суббота", "воскресенье")
MONTHS = ("января", "февраля", "марта", "апреля", "мая", "июня", "июля",
          "августа", "сентября", "октября", "ноября", "декабря")
SIGNAL_SVG = (
    '<svg width="18" height="11" viewBox="0 0 18 11" fill="currentColor">'
    '<rect x="0" y="7" width="3" height="4" rx="1"/>'
    '<rect x="5" y="5" width="3" height="6" rx="1"/>'
    '<rect x="10" y="2.5" width="3" height="8.5" rx="1"/>'
    '<rect x="15" y="0" width="3" height="11" rx="1"/></svg>'
)
WIFI_SVG = (
    '<svg width="16" height="11" viewBox="0 0 16 11" fill="currentColor">'
    '<path d="M8 2.2c2.3 0 4.4.9 6 2.4l1.2-1.3A10.4 10.4 0 0 0 8 .4 10.4 '
    '10.4 0 0 0 .8 3.3L2 4.6a8.6 8.6 0 0 1 6-2.4z"/>'
    '<path d="M8 5.6c1.4 0 2.6.5 3.6 1.4l1.2-1.3A7 7 0 0 0 8 3.8a7 7 0 0 '
    '0-4.8 1.9L4.4 7c1-.9 2.2-1.4 3.6-1.4z"/>'
    '<circle cx="8" cy="9.4" r="1.6"/></svg>'
)

CSS = """
<style>
:root {
  --nv-primary: #5b5bf7;
  --nv-ink: #1b1d29;
  --nv-muted: #6b7280;
  --nv-good: #16a34a;
  --nv-bad: #dc2626;
  --nv-warn: #d97706;
}
html, body, [class*="css"] {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter",
               "Segoe UI", Roboto, sans-serif;
}
#MainMenu, footer, [data-testid="stDecoration"] { display: none; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem;
  max-width: 980px; }
h1, h2, h3 { letter-spacing: -0.02em; }

.stButton > button, .stFormSubmitButton > button {
  border-radius: 12px; font-weight: 600; padding: 0.55rem 1rem;
  transition: transform .08s ease, box-shadow .15s ease;
}
.stButton > button:hover { transform: translateY(-1px);
  box-shadow: 0 6px 16px -8px rgba(30, 30, 80, .35); }

/* --- телефон --- */
[class*="st-key-phone"] {
  background: #0f1222; border-radius: 44px; padding: 12px;
  box-shadow: 0 40px 80px -30px rgba(15, 18, 60, .55),
              inset 0 0 0 2px #2a2f4a;
  max-width: 410px; margin: 0 auto;
}
[class*="st-key-screen"] {
  background: linear-gradient(180deg, #f8f9ff 0%, #eef0fb 100%);
  border-radius: 34px; padding: 10px 16px 20px; min-height: 600px;
  gap: 0.6rem;
}
[class*="st-key-screen"] .stButton > button { width: 100%; min-height: 46px;
  background: #fff; border: 1px solid #e3e5f2; color: var(--nv-ink); }
/* кнопки ответа ниже сообщения, с отступом, чтобы не наезжали */
[class*="st-key-screen"] [data-testid="stHorizontalBlock"] { margin-top: 6px; }
.nv-gap { height: 16px; }
[class*="st-key-screen"] .stButton { position: relative; z-index: 1; }
.st-key-act_open button:hover { border-color: #0ea5e9; color: #0369a1; }
.st-key-act_reply button:hover { border-color: #8b5cf6; color: #6d28d9; }
.st-key-act_ignore button:hover { border-color: #64748b; color: #334155; }
.st-key-act_report button:hover { border-color: var(--nv-bad);
  color: var(--nv-bad); }
[class*="st-key-screen"] .st-key-next button,
[class*="st-key-screen"] .st-key-again button {
  background: var(--nv-primary); color: #fff; border: none; }


.nv-link { color: #2563eb; text-decoration: underline;
  text-decoration-style: dotted; }


.nv-result { border-radius: 18px; padding: 16px; background: #fff;
  border: 1px solid #eceef8; animation: nv-in .3s ease both; }
.nv-result.good { border-top: 5px solid var(--nv-good); }
.nv-result.bad { border-top: 5px solid var(--nv-bad); }
.nv-result.warn { border-top: 5px solid var(--nv-warn); }
.nv-verdict { display: flex; justify-content: space-between;
  align-items: center;
  font-weight: 800; font-size: 17px; margin-bottom: 8px; }
.nv-pill { font-size: 13px; font-weight: 700; padding: 3px 10px;
  border-radius: 999px; }
.good .nv-pill { background: #dcfce7; color: var(--nv-good); }
.bad .nv-pill { background: #fee2e2; color: var(--nv-bad); }
.warn .nv-pill { background: #fef3c7; color: var(--nv-warn); }
.nv-slang { font-size: 18px; font-weight: 700; margin-bottom: 6px; }
.nv-explain { font-size: 14.5px; line-height: 1.5; color: #30334a; }
.nv-flags { margin: 10px 0 0; padding: 10px 12px; background: #fff7ed;
  border-radius: 12px; font-size: 13.5px; color: #9a3412; }
.nv-flags div + div { margin-top: 4px; }
.nv-real { margin-top: 10px; padding: 10px 12px; background: #eef2ff;
  border-radius: 12px; font-size: 13.5px; color: #3730a3; }
.nv-quote { font-size: 12.5px; color: var(--nv-muted); background: #fff;
  border-radius: 12px; padding: 8px 12px; border: 1px dashed #d9dcec; }

.nv-gift { text-align: center; background: #fff; border-radius: 22px;
  padding: 22px 16px 10px; border: 1px solid #eceef8;
  box-shadow: 0 20px 40px -24px rgba(91, 91, 247, .6);
  animation: nv-pop .35s cubic-bezier(.2, 1.4, .4, 1) both; }
.nv-gift-emoji { font-size: 52px; line-height: 1; }
.nv-gift-title { font-size: 22px; font-weight: 800; margin: 8px 0 4px; }
.nv-gift-text { color: #30334a; font-size: 14.5px; }

/* --- панель справа --- */
.nv-card { background: #fff; border-radius: 20px; padding: 18px;
  border: 1px solid #eceef8;
  box-shadow: 0 12px 30px -22px rgba(30, 30, 80, .4);
  margin-bottom: 14px; }
.nv-label { font-size: 12px; text-transform: uppercase; letter-spacing: .06em;
  color: var(--nv-muted); font-weight: 700; }
.nv-big { font-size: 30px; font-weight: 800; color: var(--nv-ink);
  letter-spacing: -0.02em; }
.nv-bar { height: 10px; background: #eceef8; border-radius: 99px;
  overflow: hidden; margin-top: 8px; }
.nv-bar > div { height: 100%; border-radius: 99px; transition: width .4s; }
.nv-row { display: flex; gap: 14px; }
.nv-row > div { flex: 1; }
.nv-dots { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.nv-dot { width: 18px; height: 18px; border-radius: 6px; background: #eceef8; }
.nv-dot.good { background: var(--nv-good); }
.nv-dot.bad { background: var(--nv-bad); }
.nv-dot.warn { background: var(--nv-warn); }
.nv-dot.now { background: var(--nv-primary); }
.nv-tip { font-size: 13.5px; color: #30334a; line-height: 1.5; }

/* --- выбор дня --- */
.nv-hero { padding: 6px 0 18px; }
.nv-hero h1 { font-size: 40px; margin: 0; }
.nv-hero p { color: var(--nv-muted); font-size: 16px; margin: 6px 0 0; }
.nv-day { background: #fff; border-radius: 20px; padding: 18px;
  border: 1px solid #eceef8; min-height: 150px;
  box-shadow: 0 12px 30px -22px rgba(30, 30, 80, .4); }
.nv-day-emoji { font-size: 30px; }
.nv-day-num { font-size: 12px; font-weight: 700; color: var(--nv-primary);
  text-transform: uppercase; letter-spacing: .06em; margin-top: 6px; }
.nv-day-title { font-size: 18px; font-weight: 800; color: var(--nv-ink); }
.nv-day-text { font-size: 13.5px; color: var(--nv-muted); margin-top: 4px; }
.nv-day.locked { opacity: .55; }

.nv-summary { text-align: center; padding: 18px 6px 6px; }
.nv-summary-emoji { font-size: 56px; }
.nv-summary-title { font-size: 24px; font-weight: 800; margin-top: 6px; }
.nv-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 10px;
  margin-top: 16px; }
.nv-stat { background: #fff; border-radius: 16px; padding: 12px;
  border: 1px solid #eceef8; }
.nv-stat b { display: block; font-size: 22px; }
.nv-stat span { font-size: 12px; color: var(--nv-muted); }

/* --- реалистичный экран --- */
.nv-island { width: 104px; height: 30px; background: #000; border-radius: 20px;
  margin: 2px auto -26px; position: relative; z-index: 2; }
.nv-sbar { display: flex; justify-content: space-between; align-items: center;
  font-size: 15px; font-weight: 600; padding: 4px 14px 6px; color: #111; }
.nv-sbar-right { display: inline-flex; gap: 6px; align-items: center; }
.nv-bat { width: 25px; height: 12px; border: 1.5px solid currentColor;
  border-radius: 4px; padding: 1.5px; position: relative; opacity: .9; }
.nv-bat::after { content: ""; position: absolute; right: -4px; top: 3px;
  width: 2px; height: 4px; background: currentColor;
  border-radius: 0 2px 2px 0; }
.nv-bat > div { height: 100%; border-radius: 1.5px; }
.nv-bat-num { font-size: 12px; font-weight: 700; }
.nv-home { width: 128px; height: 5px; background: #111; border-radius: 99px;
  margin: 6px auto 0; opacity: .85; }

[class*="st-key-screen"]:has(.nv-lock),
[class*="st-key-screen"]:has(.nv-callscr) { color: #fff; }
[class*="st-key-screen"]:has(.nv-lock) {
  background: radial-gradient(120% 70% at 20% 0%, #8b7bff 0%, transparent 60%),
              radial-gradient(100% 60% at 100% 30%, #ff8fb1 0%,
  transparent 55%),
              linear-gradient(180deg, #3b2f9e 0%, #1d1a4f 100%); }
[class*="st-key-screen"]:has(.nv-callscr) {
  background: linear-gradient(180deg, #2b3245 0%, #0d1018 100%); }
[class*="st-key-screen"]:has(.nv-lock) .nv-sbar,
[class*="st-key-screen"]:has(.nv-callscr) .nv-sbar { color: #fff; }
[class*="st-key-screen"]:has(.nv-lock) .nv-home,
[class*="st-key-screen"]:has(.nv-callscr) .nv-home { background: #fff; }
[class*="st-key-screen"]:has(.nv-lock) .stButton > button,
[class*="st-key-screen"]:has(.nv-callscr) .stButton > button {
  background: rgba(255, 255, 255, .16); color: #fff;
  border: 1px solid rgba(255, 255, 255, .22); backdrop-filter: blur(10px); }
[class*="st-key-screen"]:has(.nv-lock) .st-key-next button,
[class*="st-key-screen"]:has(.nv-callscr) .st-key-next button {
  background: var(--nv-primary); }

.nv-lock { text-align: center; padding: 6px 0 4px; }
.nv-lock-date { font-size: 15px; font-weight: 600; opacity: .85; }
.nv-lock-time { font-size: 76px; font-weight: 700; line-height: 1;
  letter-spacing: -0.03em; margin: 2px 0 18px; }
.nv-banner { text-align: left; background: rgba(255, 255, 255, .78);
  backdrop-filter: blur(18px); color: #111; border-radius: 22px;
  padding: 12px 14px; display: flex; gap: 10px;
  animation: nv-drop .45s cubic-bezier(.2, 1.2, .4, 1) both; }
.nv-banner.meta { box-shadow: 0 0 0 2px #a5b4fc; }
.nv-appicon { flex: 0 0 38px; height: 38px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; color: #fff; }
.nv-banner-top { display: flex; justify-content: space-between;
  font-size: 12.5px; color: #555; }
.nv-banner-title { font-weight: 700; font-size: 14.5px; }
.nv-banner-text { font-size: 14px; line-height: 1.38;
  overflow-wrap: anywhere; }

.nv-chat-head { display: flex; align-items: center; gap: 10px;
  padding: 6px 4px 10px; border-bottom: 1px solid #e6e8f0; }
.nv-back { color: #2f7cf6; font-size: 26px; line-height: 1; }
.nv-avatar { flex: 0 0 38px; height: 38px; border-radius: 50%; display: flex;
  align-items: center; justify-content: center; color: #fff;
  font-weight: 700; }
.nv-chat-name { font-weight: 700; font-size: 15px; color: #111; }
.nv-chat-sub { font-size: 12px; color: #22a06b; }
.nv-chat-sub.sms { color: #8a8fa3; }
.nv-chat-body { padding: 14px 2px 16px; min-height: 230px;
  background-image: radial-gradient(#dfe3f3 1px, transparent 1px);
  background-size: 16px 16px; }
.nv-day-chip { text-align: center; font-size: 11.5px; color: #8a8fa3;
  margin-bottom: 10px; }
.nv-bubble { max-width: 84%; background: #fff; color: #111;
  padding: 9px 12px 18px; border-radius: 18px 18px 18px 4px;
  font-size: 14.5px; line-height: 1.4; position: relative;
  box-shadow: 0 1px 1px rgba(0, 0, 0, .08); overflow-wrap: anywhere;
  animation: nv-in .35s ease both; }
.nv-bubble.sms { background: #e9e9eb; }
.nv-bubble-time { position: absolute; right: 10px; bottom: 4px;
  font-size: 10.5px; color: #8a8fa3; }
.nv-typing { font-size: 12px; color: #8a8fa3; margin: 8px 4px 0; }

.nv-mail { background: #fff; border-radius: 18px; overflow: hidden;
  border: 1px solid #eceef8; animation: nv-in .35s ease both; }
.nv-mail-bar { display: flex; justify-content: space-between;
  padding: 10px 14px;
  color: #2f7cf6; font-size: 15px; border-bottom: 1px solid #f0f1f6; }
.nv-mail-from { display: flex; gap: 10px; padding: 12px 14px 4px;
  color: #111; }
.nv-mail-name { font-weight: 700; font-size: 15px; }
.nv-mail-to { font-size: 12.5px; color: #8a8fa3; }
.nv-mail-subj { font-weight: 800; font-size: 18px; padding: 6px 14px 4px;
  color: #111; letter-spacing: -0.01em; }
.nv-mail-text { padding: 4px 14px 16px; font-size: 14.5px; line-height: 1.5;
  color: #30334a; overflow-wrap: anywhere; }

.nv-callscr { text-align: center; padding: 18px 0 8px; }
.nv-call-state { font-size: 14px; opacity: .7; }
.nv-call-avatar { width: 86px; height: 86px; border-radius: 50%;
  margin: 14px auto 10px; display: flex; align-items: center;
  justify-content: center; font-size: 36px; background: rgba(255,255,255,.14);
  animation: nv-ring 1.6s ease-in-out infinite; }
.nv-call-name { font-size: 26px; font-weight: 700; }
.nv-call-quote { margin: 18px 6px 4px; text-align: left; font-size: 14.5px;
  line-height: 1.45; background: rgba(255, 255, 255, .1); border-radius: 16px;
  padding: 12px 14px; }
.nv-call-quote small { display: block; opacity: .6; margin-bottom: 4px; }

.nv-alert-wrap { padding: 40px 10px 10px; }
.nv-alert { background: rgba(250, 250, 252, .97); color: #111;
  border-radius: 18px; text-align: center; overflow: hidden;
  box-shadow: 0 30px 60px -20px rgba(0, 0, 0, .45);
  animation: nv-pop .35s cubic-bezier(.2, 1.4, .4, 1) both; }
.nv-alert-icon { font-size: 40px; padding-top: 16px; }
.nv-alert-title { font-weight: 700; font-size: 16px; padding: 6px 16px 2px; }
.nv-alert-text { font-size: 13.5px; padding: 2px 16px 16px; color: #333;
  line-height: 1.4; overflow-wrap: anywhere; }
[class*="st-key-screen"]:has(.nv-alert) { background: linear-gradient(180deg,
  #9aa3b8 0%, #6b7389 100%); }

.nv-callmini { display: flex; align-items: center; gap: 12px; text-align: left;
  padding: 6px 4px 12px; border-bottom: 1px solid rgba(255, 255, 255, .12); }
.nv-callmini .nv-call-name { font-size: 16px; }
.nv-callmini .nv-call-state { font-size: 13px; color: #4ade80; opacity: 1; }
.nv-call-avatar.nv-small { width: 44px; height: 44px; font-size: 22px;
  margin: 0; flex: 0 0 44px; }
.nv-call-log { display: flex; flex-direction: column; gap: 8px;
  padding: 10px 0 4px; }
.nv-bubble.call { background: rgba(255, 255, 255, .95); padding: 9px 12px; }
.nv-bubble.call.me { align-self: flex-end; background: #2f7cf6; color: #fff;
  border-radius: 18px 18px 4px 18px; }
[class*="st-key-screen"]:has(.nv-callmini) .stButton > button {
  justify-content: flex-start;
  text-align: left; height: auto; min-height: 44px; }
[class*="st-key-screen"]:has(.nv-callmini) .st-key-hint button {
  justify-content: center; background: transparent; border-style: dashed; }

@keyframes nv-drop { from { opacity: 0; transform: translateY(-24px); }
                     to { opacity: 1; transform: none; } }
@keyframes nv-ring { 0%, 100% { box-shadow: 0 0 0 0 rgba(255,255,255,.25); }
                     50% { box-shadow: 0 0 0 14px rgba(255,255,255,0); } }
@keyframes nv-in { from { opacity: 0; transform: translateY(8px); }
                   to { opacity: 1; transform: none; } }
@keyframes nv-pop { from { opacity: 0; transform: scale(.9); }
                    to { opacity: 1; transform: none; } }
</style>
"""


def setup(title, icon="📱", layout="centered"):
    """Настроить страницу и подключить общие стили."""
    st.set_page_config(page_title=f"{title} · Не ведись", page_icon=icon,
                       layout=layout)
    st.markdown(CSS, unsafe_allow_html=True)


def render(markup):
    """Показать готовый HTML-кусок."""
    st.markdown(markup, unsafe_allow_html=True)


def esc(text):
    """Экранировать текст, чтобы его нельзя было принять за HTML."""
    return html.escape(str(text))


def hp_color(hp):
    """Цвет полоски HP: зелёный, жёлтый или красный."""
    if hp > 60:
        return "#16a34a"
    if hp > 30:
        return "#d97706"
    return "#dc2626"


def status_bar(hp, clock):
    """Верх телефона: «остров», часы, сеть, Wi-Fi и батарея (это HP)."""
    return (
        '<div class="nv-island"></div>'
        '<div class="nv-sbar">'
        f"<span>{esc(clock)}</span>"
        f'<span class="nv-sbar-right">{SIGNAL_SVG}{WIFI_SVG}'
        f'<span class="nv-bat-num">{hp}</span><span class="nv-bat">'
        f'<div style="width:{max(hp, 4)}%;background:{hp_color(hp)}">'
        "</div></span></span></div>"
    )


def home_indicator():
    """Полоска «домой» внизу экрана."""
    return '<div class="nv-home"></div>'


def highlight_links(text):
    """Экранировать текст и подсветить в нём ссылки."""
    return LINK_PATTERN.sub(r'<span class="nv-link">\1</span>', esc(text))


def result_card(mood, verdict, points, explanation, link_phrases=()):
    """Карточка разбора после ответа."""
    sign = "+" if points > 0 else ""
    flags = ""
    if link_phrases:
        rows = "".join(f"<div>🔗 {esc(phrase)}</div>"
                       for phrase in link_phrases)
        flags = f'<div class="nv-flags"><b>Проверка ссылок</b>{rows}</div>'
    return (
        f'<div class="nv-result {mood}">'
        f'<div class="nv-verdict"><span>{esc(verdict)}</span>'
        f'<span class="nv-pill">{sign}{points} очков</span></div>'
        f'<div class="nv-slang">{esc(explanation["slang"])}</div>'
        f'<div class="nv-explain">{esc(explanation["text"])}</div>'
        f"{flags}"
        f'<div class="nv-real"><b>В реале:</b> '
        f'{esc(explanation["real_life"])}</div></div>'
    )


def stat_card(label, value, extra=""):
    """Небольшая карточка с подписью и большим числом."""
    return (f'<div class="nv-card"><div class="nv-label">{esc(label)}</div>'
            f'<div class="nv-big">{value}</div>{extra}</div>')


def bar(percent, color):
    """Горизонтальная полоска заполнения."""
    return (f'<div class="nv-bar"><div style="width:{percent}%;'
            f'background:{color}"></div></div>')


def avatar(name, size_class="nv-avatar"):
    """Кружок с первой буквой имени; цвет зависит от имени."""
    letter = next((ch for ch in name if ch.isalnum()), "?").upper()
    color = AVATAR_COLORS[sum(map(ord, name)) % len(AVATAR_COLORS)]
    return (f'<div class="{size_class}" style="background:{color}">'
            f"{esc(letter)}</div>")


def today_text():
    """Сегодняшняя дата словами: «понедельник, 14 декабря»."""
    today = datetime.date.today()
    return (f"{WEEKDAYS[today.weekday()]}, {today.day} "
            f"{MONTHS[today.month - 1]}")


def subject_of(text):
    """Тема письма: первое предложение текста."""
    match = re.match(r"(.+?[.!?])(\s|$)", text)
    subject = match.group(1) if match else text
    return subject if len(subject) <= 70 else subject[:67] + "…"


def chat_screen(scenario, clock):
    """Экран мессенджера или SMS: шапка с собеседником и пузырь."""
    sms = scenario.get("channel") == "sms"
    sub = ('<div class="nv-chat-sub sms">SMS</div>' if sms
           else '<div class="nv-chat-sub">в сети</div>')
    kind = " sms" if sms else ""
    return (
        '<div class="nv-chat-head"><span class="nv-back">‹</span>'
        f'{avatar(scenario["sender"])}<div>'
        f'<div class="nv-chat-name">{esc(scenario["sender"])}</div>'
        f"{sub}</div></div>"
        '<div class="nv-chat-body"><div class="nv-day-chip">Сегодня</div>'
        f'<div class="nv-bubble{kind}">{highlight_links(scenario["text"])}'
        f'<span class="nv-bubble-time">{esc(clock)}</span></div></div>'
    )


def mail_screen(scenario):
    """Экран почты: отправитель, тема и текст письма."""
    return (
        '<div class="nv-mail"><div class="nv-mail-bar"><span>‹ Входящие</span>'
        "<span>⋯</span></div>"
        f'<div class="nv-mail-from">{avatar(scenario["sender"])}<div>'
        f'<div class="nv-mail-name">{esc(scenario["sender"])}</div>'
        '<div class="nv-mail-to">кому: мне · сейчас</div></div></div>'
        f'<div class="nv-mail-subj">{esc(subject_of(scenario["text"]))}</div>'
        f'<div class="nv-mail-text">{highlight_links(scenario["text"])}</div>'
        "</div>"
    )


def call_screen(scenario):
    """Экран входящего звонка и то, что говорит собеседник."""
    return (
        '<div class="nv-callscr"><div class="nv-call-state">'
        "Входящий звонок…</div>"
        '<div class="nv-call-avatar">👤</div>'
        f'<div class="nv-call-name">{esc(scenario["sender"])}</div>'
        '<div class="nv-call-quote"><small>🗣 Говорит:</small>'
        f"«{esc(scenario['text'])}»</div></div>"
    )


def alert_screen(scenario):
    """Системное окно поверх экрана: разрешение или всплывашка."""
    icon, _, _ = CHANNELS.get(scenario.get("channel"), DEFAULT_CHANNEL)
    return (
        '<div class="nv-alert-wrap"><div class="nv-alert">'
        f'<div class="nv-alert-icon">{icon}</div>'
        f'<div class="nv-alert-title">{esc(scenario["sender"])}</div>'
        f'<div class="nv-alert-text">{highlight_links(scenario["text"])}'
        "</div></div></div>"
    )


def lock_screen(scenario, clock):
    """Экран блокировки с баннером уведомления."""
    icon, label, color = CHANNELS.get(scenario.get("channel"), DEFAULT_CHANNEL)
    meta = " meta" if scenario.get("meta") else ""
    return (
        f'<div class="nv-lock"><div class="nv-lock-date">{today_text()}</div>'
        f'<div class="nv-lock-time">{esc(clock)}</div>'
        f'<div class="nv-banner{meta}">'
        f'<div class="nv-appicon" style="background:{color}">{icon}</div>'
        '<div style="flex:1;min-width:0">'
        f'<div class="nv-banner-top"><span>{esc(label.upper())}</span>'
        "<span>сейчас</span></div>"
        f'<div class="nv-banner-title">{esc(scenario["sender"])}</div>'
        f'<div class="nv-banner-text">{highlight_links(scenario["text"])}'
        "</div></div></div></div>"
    )


def phone_screen(scenario, clock):
    """Показать сообщение так, как его показал бы настоящий телефон."""
    channel = scenario.get("channel")
    if channel in CHAT_CHANNELS:
        return chat_screen(scenario, clock)
    if channel == "email":
        return mail_screen(scenario)
    if channel == "call":
        return call_screen(scenario)
    if channel in ALERT_CHANNELS:
        return alert_screen(scenario)
    return lock_screen(scenario, clock)
