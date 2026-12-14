FROM python:3.12-slim

WORKDIR /app

# Python бачить пакет у src, а сервер приймає запити через порт контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміни в обробниках заявок не скидають кеш залежностей.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Для роботи з заявками в пам'яті достатньо звичайного користувача.
RUN useradd --create-home --uid 1000 app
USER app

# Як і make run, модуль app читає порт з APP_PORT (типово 8000).
EXPOSE 8000
CMD ["python", "-m", "app"]
