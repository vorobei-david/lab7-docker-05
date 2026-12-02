# Задача 5: Трекер привычек (Habit Tracker)

**Студент:** Воробей Д.А.

API привычек + MongoDB (или PostgreSQL). Compose: `api` и `db`. CRUD привычки, отметка «выполнено за день». `.env.example` с URI БД.

## Запуск
Скопировать `.env.example` в `.env` (`copy .env.example .env` в Windows CMD или `cp .env.example .env` в Bash). Затем `docker compose up --build -d`, `docker compose ps`. Сеть Compose создаётся автоматически; том habit_data сохраняет БД. API ждёт healthy БД.
## Проверка
Открыть http://localhost:8000/docs. GET /health → status ok; POST /habits с `{"name":"Чтение"}` → 201; GET /habits → запись; PUT /habits/1 → новое имя; POST /habits/1/checkins с `{"day":"2026-12-02"}` → completed true; повтор не создаёт дубликат; DELETE /habits/1 → 204. Использовать фактически полученный ID. `docker compose down` останавливает сервисы, том остаётся. Docker здесь недоступен, запуск нужно проверить локально.
