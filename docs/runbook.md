# Runbook

## Як запустити

```bash
docker run --name helpdesk --rm -d -p 127.0.0.1:8000:8000 -e APP_ENV=production ghcr.io/darianovak/engineering-culture-2026-kn42-novak:v0.1.1
```

Очікуйте ідентифікатор контейнера.

## Як перевірити, що сервіс живий

```bash
curl -fsS http://127.0.0.1:8000/health
```

Очікуйте `{"status":"ok","version":"0.1.1"}`.

## Де логи

Сервіс пише JSON у stdout. Локально запустіть `make run > service.log 2>&1`.
У події `request` поле `request_id` збігається з заголовком `X-Request-ID`.
Для 5xx шукайте рівень `error`, а для винятків також поле `exception`.

```bash
docker logs --tail 100 helpdesk
```

Після старту шукайте `service.start`. В іншому терміналі перевірте стан сервісу.

```bash
python tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
```

Код виходу 0 означає, що `/health` повернув 200. За іншого коду перевірте
порт і логи запуску. Якщо сервіс відповідає, порівняйте приріст `errors_total`
і `requests_total` за [правилами SLO](slo.md).

## Як відкотити реліз

```bash
docker stop helpdesk
```

Очікуйте `helpdesk`. Якщо контейнер уже видалено, переходьте до
[запуску v0.1.0](rollback.md#що-зробили). Очікуйте `"version":"0.1.0"`.
Заявки з пам’яті зупиненого процесу буде втрачено.
