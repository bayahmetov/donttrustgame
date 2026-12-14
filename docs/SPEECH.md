# Выступление: 5 минут, 9 слайдов

Презентация: `streamlit run presentation.py --server.port 8502`
(короткая версия по умолчанию, полная — `?full=1`, держим для вопросов).
Игра для демо: `streamlit run app.py` — заранее открыть во второй вкладке.

| # | Слайд | Кто | Время |
|---|---|---|---|
| 1 | Title | Ерасыл | 0:15 |
| 2 | Problem | Аидар | 0:30 |
| 3 | The game | Ерасыл | 0:40 |
| 4 | Heap | Ерасыл | 0:40 |
| 5 | Boss graph | Ерасыл | 0:40 |
| 6 | Levenshtein + passwords | Аидар | 0:45 |
| 7 | Testing + errors | Аидар | 0:20 |
| 8 | Live demo | Аидар 0:40 → Ерасыл 0:20 | 1:00 |
| 9 | Questions | оба | — |

Итого ≈ 4:50. Ерасыл ≈ 2:35, Аидар ≈ 2:15.
Листает тот, кто говорит (стрелка →). В квадратных скобках — что нажать.

---

## 1. Title — Ерасыл (0:15)

> Hi, we are Yerassyl and Aidar. Our project is **"Don't fall for it"** —
> a phone simulator that teaches people to recognise scams.
> It's written in Python with Streamlit and SQLite.

*Суть: кто мы и что за проект.*

## 2. Problem — Аидар (0:30)

> Most scams don't break into your phone — they trick **you** into opening
> the door. Scammers use four levers: urgency, authority, greed and fear.
> On the right is a real message from our game: a fake bank asks you to
> confirm your account within 30 minutes. Antivirus can't stop you from
> typing the code yourself. Only practice can — so we built a game for it.

*Суть: мошенники обманывают людей, а не телефоны; наша игра — тренировка.*

## 3. The game — Ерасыл (0:40)

> The game has five days: phishing, social engineering, passwords,
> devices — and on day five, a boss call. Every message has the same four
> buttons: open, reply, ignore, report. Let me report this one.
> **[нажать «🚩 Пожаловаться» на телефоне]**
> Correct — plus ten points, and the game explains the red flags: the link
> is one letter away from the real bank. If you fall for a scam, you lose
> HP — the battery. And sometimes the game itself tries to scam you:
> a fake update, or "plus 500 points for your password".

*Суть: 5 дней, 4 кнопки, разбор после ответа, HP, ловушки от самой игры.*

## 4. Heap — Ерасыл (0:40)

> After every answer the game chooses the next message with a **heap**.
> We push pairs: minus the number of mistakes in that topic, and the index.
> heapq always pops the smallest, so the minus puts the weakest topic first.
> Watch: if Wi-Fi is my weakest topic — **[поднять ползунок «Wi-Fi, QR &
> apps» до 4]** — Wi-Fi messages jump to the top. The index keeps the
> original order when mistakes are equal. It's O(n log n) per pick, and a
> day has only ten messages, so it's instant.

*Суть: куча ставит первой тему, где больше ошибок; минус — потому что heapq
достаёт минимум.*

## 5. Boss graph — Ерасыл (0:40)

> The boss is a call from a fake "bank security service". It's stored as a
> **graph**: every reply is an edge, every line of the scammer is a node.
> There's even a cycle — the scammer keeps pushing in a loop.
> When the game loads, **DFS** checks that from every node you can reach an
> ending; the visited set stops it from looping forever.
> The hint button uses **BFS**: it goes level by level, so the first safe
> ending it finds is the closest one. **[нажать PRESSURE]** From here the
> safest move is to hang up. Both are O(V + E).

*Суть: DFS — проверка, что из любой реплики есть выход; BFS — кратчайший
безопасный путь для подсказки.*

## 6. Levenshtein + passwords — Аидар (0:45)

> My part is checking links and passwords. Fake sites copy real names with
> one or two changes — like "barys-pay.co" instead of "baryspay.kz".
> **Levenshtein distance** counts the minimum edits — insert, delete or
> replace — using a dynamic-programming table. The bottom-right cell is the
> answer: one edit away, so it's a lookalike. It's O(n × m).
> And we never store passwords — only a **salted PBKDF2 hash** with a
> hundred thousand rounds.

*Суть: расстояние Левенштейна ловит поддельные домены; пароли — только хеш
с солью.*

## 7. Testing + errors — Аидар (0:20)

> We have **158 automated pytest tests**: rules, algorithms, the database
> and even the game texts. **[нажать «Run the whole suite live»]**
> All pass in about a second. Bad input — a broken file, a short nickname,
> an unknown action — gives a clear message instead of a crash.

*Суть: 158 тестов, все зелёные; ошибки не роняют программу.*

## 8. Live demo — Аидар 0:40 → Ерасыл 0:20

**[нажать «Open the game», переключиться на вкладку с игрой]**

Аидар:
> Now the real game. I register a new player — the password is saved as a
> hash. I answer one message… and here's the stats page: a matplotlib chart
> of where I make the most mistakes.

Ерасыл:
> And the final boss: the scammer calls. I press the hint — that's the BFS
> path — and hang up safely.

*Суть: регистрация → ответ → статистика → босс с подсказкой.*

## 9. Questions — оба

> Thank you! Our limitations and AI usage are on the slide.
> We're happy to answer your questions.

---

## Если спросят (держим полную версию `?full=1`)

| Вопрос | Кто | Где показать |
|---|---|---|
| Почему именно эти структуры данных? | оба | слайд Data structures |
| Как устроен проект, кто что делал? | Аидар | слайд Architecture |
| Как хранится пароль, сколько подбирать? | Аидар | слайд Passwords |
| Что будет, если сломать файл или ввод? | Аидар | слайд Errors — кнопки «сломать» |
| Почему минус в куче? Почему BFS, а не DFS для подсказки? | Ерасыл | слайды Heap, Boss graph |

Каждый должен уметь ответить и про чужую часть — спрашивают любого.
