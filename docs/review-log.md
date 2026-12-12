# Журнал рев’ю

## ЛР3

На момент рев’ю таблиці ротації в репозиторії курсу не знайшла, тому обрала обидва запасні PR курсу.

- [PR №3 · Пагінація списку записів](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3#pullrequestreview-6312525989)
  Зріз `items[offset:limit]` повертає порожню другу сторінку при `offset=20` і `limit=20`, тому запропонувала обчислювати верхню межу як `offset + limit` і додати тест із ненульовим зміщенням.
- [PR №4 · Часткове оновлення запису](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4#pullrequestreview-6312548881)
  Зміна лише назви скидає опис і статус, тому запропонувала застосовувати до наявного запису лише передані поля через `model_dump(exclude_unset=True)`.

Станом на 12 грудня 2026 року до моїх PR №18 і №19 зауважень не надійшло.
