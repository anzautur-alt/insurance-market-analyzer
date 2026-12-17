# TASK-03.4. Интеграция системных промптов и JSON-схем

**Статус — выполнено.** Промпты v1.0 вынесены в `prompts/`, ответы валидируются Pydantic, итоговые оценки пересчитываются в Python. Обновлены API-сервис, веб- и desktop-интерфейс. **19 автотестов — OK.** Реальных запросов к OpenAI/ProxyAPI не было.

**Дата — 17 декабря 2026, МСК.** Ориентировочно **~45 минут** работы (11:10–11:55).

---

## Созданные и изменённые файлы

| Файл | Назначение |
|------|------------|
| `prompts/text_analysis_system.txt` | Системный промпт текста v1.0 (полный текст) |
| `prompts/image_analysis_system.txt` | Системный промпт изображений v1.0 |
| `prompts/PROMPTS_VERSION.txt` | Версии 1.0 |
| `prompts/baseline/text_analysis_system_v0_teacher.txt` | Baseline преподавателя |
| `prompts/baseline/image_analysis_system_v0_teacher.txt` | Baseline преподавателя |
| `prompts/baseline/parse_analysis_system_v0_teacher.txt` | Baseline парсинга сайта |
| `backend/prompts/loader.py` | Загрузка UTF-8, корень проекта / PyInstaller |
| `backend/models/insurance_schemas.py` | JSON-схемы v1.0 + пересчёт баллов |
| `backend/models/schemas.py` | Обёртки API, история, алиасы |
| `backend/openai_json_schema.py` | Strict JSON Schema для Structured Outputs |
| `backend/services/openai_service.py` | Промпты из файлов, structured output |
| `backend/services/score_calculator.py` | Re-export `sum_criterion_scores` |
| `backend/services/__init__.py` | Устранение циклического импорта |
| `backend/main.py` | Сводки истории через `analysis_response_summary` |
| `frontend/render_insurance.js` | Безопасный HTML, таблицы тарифов |
| `frontend/app.js`, `index.html`, `styles.css` | Подключение и стили |
| `desktop/main.py` | Отображение новых полей, null в оценках |
| `tests/test_task_03_4.py` | 18+ автотестов |
| `docs.md` | Описание схем и промптов |

---

## Архитектура промптов

1. Текстовые файлы в `prompts/` (не зависят от `cwd`).
2. `load_system_prompt()` → чтение для `analyze_text` / `analyze_image`.
3. Baseline в `prompts/baseline/` без изменений.
4. Для EXE: loader ищет `sys._MEIPASS/prompts` (подключение `datas` в PyInstaller — на этапе сборки).

**Версии:** text **1.0**, image **1.0** (`PROMPTS_VERSION.txt`).

---

## JSON-схемы (согласовано с промптами)

- Переиспользуемые: `CoverageItem`, `AdditionalOption`, `InsuranceTariff`, `ProductDetails`, `ScoredCriterion` (`score` + **`reason`**), группы критериев.
- Текст: `TextInsuranceAnalysis` — все поля из промпта, включая `target_audience`, `summary`.
- Изображение: `ImageInsuranceAnalysis` — три группы критериев, без `total_score` внутри групп.
- **Нет** полей `currency`, `purchase_channels`, `is_recommended`.
- `null` для неизвестных сумм; пустые `[]` для списков.

---

## Программный расчёт оценок

`sum_criterion_scores()`: сумма пяти значений `0|1|2`; при любом `null` → итог `null`; диапазон итога 0–10.

После `model_validate` в `TextInsuranceAnalysis` / `ImageInsuranceAnalysis` пересчитываются:

- `product_clarity_score`
- `visual_style_score`, `customer_journey_score` (изображение)

Значения, вернувшиеся от модели в этих полях, **игнорируются**.

---

## OpenAI Structured Outputs

- `response_format`: `json_schema` + `strict: true`
- Схема: `build_strict_json_schema()` — `additionalProperties: false`, все свойства в `required`, nullable через `anyOf` с `null`
- Ошибки: отказ модели, пустой ответ, JSON, `ValidationError` → `ValueError` → `success: false` в API
- **Без** повторных платных запросов на исправление

Провайдер `openai` / `proxyapi` и ленивая инициализация клиента **сохранены**.

---

## `/parse_demo`

- Selenium **не изменялся**
- Скриншот → `analyze_image` (промпт изображения + контекст URL)
- Только текст → `analyze_text`
- `ParsedContent.analysis`: текст или изображение; UI — `InsuranceUI.renderAuto`

---

## Интерфейс

- **Frontend:** экранирование через `textContent` / `escapeHtml`; таблицы тарифов; «не указано» для `null` сумм.
- **Desktop:** метаданные продукта, null → «н/д» для оценок, списки как раньше через `ResultBlock`.

---

## Автотесты (`python -m unittest tests.test_task_03_4`)

| # | Тест | Результат |
|---|------|-----------|
| 1 | Загрузка обоих промптов | PASS |
| 2 | Отсутствующий файл промпта | PASS |
| 3 | Валидация JSON текста | PASS |
| 4 | Валидация JSON изображения | PASS |
| 5 | Несколько тарифов | PASS |
| 6 | Неизвестные деньги (null) | PASS |
| 7 | Пустые массивы | PASS |
| 8 | Недопустимый status опции | PASS |
| 9 | Недопустимые критерии (bool, float, str) | PASS |
| 10 | Сумма при полных критериях | PASS |
| 11 | null при null-критерии | PASS |
| 12 | Пересчёт неверного итога модели | PASS |
| 13 | Некорректный JSON | PASS |
| 14 | Отсутствие обязательного поля | PASS |
| 15 | Эндпоинт `/analyze_text` (mock) | PASS |
| 16 | Формат истории (temp file) | PASS |
| 17 | Выбор API-провайдера | PASS |
| 18 | Запрещённые поля тарифа | PASS |
| + | Strict flags JSON Schema | PASS |

**Итого: 19 тестов, 0 падений.**

Команда: `.\.venv\Scripts\python.exe -m unittest tests.test_task_03_4 -v`

---

## История и ограничения

- Формат `history.json` **не менялся**; **8 записей** пользователя сохранены (после тестов файл восстановлен из Git, если был затронут окружением).
- `.env`, `data/`, коммиты — **без изменений**.

---

## Git (кратко)

Изменены отслеживаемые файлы backend/frontend/desktop/docs; новые каталоги `prompts/`, `tests/`, `backend/prompts/`, `insurance_schemas.py`. Коммиты не создавались.

---

## Ограничения / дальнейшие шаги

1. Первый реальный прогон с Structured Outputs на `gpt-4o-mini-2024-07-18` — вручную через Swagger.
2. Сборка EXE: добавить `prompts` в `datas` PyInstaller (задел в loader есть).
3. Baseline качества — сравнение с [TASK_02_4_REPORT.md](TASK_02_4_REPORT.md).