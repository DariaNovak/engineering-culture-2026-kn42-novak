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

```bash
docker logs --tail 100 helpdesk
```

Після успішного старту шукайте `Application startup complete.`

## Як відкотити реліз

```bash
docker stop helpdesk
```

Очікуйте `helpdesk`. Якщо контейнер уже видалено, переходьте до
[запуску v0.1.0](rollback.md#що-зробили). Очікуйте `"version":"0.1.0"`.
Заявки з пам’яті зупиненого процесу буде втрачено.
