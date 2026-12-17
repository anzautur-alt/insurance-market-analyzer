# TASK-02.4.1. Первый запуск и проверка доступности

**Статус — выполнено.** Приложение запущено из виртуального окружения, базовые страницы и служебные API отвечают **HTTP 200**. Запросы к моделям ИИ (`/analyze_text`, `/analyze_image`, `/parse_demo`) **не выполнялись**.

**Дата выполнения — 17 декабря 2026 года, МСК.** Фактически затрачено около 5 минут, с 11:08 до 11:13 МСК.

---

## Команда запуска

Из корня проекта `PEm08_Insurance_Market_Analyzer`:

```powershell
.\.venv\Scripts\python.exe run.py
```

Uvicorn сообщил: `Uvicorn running on http://0.0.0.0:8000`. Для браузера используется **http://localhost:8000** (порт **8000**).

При старте в консоли отображено (без секретов): провайдер **openai**, модели **gpt-4o-mini-2024-07-18**, ключ **настроен**.

**Сервер оставлен запущенным** в фоновом процессе для ручного тестирования.

---

## Проверка `.env` (без вывода ключей)

| Проверка | Результат |
|----------|-----------|
| Файл `.env` существует | да |
| `AI_PROVIDER` → загрузка в приложении | **openai** |
| `OPENAI_MODEL` | **gpt-4o-mini-2024-07-18** |
| `OPENAI_VISION_MODEL` | **gpt-4o-mini-2024-07-18** |
| `OPENAI_API_KEY` задан (непустой) | да |
| `PROXY_API_KEY` задан | нет (для openai не требуется) |
| `API_HOST` / `API_PORT` | `0.0.0.0` / `8000` |
| `.env` в Git | **игнорируется** (`.gitignore:12:.env`) |

Проверка загрузки: `settings.is_api_key_configured` → **True**.

---

## Результаты HTTP-проверок

Базовый URL: **http://127.0.0.1:8000**

| URL | Назначение | HTTP | Примечание |
|-----|------------|------|------------|
| `/` | главная (веб-интерфейс) | **200** | HTML, ~12.7 KB |
| `/docs` | Swagger UI | **200** | |
| `/redoc` | ReDoc | **200** | |
| `/health` | health check | **200** | JSON: `{"status":"healthy","service":"Competitor Monitor","version":"1.0.0"}` — **внешний API не вызывается** (см. `health_check` в `backend/main.py`) |
| `/history` | история запросов | **200** | локальное чтение `history.json`, **6 записей**, история не изменялась |

Запрещённые маршруты **не вызывались**: `/analyze_text`, `/analyze_image`, `/parse_demo`.

---

## Эндпоинты из OpenAPI (`/openapi.json`)

| Метод | Путь | Входные параметры |
|-------|------|-------------------|
| **GET** | `/` | нет |
| **POST** | `/analyze_text` | JSON body: `text` (строка, min 10 символов) — схема `TextAnalysisRequest` |
| **POST** | `/analyze_image` | `multipart/form-data`: поле файла `file` |
| **POST** | `/parse_demo` | JSON body: `url` (строка) — схема `ParseDemoRequest` |
| **GET** | `/history` | нет |
| **DELETE** | `/history` | нет |
| **GET** | `/health` | нет |

Дополнительно FastAPI: **GET** `/docs`, **GET** `/redoc`, статика **GET** `/static/*`.

Служебные схемы документации не дублируют бизнес-эндпоинты анализа.

---

## Логи сервера

- Критических записей (**ERROR**, **Traceback**) **нет**.
- Старт: parser/history сервисы инициализированы, **OpenAI-сервис при старте не создавался** (ленивая инициализация) — обращений к OpenAI при запуске не было.
- Зафиксирован **GET /json/version → 404** (сторонний/служебный запрос, не эндпоинт приложения); на работу UI не влияет.

---

## Состояние Git

```
On branch master
Modified (не закоммичено): .gitignore, backend/config.py, backend/services/openai_service.py, env.example.txt, run.py
Untracked: data/, docs/
.env — не отслеживается
```

Коммиты не создавались.

---

## Ссылки для ручного тестирования

| Ресурс | URL |
|--------|-----|
| Веб-интерфейс | [http://localhost:8000/](http://localhost:8000/) |
| Swagger UI | [http://localhost:8000/docs](http://localhost:8000/docs) |
| ReDoc | [http://localhost:8000/redoc](http://localhost:8000/redoc) |
| Health | [http://localhost:8000/health](http://localhost:8000/health) |

---

## Ограничения задачи

| Ограничение | Соблюдено |
|-------------|-----------|
| Без запросов к моделям ИИ | да |
| Код, `.env`, `data/` не менялись | да |
| Секреты не выводились | да |
| История не удалялась | да |