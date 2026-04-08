# Contacts API — ДЗ8

REST API для зберігання та управління контактами.  
Побудовано на **FastAPI** + **SQLAlchemy** + **PostgreSQL**.

---

## Стек технологій

| Технологія | Версія | Призначення |
|---|---|---|
| FastAPI | 0.115 | Web-фреймворк / Swagger UI |
| SQLAlchemy | 2.0 | ORM для роботи з БД |
| PostgreSQL | 15 | Реляційна база даних |
| Pydantic | 2.9 | Валідація даних |
| Alembic | 1.13 | Міграції бази даних |
| Uvicorn | 0.30 | ASGI-сервер |

---

## Структура проєкту

```
contacts_api/
├── app/
│   ├── database/
│   │   ├── __init__.py
│   │   └── db.py           # Підключення до PostgreSQL
│   ├── models/
│   │   ├── __init__.py
│   │   └── contact.py      # SQLAlchemy-модель Contact
│   ├── routers/
│   │   ├── __init__.py
│   │   └── contacts.py     # Всі ендпоінти /contacts
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── contact.py      # Pydantic-схеми (Create/Update/Response)
│   └── main.py             # Точка входу FastAPI-застосунку
├── alembic/
│   ├── versions/
│   │   └── 001_initial.py  # Початкова міграція
│   ├── env.py
│   └── script.py.mako
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

---

## Швидкий старт

### Варіант 1 — через Docker Compose (рекомендовано)

```bash
# 1. Клонуємо репозиторій
git clone https://github.com/your-username/UMT-pythonweb-hw-08.git
cd UMT-pythonweb-hw-08

# 2. Запускаємо всі сервіси (PostgreSQL + API)
docker-compose up --build

# 3. Відкриваємо Swagger UI
# http://localhost:8000/docs
```

### Варіант 2 — локально

```bash
# 1. Створюємо та активуємо віртуальне середовище
python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

# 2. Встановлюємо залежності
pip install -r requirements.txt

# 3. Налаштовуємо змінні середовища
cp .env.example .env
# Відредагуйте .env — вкажіть вашу DATABASE_URL

# 4. Запускаємо PostgreSQL (якщо локально)
docker run -d \
  --name contacts_postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=contacts_db \
  -p 5432:5432 \
  postgres:15-alpine

# 5. Застосовуємо міграції
alembic upgrade head

# 6. Запускаємо сервер
uvicorn app.main:app --reload

# 7. Відкриваємо Swagger UI
# http://localhost:8000/docs
```

---

## API Ендпоінти

### Contacts — `/contacts`

| Метод | URL | Опис |
|---|---|---|
| `POST` | `/contacts/` | Створити новий контакт |
| `GET` | `/contacts/` | Отримати список всіх контактів |
| `GET` | `/contacts/{id}` | Отримати контакт за ID |
| `PUT` | `/contacts/{id}` | Оновити контакт |
| `DELETE` | `/contacts/{id}` | Видалити контакт |
| `GET` | `/contacts/birthdays` | Контакти з ДН на найближчі 7 днів |

### Query-параметри для `GET /contacts/`

| Параметр | Тип | Опис |
|---|---|---|
| `first_name` | string | Пошук за іменем (часткове співпадіння) |
| `last_name` | string | Пошук за прізвищем (часткове співпадіння) |
| `email` | string | Пошук за email (часткове співпадіння) |
| `skip` | int | Кількість записів для пропуску (default: 0) |
| `limit` | int | Максимальна кількість записів (default: 100) |

---

## Модель даних Contact

```json
{
  "id": 1,
  "first_name": "Іван",
  "last_name": "Петренко",
  "email": "ivan@example.com",
  "phone": "+380501234567",
  "birthday": "1990-05-15",
  "additional_data": "Друг дитинства"
}
```

### Поля

| Поле | Тип | Обов'язкове | Опис |
|---|---|---|---|
| `first_name` | string | ✅ | Ім'я |
| `last_name` | string | ✅ | Прізвище |
| `email` | EmailStr | ✅ | Унікальна email-адреса |
| `phone` | string | ✅ | Номер телефону (7–15 цифр) |
| `birthday` | date | ✅ | День народження (не в майбутньому) |
| `additional_data` | string | ❌ | Додаткова інформація |

---

## Приклади запитів

### Створити контакт
```bash
curl -X POST "http://localhost:8000/contacts/" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Іван",
    "last_name": "Петренко",
    "email": "ivan@example.com",
    "phone": "+380501234567",
    "birthday": "1990-05-15",
    "additional_data": "Колега"
  }'
```

### Пошук за іменем
```bash
curl "http://localhost:8000/contacts/?first_name=Іван"
```

### Контакти з ДН на найближчі 7 днів
```bash
curl "http://localhost:8000/contacts/birthdays"
```

### Оновити контакт
```bash
curl -X PUT "http://localhost:8000/contacts/1" \
  -H "Content-Type: application/json" \
  -d '{"phone": "+380671234567"}'
```

### Видалити контакт
```bash
curl -X DELETE "http://localhost:8000/contacts/1"
```

---

## Swagger UI

Після запуску сервера відкрийте у браузері:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## Змінні середовища

| Змінна | За замовчуванням | Опис |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres:password@localhost:5432/contacts_db` | URL підключення до PostgreSQL |

---

## Міграції Alembic

```bash
# Застосувати всі міграції
alembic upgrade head

# Відкотити останню міграцію
alembic downgrade -1

# Створити нову міграцію
alembic revision --autogenerate -m "назва міграції"

# Переглянути поточну версію
alembic current
```
