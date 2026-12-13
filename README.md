# Не ведись

Игра-симулятор телефона: игроку приходят сообщения, часть из них — мошенничество.
Попался — теряешь HP и сразу получаешь разбор, что было не так.

Финальный проект по курсу алгоритмов (Python, уровень Intermediate, тема 12:
Cybersecurity Awareness Training Game).

## Запуск

```
pip install -r requirements.txt
streamlit run app.py
```

## Тесты

```
pytest
```

## Структура

```
app.py            вход и регистрация
pages/            остальные экраны Streamlit
game/             логика игры (без streamlit)
data/             сообщения в JSON
tests/            тесты pytest
docs/AI_USAGE.md  где помогал ИИ
PLAN.md           кто что делает
```
