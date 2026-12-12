# Пайплайн

## Дефект 1. CI не запускався на pull request

У початковому `ci.yml` була лише подія `push` у `main`. Після відкриття
[PR №21](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/pull/21) для коміту `22993a0` запустилася
[перевірка курсу](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/actions/runs/48989560232), але завдань `lint`, `test` і `build` не було.

У [коміті d267020](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/commit/d267020) до `on` додано `pull_request:`.
Перевірка після злиття в `main` також залишилася.

## Дефект 2. Завдання lint не отримувало файлів репозиторію

[Під час налаштування Python](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/actions/runs/48989632982/job/150680955696)
кеш pip не знайшов ані `requirements.txt`, ані `pyproject.toml`.
До `make lint` виконання не дійшло. Завдання мають окремі робочі каталоги,
тому отримання коду в `test` та `build` не допомагало `lint`.

У [коміті 6c2bb1c](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/commit/6c2bb1c) першим кроком `lint` додано
`actions/checkout@v7`. Тепер `actions/setup-python@v7` бачить файл залежностей.

## Дефект 3. Завдання test ігнорувало падіння тестів

Для перевірки в тесті дев’яти одиниць по 20 очікувану суму тимчасово змінено
зі 180 на 181. [Перший запуск test](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/actions/runs/48989763621/job/150681365374)
показав `1 failed, 57 passed` і код виходу 2. Завдання залишилося зеленим
через `continue-on-error: true` у кроці `make test`. Загальний прогін
був червоним через окремий запуск тестів у `build`.

Після видалення цього параметра [той самий тест](https://github.com/DariaNovak/engineering-culture-2026-kn42-novak/actions/runs/48989836642/job/150681596029)
зупинив `test` із помилкою. Очікувану суму повернуто до 180.
Для локальної перевірки слід виконати `make lint` і `make test`.
Успішний `build` зберігає HTML-звіт покриття в артефакті `coverage-html`.
