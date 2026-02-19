# User Management API

API для управления пользователями с использованием FastAPI и PostgreSQL.

## Требования

- Python 3.8+
- PostgreSQL 12+
- pip

## Установка

### 1. Клонирование/создание проекта

```bash
cd your_project_directory
```

### 2. Создание виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка базы данных

#### Вариант 1: Локальный PostgreSQL

1. Убедись, что PostgreSQL установлен и запущен
2. Создай базу данных:

```bash
createdb user_db
```

3. Создай пользователя PostgreSQL (если требуется):

```bash
psql -U postgres
CREATE USER postgres WITH PASSWORD 'password';
ALTER ROLE postgres WITH CREATEDB;
GRANT ALL PRIVILEGES ON DATABASE user_db TO postgres;
```

4. Скопируй `.env.example` в `.env` и отредактируй подключение:

```bash
cp .env.example .env
```

Отредактируй `.env`:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/user_db
```

#### Вариант 2: Docker (опционально)

```bash
docker run --name postgres-user-db \
  -e POSTGRES_DB=user_db \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  -d postgres:15
```

### 5. Запуск приложения

```bash
cd path/to/project
python main.py
```

Или через uvicorn напрямую:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: `http://localhost:8000`

## API Документация

### Интерактивная документация

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Эндпоинты

#### 1. Проверка здоровья API

```http
GET /health
```

**Ответ:**
```json
{
  "status": "ok",
  "message": "API работает корректно"
}
```

#### 2. Создание пользователя

```http
POST /api/users
Content-Type: application/json

{
  "first_name": "Иван",
  "last_name": "Иванов",
  "login": "ivan_ivanov",
  "email": "ivan@example.com",
  "password": "SecurePass123!"
}
```

**Успешный ответ (201 Created):**
```json
{
  "id": 1,
  "first_name": "Иван",
  "last_name": "Иванов",
  "login": "ivan_ivanov",
  "email": "ivan@example.com",
  "created_at": "2024-01-15T10:30:45.123456"
}
```

**Ошибки:**

1. **Email невалиден (400 Bad Request):**
```json
{
  "detail": "Некорректный формат email адреса"
}
```

2. **Логин невалиден (400 Bad Request):**
```json
{
  "detail": "Логин должен быть от 3 до 20 символов и содержать только буквы, цифры и подчёркивание"
}
```

3. **Пароль слишком слабый (400 Bad Request):**
```json
{
  "detail": "Пароль должен содержать минимум 8 символов, заглавную букву, цифру и спецсимвол"
}
```

4. **Логин/Email уже существует (409 Conflict):**
```json
{
  "detail": "Пользователь с логином 'ivan_ivanov' уже существует"
}
```

## Требования к данным

### First Name / Last Name
- Минимум 1 символ
- Максимум 255 символов
- Обязательные поля

### Login
- Минимум 3 символа
- Максимум 20 символов
- Только буквы (a-z, A-Z), цифры (0-9) и подчёркивание (_)
- Должен быть уникален
- Обязательное поле

### Email
- Должен быть валидным email адресом
- Максимум 255 символов
- Должен быть уникален
- Обязательное поле

### Password
- Минимум 8 символов
- Максимум 255 символов
- Должен содержать:
  - Минимум одну заглавную букву (A-Z)
  - Минимум одну цифру (0-9)
  - Минимум один специальный символ (!@#$%^&*()_+-=[]{}|;:,.<>?)
- Обязательное поле

## Тестирование с помощью curl

```bash
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Иван",
    "last_name": "Иванов",
    "login": "ivan_ivanov",
    "email": "ivan@example.com",
    "password": "SecurePass123!"
  }'
```

## Тестирование с помощью Python

```python
import requests

url = "http://localhost:8000/api/users"
user_data = {
    "first_name": "Мария",
    "last_name": "Петрова",
    "login": "maria_petrova",
    "email": "maria@example.com",
    "password": "SecurePass456!"
}

response = requests.post(url, json=user_data)
print(response.status_code)
print(response.json())
```

## Структура проекта

```
.
├── main.py              # Основное приложение FastAPI с эндпоинтами
├── models.py            # SQLAlchemy модели БД
├── database.py          # Конфигурация подключения к БД
├── schemas.py           # Pydantic схемы для валидации и сериализации
├── utils.py             # Утилиты (валидация, хеширование паролей)
├── config.py            # Конфигурация приложения
├── requirements.txt     # Зависимости Python
├── .env.example         # Пример переменных окружения
└── README.md            # Этот файл
```

## Используемые технологии

- **FastAPI** - современный веб-фреймворк для создания API
- **SQLAlchemy** - ORM библиотека для работы с БД
- **Pydantic** - валидация данных и сериализация
- **Passlib** - безопасное хеширование паролей (bcrypt)
- **email-validator** - валидация email адресов
- **psycopg2** - драйвер PostgreSQL для Python
- **Uvicorn** - ASGI сервер

## Безопасность

✅ **Реализовано:**
- Хеширование паролей с использованием bcrypt
- Валидация email адресов
- Проверка на уникальность логина
- Проверка на уникальность email
- Валидация требований к паролю
- SQL injection protection (через SQLAlchemy ORM)
- Логирование попыток создания пользователя

## Возможные улучшения

- [ ] Двухфакторная аутентификация
- [ ] JWT токены для авторизации
- [ ] Эндпоинт для получения пользователя
- [ ] Эндпоинт для удаления пользователя
- [ ] Эндпоинт для обновления пользователя
- [ ] Рейт-лимитинг
- [ ] Тестирование с использованием pytest
- [ ] Docker контейнеризация
- [ ] CI/CD пайплайн

## Лицензия

MIT
