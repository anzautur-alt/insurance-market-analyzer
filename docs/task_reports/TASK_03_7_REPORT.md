# TASK-03.6–03.7. Доработка AI Insurance Market Analyzer до v1.1

**Статус — выполнено.** Промпты, схемы, веб- и desktop-UI обновлены под `general_conditions` и уточнённые правила классификации/аналитики/оценок. Реальных запросов к OpenAI/ProxyAPI **не было**.

**Дата — 17 декабря 2026, МСК.** Затрачено около **50 минут** (включая доработку с прерванной сессии и регрессию).

**Опора:** [TASK_03_5_5_REPORT.md](TASK_03_5_5_REPORT.md), схемы и критерии DEF-01…09.

---

## 1. Краткий вывод

| Область | Итог v1.1 |
|---------|-----------|
| **JSON / Pydantic** | `ProductDetails.general_conditions` + `tariffs`; тип полей как у тарифа без `tariff_name` |
| **Промпты** | Версия **1.1**; копии v1.0 в `prompts/baseline/`; правила GC, классификации, аналитики, шкалы 0/1/2/null |
| **Веб-UI** | Блок «Общие условия», таблица тарифов с колонкой «Ограничения» (уже внедрено в сессии) |
| **Desktop** | Отображение `general_conditions` и тарифов в `show_results` |
| **Тесты** | **32/32** OK; mock `/parse_demo` с GC; Node-проверка `renderText` |
| **История** | **8** записей, SHA **не изменился** |

---

## 2. Изменённые файлы

| Файл | Изменение |
|------|-----------|
| `backend/models/insurance_schemas.py` | `GeneralConditions`, `ProductDetails.general_conditions` |
| `backend/prompts/loader.py` | `PROMPTS_VERSION = "1.1"` |
| `prompts/PROMPTS_VERSION.txt` | 1.1 для text/image |
| `prompts/text_analysis_system.txt` | Полное тело v1.1: GC, классификация, аналитика, оценки, JSON-шаблон |
| `prompts/image_analysis_system.txt` | Аналогично + блок аналитики по макету; пример RESO (БПЛА, терроризм, Домовой-Сервис → optional) |
| `prompts/baseline/text_analysis_system_v1.0.txt` | Копия v1.0 |
| `prompts/baseline/image_analysis_system_v1.0.txt` | Копия v1.0 |
| `frontend/render_insurance.js` | `renderGeneralConditions`, колонка ограничений (сессия) |
| `desktop/main.py` | `_product_details_blocks`, вывод до блоков сильных/слабых сторон |
| `tests/test_task_03_4.py` | `general_conditions`, тест без тарифов |
| `tests/test_task_03_7.py` | **Новый:** промпты v1.1, схема, RESO-mock optional, parse_demo mock, фикстуры |
| `tests/render_insurance_node_harness.js` | **Новый:** рендер GC без браузера |
| `docs/task_reports/fixtures/TASK_03_5_4_ui_fixtures.json` | `general_conditions` в image/text фикстурах |
| `docs/task_reports/fixtures/browser_image_text_checks.js` | Согласование с фикстурами |
| `docs/task_reports/fixtures/_browser_eval_payload.json` | `general_conditions: null` в image |
| `docs/task_reports/TASK_03_7_REPORT.md` | Этот отчёт |

**Без изменений (по заданию):** `.env`, `data/`, рабочий `history.json`, API-маршруты, логика пересчёта баллов в Python.

---

## 3. Содержание доработок по пунктам задания

### 3.1. JSON-схема и промпты

- `general_conditions`: `annual_premium`, `coverage`, `covered_risks`, `additional_options`, `limitations`, `deductible`.
- Нет тарифов → заполнить GC при наличии общих условий, `tariffs: []`.
- Нет общих условий → `general_conditions: null`.
- Запрет фиктивных тарифов и лишнего дублирования — в промптах и валидаторе Pydantic.

### 3.2. Классификация рисков

Прописано в обоих системных промптах: `covered_risks` / `additional_options` (optional, included, excluded, unknown) / `limitations`; отсутствие информации ≠ исключение; сноски; без выдуманных цен опций. В image-промпте — ориентир для макета РЕСО.

### 3.3. Полнота аналитики

Текст: аудитория (гипотеза), `marketing_insights`, `missing_information`, разграничение материала и продукта. Изображение: `marketing_insights`, `visual_style_analysis`, `missing_information`, клиентский путь по видимому.

### 3.4. Оценки

Шкала 0 / 1 / 2 / `null` уточнена; оценка **только по представленному материалу**; без выводов о сайте/конверсии/качестве продукта без оснований. Пересчёт итогов в `backend` — без изменений.

---

## 4. Тестирование

### 4.1. Автотесты

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe -m unittest tests.test_task_03_4 tests.test_task_03_4_1_history tests.test_task_03_5_4_1_show_error tests.test_task_03_7 -v
```

| Набор | Тестов | Результат |
|-------|--------|-----------|
| `test_task_03_4` | 20 | OK (в т.ч. GC без тарифов) |
| `test_task_03_4_1_history` | 2 | OK |
| `test_task_03_5_4_1_show_error` | 1 | OK |
| `test_task_03_7` | 9 | OK (промпты, схема, RESO optional mock, Node render, `/parse_demo` mock) |
| **Итого** | **32** | **OK** |

### 4.2. Браузер (без модели)

На `http://127.0.0.1:8000/`: через `InsuranceUI.renderText` с синтетическим JSON (только `general_conditions`, `tariffs: []`) проверено:

- заголовок «Общие условия»;
- отображение премии `3800 ₽`;
- отсутствие секции «Тарифы».

Полный прогон UI-01…12 на обновлённых фикстурах в этом отчёте не дублировался; регрессия XSS и таблиц тарифов покрыта прежними проверками TASK-03.5.4 + Node-harness для GC.

### 4.3. `history.json`

| Показатель | До тестов | После тестов |
|------------|-----------|--------------|
| **SHA-256** | `D53AB443C44EE92531F4AE9F408F6B788D536747EB1FC5A23B2E1ADE97029C99` | **совпадает** |
| **Записей** | **8** | **8** |

Файл: корень проекта `history.json` (изоляция через `tests/history_guard.py`).

---

## 5. Ограничения и следующие шаги (вне задачи)

| Ограничение | Комментарий |
|-------------|-------------|
| Качество модели на `Reso kvartira.png` | Промпт задаёт optional для БПЛА/терроризма/Домовой-Сервис; **фактическое** поведение gpt-4o-mini нужно подтвердить отдельным ручным прогоном |
| DEF-01…09 | Закрытие зависит от модели после v1.1, не только от кода |
| Selenium / EXE | По заданию не выполнялись |
| Git commit | Не создавался |

---

## 6. Команда проверки версии промптов

```powershell
Get-Content prompts\PROMPTS_VERSION.txt
.\.venv\Scripts\python.exe -c "from backend.prompts.loader import PROMPTS_VERSION; print(PROMPTS_VERSION)"
```

Ожидается: **1.1**.