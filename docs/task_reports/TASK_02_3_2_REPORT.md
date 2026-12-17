# TASK-02.3.2. Настройка подключения к OpenAI API

**Статус — выполнено.** Реализовано переключение провайдеров `openai` / `proxyapi` через `.env`, опциональное переопределение `API_BASE_URL`, понятные ошибки при отсутствии ключа. Файл `.env` создан локально и исключён из Git.

**Дата выполнения — 17 декабря 2026 года, МСК.** Фактически затрачено около 15 минут, с 10:53 до 11:08 МСК.

---

## Изменённые и созданные файлы

| Файл | Действие |
|------|----------|
| `.gitignore` | добавлена строка `.env` |
| `backend/config.py` | выбор провайдера, ключи, base URL, валидация |
| `backend/services/openai_service.py` | использование новых настроек, отложенная инициализация клиента |
| `run.py` | отображение `AI_PROVIDER` и статуса ключа активного провайдера |
| `env.example.txt` | актуализирован шаблон переменных |
| `.env` | **создан локально** (не в Git): `AI_PROVIDER=openai`, пустые ключи, модели, host/port |
| `docs/task_reports/TASK_02_3_2_REPORT.md` | этот отчёт |

Код промптов, эндпоинты, парсер и `data/` **не менялись**.

---

## Как это работает (простыми словами)

1. В `.env` задаёте **`AI_PROVIDER`**: `openai` или `proxyapi`.
2. Приложение подставляет **нужный ключ** и **адрес API**:
   - **OpenAI** — `OPENAI_API_KEY` и `https://api.openai.com/v1`;
   - **ProxyAPI** — `PROXY_API_KEY` и `https://api.proxyapi.ru/openai/v1`.
3. Если указан **`API_BASE_URL`**, он заменяет адрес по умолчанию (удобно для тестов или нестандартных шлюзов).
4. Имена моделей по-прежнему задаются **`OPENAI_MODEL`** и **`OPENAI_VISION_MODEL`**.
5. Клиент к API создаётся **при первом обращении** к сервису (не при импорте), чтобы сервер мог стартовать без ключа; при первом AI-запросе без ключа будет понятная ошибка.

### Переключение провайдеров

| `AI_PROVIDER` | Ключ | Базовый URL (если нет `API_BASE_URL`) |
|---------------|------|----------------------------------------|
| `openai` | `OPENAI_API_KEY` | `https://api.openai.com/v1` |
| `proxyapi` | `PROXY_API_KEY` | `https://api.proxyapi.ru/openai/v1` |

Пример для OpenAI (текущий `.env`):

```dotenv
AI_PROVIDER=openai
OPENAI_API_KEY=<ваш ключ>
```

Пример для ProxyAPI:

```dotenv
AI_PROVIDER=proxyapi
PROXY_API_KEY=<ваш ключ>
```

---

## Технические изменения

### `backend/config.py`

- Поля: `ai_provider`, `openai_api_key`, `proxy_api_key`, `api_base_url` (из env **`API_BASE_URL`**).
- Методы `get_resolved_api_key()` и `get_resolved_base_url()` с сообщениями на русском.
- Свойство `is_api_key_configured` для `run.py`.
- Некорректный `AI_PROVIDER` отсекается типом `Literal` (ошибка валидации Pydantic).

### `backend/services/openai_service.py`

- При старте сервиса вызываются `get_resolved_api_key()` / `get_resolved_base_url()`.
- Глобальный объект `openai_service` — **ленивая обёртка**, чтобы `import backend.main` не требовал ключ сразу.

### `.gitignore`

```
git check-ignore -v .env
→ .gitignore:12:.env    .env
```

---

## Локальные тесты (без внешних API)

Использовались фиктивные ключи (`sk-test-fake`, `px-test-fake`) и `unittest.mock` для класса `OpenAI`.

| Тест | Ожидание | Результат |
|------|----------|-----------|
| Провайдер **openai** | URL OpenAI, ключ из `OPENAI_API_KEY` | **PASS** |
| Провайдер **proxyapi** | URL ProxyAPI, ключ из `PROXY_API_KEY` | **PASS** |
| Нет ключа при **openai** | `ValueError` с текстом про `OPENAI_API_KEY` | **PASS** |
| Нет ключа при **proxyapi** | `ValueError` с текстом про `PROXY_API_KEY` | **PASS** |
| Некорректный `AI_PROVIDER` | `ValidationError` (Pydantic) | **PASS** |
| `API_BASE_URL` override | Возвращается заданный URL | **PASS** |
| Смена моделей в настройках | `openai_model` / `openai_vision_model` | **PASS** |
| `import backend.main` без ключа | Импорт без падения | **PASS** |
| `OpenAIService` + mock `OpenAI` | Клиент создаётся без сети | **PASS** |
| Ленивая инициализация без ключа | `ValueError` при обращении к методу сервиса | **PASS** |
| `.env` в Git ignore | `git check-ignore` | **PASS** |

Реальные HTTP-запросы к OpenAI/ProxyAPI **не выполнялись**.

---

## Состояние Git

```
On branch master
Untracked: data/, docs/
Modified (tracked): .gitignore, backend/config.py, backend/services/openai_service.py,
                    run.py, env.example.txt
```

- `.env` **не отслеживается** и **игнорируется**.
- Коммиты **не создавались**.

---

## Что сделать пользователю

1. Открыть локальный `.env` (уже создан с `AI_PROVIDER=openai`).
2. Вписать **`OPENAI_API_KEY`** (ключ не запрашивался и не выводился в отчёт).
3. Запуск: `.\.venv\Scripts\python.exe run.py`

Для ProxyAPI: сменить `AI_PROVIDER=proxyapi` и заполнить `PROXY_API_KEY`.

---

## Выявленные замечания

1. **README.md** преподавателя по-прежнему описывает только `OPENAI_API_KEY` без `AI_PROVIDER` — при желании актуализировать отдельной задачей (в этой задаче README не менялся по ограничению «минимальные изменения»).
2. До первого AI-запроса приложение может стартовать с пустым ключом; эндпоинты `/health` и `/` работают, `/analyze_*` вернут ошибку при инициализации клиента.

---

## Соблюдение ограничений

| Ограничение | Соблюдено |
|-------------|-----------|
| Минимальные правки кода | да |
| Промпты и эндпоинты не тронуты | да |
| `data/` не изменена | да |
| Без реальных ключей и API-запросов | да |
| Без коммитов и публикации | да |
| `.env` не перезаписывался, если бы существовал | файл отсутствовал — создан по шаблону задания |