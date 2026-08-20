# VSU AMM Bot

Официальный Telegram-бот факультета ПММ ВГУ.

Новая реализация пока содержит архитектурный каркас и не обслуживает пользователей.

## Архитектура

- `src/domain` — сущности, value objects и бизнес-правила;
- `src/application` — сценарии приложения и порты;
- `src/adapters/input` — Telegram handlers и фоновые задания;
- `src/adapters/output` — PostgreSQL, Telegram, VK и файловое хранилище;
- `src/infrastructure` — конфигурация и техническая инфраструктура;
- `src/bootstrap` — сборка зависимостей и запуск приложения;
- `tests` — unit-, integration- и end-to-end-тесты.

Подробнее: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Локальная разработка

Требуется Python 3.11 или новее.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
```

Для локальных переменных окружения скопируйте `.env.example` в `.env` и
заполните значения. Файл `.env` не должен попадать в Git.

## Docker

```powershell
docker compose up --build
```

Сейчас контейнер приложения только проверяет точку входа и завершается. Бот и
worker будут подключены после реализации соответствующих адаптеров.
