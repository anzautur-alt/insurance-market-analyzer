# TASK-04. Автоматический сбор данных (Selenium + /parse_demo)

**Статус — выполнено с ограничениями.** Selenium и конфигурация трёх конкурентов работают; сухой парсинг и сквозной `parse_demo` для РЕСО успешны. АльфаСтрахование в headless Chrome возвращает **HTTP 403** (защита от ботов).

**Дата — 17 декабря 2026, МСК.** Затрачено около **45 минут**.

---

## 1. URL конкурентов (TASK-01)

| Компания | Страхование квартиры | Загородный дом |
|----------|----------------------|----------------|
| **РЕСО-Гарантия** | https://reso.ru/individual/property/flat/ | https://reso.ru/individual/property/reso-dom/ |
| **Ингосстрах** | https://www.ingos.ru/property/flat | https://www.ingos.ru/property/house |
| **АльфаСтрахование** | https://www.alfastrah.ru/individuals/housing/flat/ | https://www.alfastrah.ru/individuals/housing/house/ |

API: `GET http://127.0.0.1:8000/competitor_sites` → JSON `flat` / `house`.

---

## 2. Изменённые файлы

| Файл | Назначение |
|------|------------|
| `backend/competitor_sites.py` | Конфигурация трёх страховщиков, URL, ожидания, селекторы cookie |
| `backend/services/parser_service.py` | Привязка к конфигу: ожидание, overlay, прокрутка (Ингосстрах) |
| `backend/main.py` | `prompts_version` в `/health`, эндпоинт `/competitor_sites` |
| `scripts/task04_dry_parse.py` | Парсинг трёх URL без модели |
| `README.md`, `docs.md` | Запуск Selenium, URL, dry-run |

Промпты и `.env` **не изменялись**.

---

## 3. Selenium / WebDriver

| Проверка | Результат |
|----------|-----------|
| Chrome headless | Запуск через `webdriver-manager` |
| Совместимость | Успешные прогоны на Windows, Chrome + драйвер подобран автоматически |
| Таймаут | `parser_timeout` = 10 с (config) |

---

## 4. Результаты парсинга (без модели)

Команда:

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe scripts\task04_dry_parse.py
```

Отчёт: [dry_parse_report.json](../results/task04_parse/dry_parse_report.json), лог: [dry_parse_console.log](../results/task04_parse/dry_parse_console.log).

| Сайт | Title / H1 | Скриншот | Примечание |
|------|------------|----------|------------|
| **РЕСО** | Страхование квартиры… / «Страхование квартир» | [reso_flat.png](../results/task04_parse/reso_flat.png) ~660 KB | Контент продукта |
| **Ингосстрах** | Страховка квартиры… / «Страхование квартиры в Ингосстрахе» | [ingosstrakh_flat.png](../results/task04_parse/ingosstrakh_flat.png) ~227 KB | Контент продукта |
| **АльфаСтрахование** | **HTTP 403** | [alfastrah_flat.png](../results/task04_parse/alfastrah_flat.png) ~22 KB | Страница отказа WAF; CAPTCHA не обходилась |

---

## 5. Сквозной тест с моделью

| Параметр | Значение |
|----------|----------|
| Endpoint | `POST /parse_demo` |
| URL | https://reso.ru/individual/property/flat/ |
| Реальных вызовов модели (TASK-04) | **1** |
| Ответ | [TASK_04_parse_demo_reso.json](../results/TASK_04_parse_demo_reso.json) |
| `success` | `true` |
| Схема v1.1 | `ImageInsuranceAnalysis`-подобная структура в `data.analysis` (vision по скриншоту) |
| История | Запись `parse` добавлена (см. ниже) |

Замечание по качеству ответа (некритично): в `general_conditions.covered_risks` указан «Терроризм», БПЛА — в `additional_options` как `optional`; тарифная таблица на скриншоте не извлечена в `tariffs` (ограничение макета/vision, не парсера).

---

## 6. Веб-интерфейс «Парсинг сайта» (mock)

Проверено в браузере на `http://127.0.0.1:8000/`: подмена `fetch` для `/parse_demo`, отображаются блоки URL/title/H1, **«Общие условия»**, **«Тарифы»**, критерии — **без** дополнительного вызова модели.

---

## 7. История

| Этап | Записей | SHA (кратко) |
|------|---------|----------------|
| До TASK-03.8 | 8 | `D53AB443…` (бэкап) |
| После TASK-03.8 | 10 | +2 (`text`, `image`) |
| После TASK-04 `parse_demo` | 10 | лимит `max_history_items=10` |

- Из **8** исходных id сохранено **7** в текущем файле; **1** вытеснена при заполнении лимита (`8b3cc5cc-e9db-492f-9416-2b98c3f6a7d6`).
- Добавлены id контрольных прогонов v1.1 и `parse` (RESO).

Текущее состояние: **10** записей, SHA `Get-FileHash history.json` на момент отчёта — см. вывод тестовой сессии.

---

## 8. Реальные API-вызовы (весь TASK-03.8 + TASK-04)

| № | Вызов | Задача |
|---|--------|--------|
| 1 | `POST /analyze_text` | TASK-03.8 |
| 2 | `POST /analyze_image` | TASK-03.8 |
| 3 | `POST /parse_demo` (RESO) | TASK-04 |

**Итого: 3** (в пределах лимита 2+1). Повторных попыток и fallback-текста после неудачного скриншота не выполнялось.

---

## 9. Автотесты

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe -m unittest tests.test_task_03_4 tests.test_task_03_4_1_history tests.test_task_03_5_4_1_show_error tests.test_task_03_7 -q
```

**32/32 OK** (рабочий `history.json` не меняется благодаря `tests/history_guard.py`).

---

## 10. Ограничения

1. **АльфаСтрахование** — HTTP 403 для automated Chrome; только фиксация, без обхода WAF/CAPTCHA.
2. **Ингосстрах** — контент доступен; качество скриншота зависит от cookie/скролла.
3. **Качество vision** на живом сайте РЕСО не заменяет контрольный макет PNG (TASK-03.8); классификация рисков остаётся зоной промпта v1.1.
4. **EXE / GitHub** — по заданию не выполнялись.