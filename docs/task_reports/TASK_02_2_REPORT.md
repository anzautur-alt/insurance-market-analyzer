# TASK-02.2. Виртуальное окружение и зависимости

**Статус — выполнено.** Изолированное окружение `.venv` создано на Python 3.14.5. Зависимости из оригинального `requirements.txt` установлены только внутрь окружения. `pip check` ошибок не показал. Импорты библиотек и модулей `backend.config` / `backend.models.schemas` прошли успешно.

**Дата выполнения — 17 декабря 2026 года, МСК.** Фактически затрачено около 3 минут, с 10:31 до 10:34 МСК.

## Что сделано простыми словами

1. Убедились, что Git в порядке и файл зависимостей на месте.
2. Проверили, что папка `.venv` не попадёт в Git (она в `.gitignore`).
3. Создали (подтвердили) виртуальное окружение — отдельную «песочницу» для Python и библиотек проекта.
4. Установили пакеты из `requirements.txt` **только** в эту песочницу, не в систему.
5. Проверили совместимость (`pip check`) и импорт ключевых модулей.

## Исходное состояние Git

```
On branch master
Your branch is up to date with 'upstream/master'.

Untracked files:
  data/
  docs/
```

- Файл `requirements.txt` в корне: **есть** (14 строк зависимостей, не изменялся).
- Коммиты не создавались.

## Исключение `.venv/` из Git

В `.gitignore` преподавателя (строка 6) указано `.venv/`.

```
git check-ignore -v .venv
```

```
.gitignore:6:.venv/	.venv
```

После установки зависимостей `git status` по-прежнему показывает только неотслеживаемые `data/` и `docs/` — папка `.venv` Git **не видит**.

## Выполненные команды

Рабочая папка: `PEm08_Insurance_Market_Analyzer`.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip list
.\.venv\Scripts\python.exe -m pip freeze
```

Проверка импортов (сокращённо):

```powershell
.\.venv\Scripts\python.exe -c "import fastapi, uvicorn, openai, httpx, bs4, lxml, pydantic, pydantic_settings, dotenv, aiofiles, PIL, selenium, webdriver_manager; import backend.config; import backend.models.schemas"
```

## Версии Python и pip в `.venv`

| Компонент | Версия |
|---|---|
| Python | **3.14.5** |
| pip | **26.1.1** (в окружении; доступно обновление до 26.3.1 — не применялось) |

Системная команда `python` в PATH по-прежнему отсутствует; для проекта используется `.\.venv\Scripts\python.exe` или активация `.venv\Scripts\Activate.ps1`.

## Зависимости из `requirements.txt` — фактические версии

| Требование в файле | Установленный пакет | Версия |
|---|---|---|
| fastapi>=0.104.0 | fastapi | 0.168.1 |
| uvicorn>=0.24.0 | uvicorn | 0.58.0 |
| openai>=1.6.0 | openai | 3.72.0 |
| httpx>=0.25.0 | httpx | 0.29.0 |
| python-multipart>=0.0.6 | python-multipart | 0.0.34 |
| beautifulsoup4>=4.12.0 | beautifulsoup4 | 4.15.0 |
| lxml>=5.0.0 | lxml | 6.2.1 |
| pydantic>=2.5.0 | pydantic | 2.14.4 |
| pydantic-settings>=2.1.0 | pydantic-settings | 2.16.4 |
| python-dotenv>=1.0.0 | python-dotenv | 1.2.4 |
| aiofiles>=23.2.0 | aiofiles | 25.1.0 |
| Pillow>=10.0.0 | pillow | 13.0.0 |
| selenium>=4.15.0 | selenium | 4.55.0 |
| webdriver-manager>=4.0.0 | webdriver-manager | 4.1.2 |

Полный список с транзитивными зависимостями — в выводе `pip freeze` (47 строк, см. ниже).

### `pip check`

```
No broken requirements found.
```

### `pip freeze` (все установленные пакеты)

```
aiofiles==25.1.0
annotated-doc==0.0.7
annotated-types==0.8.0
anyio==4.16.0
attrs==26.1.0
beautifulsoup4==4.15.0
certifi==2026.11.20
cffi==2.1.1
charset-normalizer==3.5.3
click==8.5.1
fastapi==0.168.1
h11==0.16.0
httpcore==1.0.9
httpcore2==2.18.1
httpx==0.29.0
httpx2==2.18.1
idna==3.22
jiter==0.20.1
lxml==6.2.1
openai==3.72.0
opentelemetry-api==1.46.1
outcome==1.3.0.post0
packaging==26.4
pillow==13.0.0
pycparser==3.12
pydantic==2.14.4
pydantic-settings==2.16.4
pydantic_core==2.50.5
PySocks==1.7.1
python-dotenv==1.2.4
python-multipart==0.0.34
requests==2.34.2
selenium==4.55.0
sniffio==1.3.1
sortedcontainers==2.4.0
soupsieve==4.1.5
starlette==1.10.0
trio==0.35.0
trio-websocket==0.12.2
truststore==0.10.5
typing-inspection==0.4.5
typing_extensions==4.16.0
urllib3==2.8.1
uvicorn==0.58.0
webdriver-manager==4.1.2
websocket-client==1.9.2
wsproto==1.3.2
```

## Проверка импортов

| Модуль | Результат |
|---|---|
| fastapi, uvicorn, openai, httpx | OK |
| multipart (python-multipart) | OK |
| bs4, lxml, pydantic, pydantic_settings | OK |
| dotenv, aiofiles, PIL, selenium, webdriver_manager | OK |
| backend.config | OK |
| backend.models.schemas | OK |
| backend.main | **не импортировался намеренно** |

При импорте `backend.main` без API-ключа приложение сразу создаёт клиент OpenAI и падает с сообщением о недостающих credentials. Это ожидаемо при отсутствии `.env` / ключей, а не ошибка совместимости Python 3.14. Сервер на данном этапе **не запускался**.

## Python 3.14 — совместимость

Критических ошибок установки или `pip check` **нет**. Все пакеты из `requirements.txt` установились с готовыми колёсами (wheels) для **cp314** там, где это требовалось (например, `pydantic_core`, `lxml`, `cffi`, `jiter`).

### Замечания (не блокируют задачу)

1. При установке pip мог выводить предупреждения `Cache entry deserialization failed` — связано с локальным кэшем pip, на результат установки не повлияло.
2. Пакет `openai` тянет зависимость `httpx2` параллельно с явным `httpx` из `requirements.txt`; `pip check` конфликт не зафиксировал.
3. README преподавателя указывает Python 3.9+; фактически используется **3.14.5**. На текущем наборе зависимостей всё установилось; при сбоях на других машинах альтернатива — отдельная установка Python 3.12/3.13 **после согласования** (глобально ничего не менялось).

## Состояние Git после установки

Без изменений относительно начала задачи: отслеживается только код преподавателя; `data/`, `docs/` — untracked; `.venv/` игнорируется.

## Соблюдение ограничений

| Ограничение | Соблюдено |
|---|---|
| Без глобальной установки пакетов | да |
| Без смены версии Python | да (3.14.5) |
| `requirements.txt` не изменён | да |
| Код преподавателя и `data/` не изменены | да |
| Без коммитов и API-ключей | да |
| Приложение не запускалось | да |