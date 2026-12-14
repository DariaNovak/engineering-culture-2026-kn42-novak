# Відкат 0.1.1 на 0.1.0

## Що сталось

14 грудня 2026 року о 23:33:48.860 за Києвом запустили v0.1.1 тією ж
командою, що й v0.1.0, змінивши лише тег. Обидва образи вже були завантажені
з GHCR. Контейнер завершив роботу з кодом 3.

```bash
docker run --rm -p 8000:8000 ghcr.io/darianovak/engineering-culture-2026-kn42-novak:v0.1.1
```

```text
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Через 2,47 с після запуску скрипт знайшов у логу причину:

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

Перевірка виконується під час старту застосунку в `lifespan`.
Тести API пройшли, бо вони не запускали цей етап.

## Що зробили

Запустили попередню версію у фоновому режимі й опитували `/health` до першої
успішної відповіді.

```bash
cid=$(docker run --rm -d -p 8000:8000 ghcr.io/darianovak/engineering-culture-2026-kn42-novak:v0.1.0)
curl -fsS http://127.0.0.1:8000/health
```

О 23:33:53.156 отримали відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

Від запуску v0.1.1 до відновлення минуло **0,072 хвилини** (4,29 с за
секундоміром). Завантаження образів у цей час не входить. Відкат відновлює
доступність API. Заявки з пам'яті зупиненого процесу він не відновлює.

## Що далі

Щоб звільнити порт 8000, зупинили тестовий контейнер v0.1.0.
Повторно запустили той самий образ v0.1.1 із заданим оточенням.

```bash
docker stop "$cid"
docker run --rm -d -p 8000:8000 -e APP_ENV=production ghcr.io/darianovak/engineering-culture-2026-kn42-novak:v0.1.1
curl -fsS http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.1"}
```

У [README](../README.md#запуск-з-релізу) залишили перевірену команду
з v0.1.0, щоб для першого запуску не доводилося вибирати оточення.

## Що зробили б інакше

До публікації образу варто запустити його в CI командою з README з новим
тегом і перевірити версію у відповіді `/health`. Для v0.1.1 окремо перевірили б
успішний старт із заданим `APP_ENV` і зрозуміле повідомлення без цієї змінної.
