# TASK-05. Desktop EXE и подготовка к GitHub

**Статус — выполнено.** Собран `competitionmonitor.exe`, обновлены README и `.gitignore`, проведён smoke-тест desktop на mock API без вызовов модели. Репозиторий **не публиковался** (нет согласования).

**Дата — 17 декабря 2026, МСК.** Затрачено около **55 минут**.

---

## 1. Изменённые файлы

| Файл | Изменение |
|------|-----------|
| `desktop/main.py` | Название **AI Insurance Market Analyzer** |
| `desktop/api_client.py` | `DESKTOP_API_BASE_URL` для тестов/кастомного API |
| `desktop/build.py` | Сборка через `competitionmonitor.spec`, имя `competitionmonitor` |
| `desktop/competitionmonitor.spec` | **Новый** PyInstaller spec |
| `desktop/README.md` | Имя EXE |
| `README.md` | Полное описание проекта PEm08 |
| `.gitignore` | `history.json`, `data/`, отчёты с результатами, `desktop/dist/` |
| `requirements.txt` | Комментарий про desktop-зависимости |
| `scripts/task05_mock_backend.py` | Mock API для smoke |
| `scripts/task05_desktop_smoke.py` | Smoke + скриншоты |

Промпты v1.1 и JSON-схемы **не менялись**.

---

## 2. Зависимости (venv `.venv`, Python **3.14.5**)

Установлено из `desktop/requirements.txt`:

| Пакет | Версия |
|-------|--------|
| PyQt6 | 6.12.1 |
| pyinstaller | 6.22.3 |
| requests | 2.34.2 |

Backend-зависимости — по корневому `requirements.txt` (без изменений набора).

---

## 3. Сборка EXE

| Параметр | Значение |
|----------|----------|
| Команда | `cd desktop` → `..\.venv\Scripts\python.exe build.py` |
| Путь | `desktop/dist/competitionmonitor.exe` |
| Размер | **~37.0 MB** (38 847 397 байт) |
| Режим | onefile, windowed, без `.env` |
| Промпты v1.1 | На **backend** (`prompts/`), в EXE **не** bundled (клиент только HTTP) |

---

## 4. Smoke-тест desktop (без модели)

| Шаг | Результат |
|-----|-----------|
| Mock backend `:8010` | OK |
| `python scripts/task05_desktop_smoke.py` | OK (`sections_ok: true`) |
| Отображение `general_conditions` (текст) | Скриншот ниже |
| Тарифы (изображение mock) | Скриншот ниже |
| История через mock `GET /history` | Загрузка списка OK |
| Запуск `competitionmonitor.exe` | Окно открывается; статус «Сервер недоступен» без backend — ожидаемо |

**Скриншоты:**

| Файл | Содержание |
|------|------------|
| [TASK_05_desktop_text_results.png](screenshots/TASK_05_desktop_text_results.png) | Общие условия (mock текст) |
| [TASK_05_desktop_image_tariffs.png](screenshots/TASK_05_desktop_image_tariffs.png) | Тарифы (mock image) |
| [TASK_05_competitionmonitor_main.webp](screenshots/TASK_05_competitionmonitor_main.webp) | Главное окно EXE |

Отчёт smoke: `docs/task_reports/results/TASK_05_desktop_smoke.json`.

**Запуск для пользователя:** `python run.py` → `competitionmonitor.exe` (или `DESKTOP_API_BASE_URL` при mock-тесте).

---

## 5. `history.json`

| | Значение |
|---|----------|
| До / после TASK-05 | **10** записей |
| SHA-256 | `268F38F1CD5E111569808F45694FE3BFF8BDA965B669D9B99831B24E22FE61D9` (**без изменений**) |

---

## 6. Безопасность публикации

| Проверка | Результат |
|----------|-----------|
| `.env` в Git | Не отслеживается (в `.gitignore`) |
| Поиск ключей в tracked-шаблонах | Только плейсхолдеры в `env.example.txt` |
| `history.json` | Добавлен в `.gitignore` (локально сохранён) |
| `data/` | В `.gitignore` (материалы конкурентов) |
| `desktop/dist/`, `build/` | В `.gitignore` |
| EXE | Без вшитых секретов |

Исторический коммит Git (`14e826d Initial commit`) — upstream преподавателя; секретов в индексе при проверке grep не найдено.

---

## 7. Лицензия исходного проекта

- Upstream: https://github.com/Toxap/pem08  
- В README преподавателя указана **MIT**; отдельного файла **`LICENSE` в проекте нет** (зафиксировано в TASK-02.1).  
- **Самостоятельную лицензию на адаптацию не создавали.** Публикация на GitHub — только после уточнения прав на учебные материалы и условий upstream.

---

## 8. Список файлов для будущего коммита (без исключённых `.gitignore`)

Рекомендуется включить:

- `backend/` (код, `competitor_sites.py`, `insurance_schemas.py`, `prompts/loader.py`, …)
- `frontend/` (`app.js`, `render_insurance.js`, …)
- `desktop/` (исходники, `competitionmonitor.spec`, `build.py`; **без** `dist/`, `build/`)
- `prompts/` v1.1 + `prompts/baseline/`
- `tests/`, `scripts/` (кроме секретов)
- `docs/task_reports/*.md`, `docs/task_reports/screenshots/TASK_05_*`, фикстуры **без** персональных данных
- `README.md`, `docs.md`, `requirements.txt`, `env.example.txt`, `run.py`, `.gitignore`

**Не включать:** `.env`, `.venv/`, `history.json`, `data/`, `docs/task_reports/results/`, `docs/task_reports/backups/`, `desktop/dist/*.exe`, `__pycache__/`.

---

## 9. Регрессия автотестов

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe -m unittest tests.test_task_03_4 tests.test_task_03_4_1_history tests.test_task_03_5_4_1_show_error tests.test_task_03_7 -q
```

**32/32 OK** (рабочая история изолирована в тестах).