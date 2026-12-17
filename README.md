# AI Insurance Market Analyzer

Учебная адаптация MVP **«Мониторинг конкурентов»** ([исходный репозиторий преподавателя](https://github.com/Toxap/pem08)) для предметной области **страхования квартир и загородных домов**: мультимодальный анализ материалов конкурентов, структурированные отчёты JSON v1.1, веб- и desktop-клиенты.

> Проект выполнен в рамках курса PEm08. Это **не** коммерческий продукт и **не** отдельная лицензия: условия распространения наследуются от учебного шаблона (в upstream указана MIT в README, отдельный файл `LICENSE` отсутствует — см. ограничения публикации).

---

## Бизнес-задача

Помочь аналитику страхового рынка быстро разбирать **тексты, скриншоты и страницы сайтов** конкурентов: извлекать условия продуктов (в т.ч. тарифы и общие условия), оценивать понятность и подачу, фиксировать пробелы в материале — без выдумывания фактов, не указанных в источнике.

## Предметная область и конкуренты

| Страховщик | Продукты (квартира / дом) |
|------------|---------------------------|
| **РЕСО-Гарантия** | [Квартира](https://reso.ru/individual/property/flat/), [РЕСО-Дом](https://reso.ru/individual/property/reso-dom/) |
| **Ингосстрах** | [Квартира](https://www.ingos.ru/property/flat), [Дом](https://www.ingos.ru/property/house) |
| **АльфаСтрахование** | [Квартира](https://www.alfastrah.ru/individuals/housing/flat/), [АльфаДОМ](https://www.alfastrah.ru/individuals/housing/house/) |

URL также доступны через `GET /competitor_sites`.

---

## Возможности

- **Анализ текста** — `POST /analyze_text`, схема `TextInsuranceAnalysis`, промпт v1.1.
- **Анализ изображения** — `POST /analyze_image`, тарифы, `general_conditions`, критерии оформления и клиентского пути.
- **Парсинг сайта** — Selenium + `POST /parse_demo` (скриншот страницы и vision-анализ).
- **История** — до 10 последних запросов (`history.json` на стороне backend).
- **Веб-UI** — `http://localhost:8000/`.
- **Desktop** — PyQt6-клиент `competitionmonitor.exe` (требует запущенный backend).

---

## Архитектура

```
backend/          FastAPI, OpenAI Structured Outputs, Pydantic v1.1, Selenium-парсер
frontend/         Статический веб-интерфейс
desktop/          PyQt6 GUI → HTTP API backend
prompts/          Системные промпты v1.1 (+ baseline в prompts/baseline/)
```

**Стек:** Python 3.9+ (разработка на **3.14**), FastAPI, OpenAI API / ProxyAPI, Selenium, PyQt6, PyInstaller.

Промпты v1.1 обслуживаются **сервером**; в EXE они не встраиваются.

---

## Установка

```powershell
cd PEm08_Insurance_Market_Analyzer
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -r desktop/requirements.txt
```

## Настройка `.env`

Скопируйте `env.example.txt` → `.env` (файл **не** коммитить):

```env
AI_PROVIDER=openai
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o-mini
API_PORT=8000
```

---

## Запуск backend и веб-интерфейса

```powershell
$env:PYTHONPATH = (Get-Location).Path
python run.py
```

Откройте http://localhost:8000/ · Swagger: http://localhost:8000/docs

---

## Desktop-приложение

**Порядок запуска:**

1. Запустите backend (`python run.py`).
2. Запустите GUI:
   - из исходников: `cd desktop` → `python main.py`
   - или `desktop\dist\competitionmonitor.exe`

Опционально: `$env:DESKTOP_API_BASE_URL = "http://127.0.0.1:8000"` если API на другом хосте/порту.

---

## Сборка EXE

```powershell
cd desktop
..\.venv\Scripts\python.exe build.py
```

Результат: `desktop/dist/competitionmonitor.exe` (onefile, без консоли, без `.env` и ключей).

Очистка артефактов: `python build.py clean`.

---

## Результаты тестирования

| Этап | Итог |
|------|------|
| Автотесты backend/UI (mock) | 32/32 — см. `tests/` |
| Контроль v1.1 (реальная модель) | [TASK_03_8_REPORT.md](docs/task_reports/TASK_03_8_REPORT.md) |
| Selenium / parse_demo | [TASK_04_REPORT.md](docs/task_reports/TASK_04_REPORT.md) |
| Desktop smoke (mock API) | [TASK_05_REPORT.md](docs/task_reports/TASK_05_REPORT.md) |

---

## Известные ограничения

- Desktop **не встраивает** backend — нужны два процесса.
- Качество классификации рисков зависит от промптов v1.1 (известная проблема БПЛА/терроризм на макете РЕСО — см. TASK-03.8).
- Парсинг АльфаСтрахования может отдавать HTTP 403 в headless Chrome.
- Публикация на GitHub **без** `data/`, `history.json`, `.env`, артефактов `dist/` — см. `.gitignore`.
- Лицензия: в [репозитории преподавателя](https://github.com/Toxap/pem08) в README указана MIT, файла `LICENSE` нет; **самостоятельно лицензию на адаптацию не присваивали**.

---

## Документация API

Подробнее: [docs.md](docs.md).

---

## Исходный учебный репозиторий

https://github.com/Toxap/pem08