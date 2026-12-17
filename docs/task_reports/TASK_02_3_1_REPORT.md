# TASK-02.3.1. Анализ подключения к AI API

**Статус — выполнено.** Изучены конфигурация, сервисы, точка входа и документация. Код **фактически** ориентирован на **ProxyAPI** (OpenAI-совместимый прокси), а не на прямой вызов `api.openai.com`. README преподавателя в части переменных окружения **устарел** относительно `config.py` и `env.example.txt`.

**Дата анализа — 17 декабря 2026 года, МСК.** Фактически затрачено около 12 минут, с 10:49 до 11:01 МСК.

---

## 1. Как устроено подключение (простыми словами)

Приложение общается с нейросетью через официальную Python-библиотеку `openai`, но не обязательно напрямую с OpenAI. В настройках зафиксирован адрес **ProxyAPI** — посредника с тем же форматом запросов, что у OpenAI. Ключ кладётся в переменную **`PROXY_API_KEY`**. Текст и картинки отправляются методом `chat.completions.create` в модели, имена которых берутся из переменных **`OPENAI_MODEL`** и **`OPENAI_VISION_MODEL`** (по умолчанию обе — `gpt-4o-mini`).

Клиент создаётся **один раз при загрузке модуля** `backend/services/openai_service.py`, до обработки любого HTTP-запроса. Поэтому при импорте `backend.main` уже требуется валидный ключ.

---

## 2. Ответы на ключевые вопросы

| Вопрос | Факт по коду / файлам |
|--------|------------------------|
| **Какой API-провайдер используется?** | **[ProxyAPI](https://proxyapi.ru/)** — `base_url` по умолчанию `https://api.proxyapi.ru/openai/v1` в `backend/config.py`, комментарии и `env.example.txt` ссылаются на ProxyAPI. |
| **Поддержка Proxy API?** | **Да, это основной сценарий.** Сервис явно назван и настроен под ProxyAPI (`openai_service.py`, заголовок файла и docstring). |
| **Модели для текста** | `settings.openai_model` → из `OPENAI_MODEL`, default **`gpt-4o-mini`** (`analyze_text`, fallback `analyze_parsed_content`). |
| **Модели для изображений** | `settings.openai_vision_model` → из `OPENAI_VISION_MODEL`, default **`gpt-4o-mini`** (`analyze_image`, `analyze_website_screenshot`). |
| **Что указать в `.env`?** | Обязательно: **`PROXY_API_KEY`**. Опционально: **`OPENAI_MODEL`**, **`OPENAI_VISION_MODEL`**. В `env.example.txt` также **`API_HOST`**, **`API_PORT`** — в `config.py` для хоста/порта объявлены поля `api_host` / `api_port` (pydantic-settings может подхватить `API_HOST` / `API_PORT` из окружения). **`proxy_api_base_url` в `.env` не читается** — значение зашито в коде. |
| **Смена моделей без правки кода?** | **Да** — через `OPENAI_MODEL` и `OPENAI_VISION_MODEL` в `.env`. |
| **Настройка `base_url` через окружение?** | **Нет** — строка `https://api.proxyapi.ru/openai/v1` задана в `Settings.proxy_api_base_url` без `os.getenv` / поля из `.env`. |
| **Когда создаётся API-клиент?** | При импорте `openai_service`: в конце файла `openai_service = OpenAIService()`, в `__init__` вызывается `OpenAI(api_key=..., base_url=...)`. |
| **Почему `backend.main` не импортируется без ключа?** | `main.py` делает `from backend.services.openai_service import openai_service` → сразу выполняется `OpenAIService()` → SDK `openai` (v3.x) при пустом ключе выбрасывает ошибку про missing credentials (в т.ч. упоминание `OPENAI_API_KEY` в тексте SDK, хотя приложение передаёт `PROXY_API_KEY`). |

---

## 3. Цепочка загрузки модулей

```
backend/main.py
  → import openai_service из backend/services/openai_service.py
      → import settings из backend/config.py (load_dotenv(), Settings())
      → openai_service = OpenAIService()
          → OpenAI(api_key=settings.proxy_api_key, base_url=settings.proxy_api_base_url)
```

`run.py` при старте вызывает `uvicorn.run("backend.main:app", ...)`, что снова импортирует `backend.main` и запускает ту же цепочку.

---

## 4. Где вызывается AI

| Эндпоинт | Сервис | Метод API |
|----------|--------|-----------|
| `POST /analyze_text` | `openai_service.analyze_text` | текстовая модель, `chat.completions.create` |
| `POST /analyze_image` | `openai_service.analyze_image` | vision-модель, `image_url` + base64 |
| `POST /parse_demo` | парсер + `analyze_website_screenshot` или `analyze_parsed_content` | скриншот через Selenium → vision; без скриншота — текстовая модель |
| `GET /history`, `DELETE /history` | `history_service` | **без AI** |
| `GET /health`, `GET /` | — | **без AI** |

Парсинг сайта в актуальном коде — **Selenium + скриншот** (`parser_service.py`), а не только BeautifulSoup/httpx, как кратко указано в README.

---

## 5. Сверка эндпоинтов

### Фактический код (`backend/main.py`)

| Метод | Путь |
|-------|------|
| GET | `/` |
| POST | `/analyze_text` |
| POST | `/analyze_image` |
| POST | `/parse_demo` |
| GET | `/history` |
| DELETE | `/history` |
| GET | `/health` |
| — | `/docs`, `/redoc` (FastAPI) |
| — | `/static` → каталог `frontend/` |

### `docs.md`

Таблица эндпоинтов **совпадает** с кодом (включая `DELETE /history` и `/health`).

### `README.md`

Описаны те же пользовательские функции: `/analyze_text`, `/analyze_image`, `/parse_demo`, `/history`. **Не упомянуты** `DELETE /history` и `/health` — расхождение только в полноте списка.

### Домашнее задание PEm08 (Insurance Market Analyzer)

Требуется мультимодальный конкурентный анализ (текст, изображения, материалы сайтов, история запросов). Набор эндпоинтов **подходит**: текст и изображения — прямо; страховые сайты/скриншоты из `data/` — через `/analyze_text`, `/analyze_image` и при необходимости `/parse_demo` для живых URL.

---

## 6. Расхождения документации и кода

| Тема | README.md | `env.example.txt` / `docs.md` / код |
|------|-----------|-------------------------------------|
| Имя ключа API | `OPENAI_API_KEY` | **`PROXY_API_KEY`** в `config.py` и примерах |
| Провайдер | «OpenAI API ключ» | **ProxyAPI** + OpenAI SDK |
| Парсинг | BeautifulSoup4, httpx | **Selenium**, скриншот, vision-анализ |
| `.env` в Git | «создайте `.env`» | `docs.md` советует добавить `.env` в `.gitignore`, но **в репозитории этого нет** (см. ниже) |

---

## 7. Файл `.env` и Git

Проверка:

```powershell
git check-ignore -v .env
```

**Результат:** правило не сработало (файл **не** игнорируется).

В `.gitignore` преподавателя есть `.venv/`, но **нет строки `.env`**. При создании `.env` на следующем шаге есть риск случайно закоммитить секреты, если выполнить `git add .` без осторожности. Рекомендация на будущее (вне ограничений текущей задачи — без правки кода): добавить `.env` в `.gitignore` **после согласования**.

---

## 8. Команда запуска (по факту кода)

Рабочая директория — **корень проекта** (где лежат `backend/`, `frontend/`, `run.py`).

**Предпочтительно** (есть подсказки по ключу и моделям в консоли):

```powershell
.\.venv\Scripts\python.exe run.py
```

Эквиваленты из кода:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

или (блок `if __name__` в `backend/main.py`):

```powershell
.\.venv\Scripts\python.exe -m backend.main
```

Параметры хоста/порта по умолчанию: `settings.api_host` = `0.0.0.0`, `settings.api_port` = `8000`. UI: http://localhost:8000/

**Важно:** любой способ, загружающий `backend.main:app`, потребует **`PROXY_API_KEY`** в окружении или `.env` до успешного старта.

---

## 9. Варианты подключения с минимальными изменениями

### Вариант A — ProxyAPI (как задумано автором, **0 изменений кода**)

1. Создать `.env` по образцу `env.example.txt` (на этапе настройки, не в рамках этого анализа).
2. Указать `PROXY_API_KEY=...`.
3. При необходимости сменить модели: `OPENAI_MODEL`, `OPENAI_VISION_MODEL`.

Плюсы: совпадает с `config.py` и `openai_service.py`. Минусы: нужен аккаунт ProxyAPI; `base_url` не переключается без правки кода.

### Вариант B — прямой OpenAI API (**минимальная правка `config.py`**, после согласования)

Сейчас без изменений **прямой OpenAI невозможен**: `base_url` всегда ProxyAPI.

Минимально достаточно:

1. Читать `proxy_api_base_url` из переменной, например `PROXY_API_BASE_URL`, default `https://api.proxyapi.ru/openai/v1`, а для OpenAI — `https://api.openai.com/v1`.
2. Опционально: подставлять ключ из `OPENAI_API_KEY`, если `PROXY_API_KEY` пуст (удобно для README).

Остальной код (`OpenAI`, `chat.completions.create`) **менять не нужно** — API совместимо.

### Вариант C — оба провайдера через `.env` (**чуть больше правок**, всё ещё локально)

Тот же `PROXY_API_BASE_URL` + один ключ в `PROXY_API_KEY` или `OPENAI_API_KEY`. Переключение только сменой переменных в `.env`, без смены моделей в коде.

### Дополнительно (не про провайдера, но про запуск без ключа)

Чтобы импорт `backend.main` не падал до настройки `.env`, потребовалась бы **отложенная** инициализация `OpenAIService` (создавать клиент при первом запросе, а не при import). Это уже изменение архитектуры `openai_service.py`, не обязательно для ProxyAPI/OpenAI выбора.

---

## 10. Изученные файлы (кратко)

| Файл | Роль для AI API |
|------|------------------|
| `backend/config.py` | `load_dotenv`, `Settings`: ключ, base URL, модели |
| `backend/services/openai_service.py` | клиент OpenAI SDK, промпты, вызовы моделей |
| `backend/services/parser_service.py` | Selenium; не вызывает API напрямую |
| `backend/services/history_service.py` | локальный `history.json` |
| `backend/main.py` | HTTP-маршруты, импорт `openai_service` |
| `env.example.txt` | шаблон `PROXY_API_KEY`, модели, host/port |
| `run.py` | запуск uvicorn с reload |
| `README.md` | устаревший `OPENAI_API_KEY`, команда uvicorn |
| `docs.md` | актуальные эндпоинты и `PROXY_API_KEY` |
| `.gitignore` | **нет** `.env` |

---

## 11. Ограничения задачи (соблюдены)

- Исходный код не изменялся.
- `.env` не создавался и не заполнялся.
- Запросы к моделям не выполнялись.
- Зависимости не устанавливались.
- Коммиты не создавались.