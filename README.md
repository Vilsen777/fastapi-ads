# fastapi-ads

Учебный сервис объявлений купли/продажи: FastAPI + PostgreSQL + Docker Compose.

## Запуск

```bash
cp .env.example .env   # замените change_me на свой пароль
docker compose up --build
```

## Методы

- `POST /advertisement`
- `GET /advertisement/{advertisement_id}`
- `PATCH /advertisement/{advertisement_id}`
- `DELETE /advertisement/{advertisement_id}`
- `GET /advertisement?title=&description=&author=&price=&min_price=&max_price=`

## Проверка

```bash
python -m pip install requests
python check_api.py
```