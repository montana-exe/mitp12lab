# ЛР №12 — AI-ассистированная разработка

## Автор

- **ФИО**: Савенков Денис Юрьевич
- **Группа**: 221331
- **Вариант**: 12
- **Предметная область**: платформа для фриланса
- **Уровень**: повышенный

## Что реализовано

Проект представляет собой рабочее FastAPI-приложение для фриланс-платформы:

- регистрация и логин с HMAC-подписанным JWT-подобным токеном;
- роли `client`, `freelancer`, `admin`;
- CRUD основной сущности `projects`;
- связанные сущности: `proposals`, `contracts`, `escrow_payments`, `reviews`;
- отчёт администратора `/reports/marketplace`;
- SQLite-хранилище с индексами и ограничениями целостности;
- Dockerfile и `docker-compose.yml`;
- pytest + coverage threshold `90%`;
- GitHub Actions workflow с тестами и AI PR summary;
- минимальное VS Code extension для объяснения выделенного кода.

## Соответствие заданиям повышенной сложности

| Задание | Результат |
| --- | --- |
| 1. Полноценное веб-приложение | FastAPI API с auth, CRUD, связанными сущностями, отчётом и ролями |
| 2. Code review AI-кода | [docs/CODE_REVIEW.md](docs/CODE_REVIEW.md) |
| 3. Локальная LLM | [docs/LOCAL_LLM_COMPARISON.md](docs/LOCAL_LLM_COMPARISON.md) |
| 4. AI в CI/CD | [.github/workflows/ai-pr-summary.yml](.github/workflows/ai-pr-summary.yml) |
| 5. IDE-плагин | [vscode-extension/](vscode-extension/) |
| 6. Сравнение моделей | [docs/MODEL_COMPARISON.md](docs/MODEL_COMPARISON.md) |
| 7. Тесты с покрытием 90%+ | [docs/COVERAGE_REPORT.md](docs/COVERAGE_REPORT.md) |
| 8. Галлюцинации ИИ | [docs/HALLUCINATION_ESSAY.md](docs/HALLUCINATION_ESSAY.md) |

## Установка

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -U pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Запуск API

```powershell
$env:FREELANCE_DB_PATH="data/freelance.db"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

API будет доступен на `http://127.0.0.1:8000`.

Документация FastAPI:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Запуск через Docker

```powershell
docker compose up --build
```

## Тесты

```powershell
python -m pytest -q
```

Ожидаемый результат:

- `7 passed`
- coverage `93.14%`
- порог покрытия `90%`

## Основные endpoint

### Auth

```http
POST /auth/register
POST /auth/login
GET /users/me
```

Пример регистрации:

```json
{
  "email": "client@example.com",
  "full_name": "Client User",
  "role": "client",
  "password": "strong-password"
}
```

### Projects

```http
POST /projects
GET /projects
GET /projects/{project_id}
PUT /projects/{project_id}
DELETE /projects/{project_id}
```

Пример проекта:

```json
{
  "title": "Build freelance analytics dashboard",
  "description": "Need a reliable dashboard for marketplace metrics.",
  "budget": 1200,
  "required_skill": "FastAPI"
}
```

### Marketplace flow

```http
POST /projects/{project_id}/proposals
POST /contracts
POST /contracts/{contract_id}/escrow
POST /contracts/{contract_id}/complete
POST /contracts/{contract_id}/reviews
GET /reports/marketplace
```

## Переменные окружения

| Переменная | Значение по умолчанию | Описание |
| --- | --- | --- |
| `FREELANCE_DB_PATH` | `data/freelance.db` | Путь к SQLite базе |
| `FREELANCE_SECRET_KEY` | `lab12-dev-secret-change-me` | Ключ подписи токенов |
| `FREELANCE_TOKEN_TTL` | `3600` | Время жизни токена в секундах |

## Структура

```text
app/                 FastAPI приложение
tests/               pytest + coverage
docs/                отчёты по заданиям 2, 3, 5, 6, 7, 8
.github/workflows/   CI/CD и AI PR summary
vscode-extension/    минимальное расширение VS Code
```
