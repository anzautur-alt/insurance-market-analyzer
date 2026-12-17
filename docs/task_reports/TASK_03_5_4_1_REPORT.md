# TASK-03.5.4.1. Устранение DEF-UI-12-01

**Статус — выполнено.** Сообщения об ошибках API экранируются; регрессионный unit-тест добавлен. Повторные UI-01–UI-12 и **22** автотеста — **OK**. `history.json` не изменён.

**Дата — 17 декабря 2026, МСК.** Затрачено около **12 минут**.

---

## Причина дефекта

В `ui.showError` текст `message` подставлялся в шаблон через `` `<span>${message}</span>` ``, после чего HTML целиком попадал в `innerHTML`. Любая разметка или обработчики в строке ошибки (в т.ч. от прокси/сервера) могли **выполниться** в браузере (подтверждено в TASK-03.5.4: `window.__xss_err=1`).

Успешные ответы анализа уже проходили через `InsuranceUI.escapeHtml`; путь ошибки был исключением.

---

## Исправление

| Файл | Изменение |
|------|-----------|
| `frontend/app.js` | В `showError`: `` `${InsuranceUI.escapeHtml(message)}` `` вместо `` `${message}` ``. Разметка блока (`.error-message`, SVG) без изменений. |
| `tests/test_task_03_5_4_1_show_error.py` | Регрессия: в теле `showError` обязателен `InsuranceUI.escapeHtml(message)`, запрещён `<span>${message}</span>`. |

Дополнительно для повторной проверки UI-12: `docs/task_reports/fixtures/browser_ui12_check.js` (вспомогательный, не в runtime приложения).

**Способ:** тот же `escapeHtml`, что и для полей анализа (`textContent` → безопасная строка для HTML).

---

## Повторное тестирование

### Автотесты (22)

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe -m unittest tests.test_task_03_4 tests.test_task_03_4_1_history tests.test_task_03_5_4_1_show_error -v
```

**Результат: 22/22 OK** (19 + 2 + 1 регрессия DEF-UI-12-01).

### UI-01 … UI-12 (браузер, синтетические JSON + mock `fetch`)

Методика как в [TASK_03_5_4_REPORT.md](TASK_03_5_4_REPORT.md): фикстуры `TASK_03_5_4_ui_fixtures.json`, `browser_image_text_checks.js`, для UI-12 — `browser_ui12_check.js` после перезагрузки страницы.

| ID | Статус |
|----|--------|
| UI-01 … UI-11 | **PASS** (метрики без изменений относительно TASK-03.5.4) |
| UI-12 | **PASS** — `hasErrorClass: true`, `xssErrFlag: false`, `hasImgElement: false`, `showsEscapedLt: true`; в `innerText` виден полный текст ошибки с литералом `<img …>` |

---

## Скриншот UI-12 (PASS)

![UI-12 после исправления](screenshots/TASK_03_5_4_1_UI-12_pass.png)

Файл: `docs/task_reports/screenshots/TASK_03_5_4_1_UI-12_pass.png` — ошибка в красном блоке с иконкой; payload отображается **текстом**, без выполнения скрипта.

---

## Неизменность `history.json`

| | До | После |
|---|-----|--------|
| **SHA-256** | `D53AB443C44EE92531F4AE9F408F6B788D536747EB1FC5A23B2E1ADE97029C99` | **совпадает** |
| **Записей** | **8** | **8** |

---

## Ограничения

- Реальных запросов к OpenAI/ProxyAPI не было.
- Промпты, JSON-схемы, `.env`, `data/`, `history.json`, коммиты — без изменений.