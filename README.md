# Лабораторная работа №12 - FastAPI-платформа для фриланса

## Автор

- ФИО: Савенков Денис Юрьевич
- Группа: 221331
- Вариант: 12
- Предметная область: фриланс-платформа
- Уровень: повышенная сложность, выполнены 8 заданий

## Назначение проекта

Проект реализует production-like веб-приложение для фриланс-площадки. В системе есть регистрация пользователей, роли клиента, фрилансера и администратора, проекты, предложения, контракты, escrow-платежи, отзывы и административная отчётность. Для автоматической проверки проект оставлен лёгким: используется SQLite, но схема содержит ограничения целостности, индексы, внешние ключи и проверки бизнес-правил.

## Архитектура

```text
Клиент / Swagger / curl
        |
        v
FastAPI-приложение
  |-- auth: PBKDF2-хеширование паролей, HMAC access token, проверки ролей
  |-- projects: CRUD, права владельца и администратора, безопасные UPDATE
  |-- marketplace: предложения, контракты, escrow, отзывы, отчёты
        |
        v
SQLite database
  |-- foreign keys, CHECK, UNIQUE
  |-- индексы по статусам, владельцам, навыкам, предложениям и контрактам
```

## Выполненные задания повышенной сложности

| Задание | Что реализовано |
| --- | --- |
| Полноценное веб-приложение | FastAPI marketplace с авторизацией, CRUD, отчётами и разграничением прав. |
| AI code review | Замечания и исправления описаны в `docs/CODE_REVIEW.md`. |
| Сравнение локальной LLM | Анализ локальной и облачной модели находится в `docs/LOCAL_LLM_COMPARISON.md`. |
| AI в CI/CD | Workflow `.github/workflows/ai-pr-summary.yml` запускает тесты и готовит PR summary. |
| IDE-плагин | Расширение VS Code находится в `vscode-extension/` и создаёт preview prompt для выделенного кода. |
| Сравнение моделей | Отчёт находится в `docs/MODEL_COMPARISON.md`. |
| Тесты и покрытие | Pytest-набор проверяет auth, marketplace и негативные сценарии; покрытие описано в `docs/COVERAGE_REPORT.md`. |
| Анализ hallucination | Эссе с конкретными рисками находится в `docs/HALLUCINATION_ESSAY.md`. |

## Локальная установка

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -U pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Запуск API

```powershell
$env:FREELANCE_DB_PATH="data/freelance.db"
$env:FREELANCE_SECRET_KEY="local-dev-secret"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Полезные адреса:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Healthcheck: `http://127.0.0.1:8000/health`

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

`docker-compose.yml` берёт `FREELANCE_SECRET_KEY` из окружения, имеет безопасный dev-fallback и проверяет работоспособность API через healthcheck.

## Тесты и покрытие

```powershell
python -m pytest -q
```

Ожидаемое состояние:

- Тесты авторизации и marketplace проходят.
- В `pytest.ini` задан минимальный порог покрытия 90%.
- Отчёт о покрытии задокументирован в `docs/COVERAGE_REPORT.md`.

## Примеры API

Регистрация клиента:

```powershell
curl -X POST http://127.0.0.1:8000/auth/register `
  -H "Content-Type: application/json" `
  -d "{\"email\":\"client@example.com\",\"full_name\":\"Client User\",\"role\":\"client\",\"password\":\"strong-password\"}"
```

Вход:

```powershell
curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d "{\"email\":\"client@example.com\",\"password\":\"strong-password\"}"
```

Создание проекта:

```powershell
curl -X POST http://127.0.0.1:8000/projects `
  -H "Authorization: Bearer <TOKEN>" `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"Build analytics dashboard\",\"description\":\"Need reliable metrics for freelance marketplace.\",\"budget\":1200,\"required_skill\":\"FastAPI\"}"
```

Список проектов:

```powershell
curl "http://127.0.0.1:8000/projects?status_filter=open&skill=FastAPI"
```

Создание контракта по принятому предложению:

```powershell
curl -X POST http://127.0.0.1:8000/contracts `
  -H "Authorization: Bearer <CLIENT_TOKEN>" `
  -H "Content-Type: application/json" `
  -d "{\"proposal_id\":1}"
```

## Структура проекта

```text
app/                 FastAPI-приложение и SQLite-схема
tests/               pytest-набор для auth и marketplace workflows
docs/                отчёты по заданиям, review notes, сравнение моделей, покрытие
.github/workflows/   тесты и опциональный AI PR summary
vscode-extension/    команда VS Code для preview prompt по выделенному коду
```
