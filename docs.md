# 📚 Документация API - Мониторинг конкурентов

## Содержание

1. [Структура проекта](#структура-проекта)
2. [Описание API](#описание-api)
3. [Примеры запросов](#примеры-запросов)
4. [Мультимодальные функции](#мультимодальные-функции)
5. [Модели данных](#модели-данных)

---

## Структура проекта

```
competitor-monitor/
│
├── backend/                     # Backend модуль
│   ├── __init__.py
│   ├── main.py                  # Главный файл FastAPI
│   ├── config.py                # Конфигурация приложения
│   │
│   ├── models/                  # Pydantic модели
│   │   ├── __init__.py
│   │   └── schemas.py           # Схемы запросов/ответов
│   │
│   └── services/                # Бизнес-логика
│       ├── __init__.py
│       ├── openai_service.py    # Интеграция с OpenAI
│       ├── parser_service.py    # Парсинг веб-страниц
│       └── history_service.py   # Управление историей
│
├── frontend/                    # Frontend модуль
│   ├── index.html               # Главная HTML страница
│   ├── styles.css               # CSS стили
│   └── app.js                   # JavaScript приложение
│
├── requirements.txt             # Python зависимости
├── env.example.txt              # Пример переменных окружения
├── history.json                 # Файл истории запросов
├── README.md                    # Описание проекта
└── docs.md                      # Эта документация
```

---

## Описание API

### Базовый URL

```
http://localhost:8000
```

### Эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Главная страница (веб-интерфейс) |
| POST | `/analyze_text` | Анализ текста конкурента |
| POST | `/analyze_image` | Анализ изображения конкурента |
| POST | `/parse_demo` | Парсинг (Selenium) и анализ сайта по URL |
| GET | `/competitor_sites` | URL продуктовых страниц трёх конкурентов (квартира/дом) |
| GET | `/history` | Получение истории запросов |
| DELETE | `/history` | Очистка истории запросов |
| GET | `/health` | Проверка работоспособности |
| GET | `/docs` | Swagger UI документация |
| GET | `/redoc` | ReDoc документация |

---

## Примеры запросов

### 1. Анализ текста (`POST /analyze_text`)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/analyze_text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Наша компания предлагает уникальные решения для бизнеса. Мы работаем на рынке 10 лет и обслуживаем более 1000 клиентов. Наши преимущества: быстрая доставка, гарантия качества, индивидуальный подход к каждому клиенту."
  }'
```

**Ответ:**
```json
{
  "success": true,
  "analysis": {
    "strengths": [
      "Долгий опыт работы на рынке (10 лет)",
      "Большая клиентская база (1000+ клиентов)",
      "Комплексный подход к обслуживанию"
    ],
    "weaknesses": [
      "Отсутствие конкретных цен",
      "Нет упоминания о технологиях",
      "Общие формулировки без специфики"
    ],
    "unique_offers": [
      "Индивидуальный подход к каждому клиенту",
      "Гарантия качества"
    ],
    "recommendations": [
      "Добавить конкретные цифры и кейсы",
      "Указать уникальные технологические преимущества",
      "Включить отзывы клиентов"
    ],
    "summary": "Компания позиционирует себя как надёжного партнёра с опытом, но маркетинговые материалы требуют конкретизации для повышения конверсии."
  },
  "error": null
}
```

### 2. Анализ изображения (`POST /analyze_image`)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/analyze_image" \
  -F "file=@banner.jpg"
```

**Ответ:**
```json
{
  "success": true,
  "analysis": {
    "description": "Рекламный баннер с изображением продукта на синем градиентном фоне. Крупный заголовок белым шрифтом, кнопка CTA оранжевого цвета.",
    "marketing_insights": [
      "Чёткая визуальная иерархия привлекает внимание",
      "Контрастная цветовая схема выделяет CTA",
      "Минималистичный дизайн не перегружает восприятие"
    ],
    "visual_style_score": 7,
    "visual_style_analysis": "Современный корпоративный стиль с хорошим балансом элементов. Типографика читабельна, но можно улучшить отступы.",
    "recommendations": [
      "Добавить социальное доказательство (отзывы, рейтинги)",
      "Увеличить размер CTA кнопки",
      "Рассмотреть A/B тестирование цветов"
    ]
  },
  "error": null
}
```

### 3. Парсинг сайта (`POST /parse_demo`)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/parse_demo" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "example.com"
  }'
```

**Ответ:**
```json
{
  "success": true,
  "data": {
    "url": "https://example.com",
    "title": "Example Domain",
    "h1": "Example Domain",
    "first_paragraph": "This domain is for use in illustrative examples in documents.",
    "analysis": {
      "strengths": ["..."],
      "weaknesses": ["..."],
      "unique_offers": ["..."],
      "recommendations": ["..."],
      "summary": "..."
    }
  },
  "error": null
}
```

### 4. Получение истории (`GET /history`)

**Запрос:**
```bash
curl -X GET "http://localhost:8000/history"
```

**Ответ:**
```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "timestamp": "2024-01-15T10:30:00",
      "request_type": "text",
      "request_summary": "Наша компания предлагает уникальные решения...",
      "response_summary": "Компания позиционирует себя как надёжного партнёра..."
    }
  ],
  "total": 1
}
```

### 5. Очистка истории (`DELETE /history`)

**Запрос:**
```bash
curl -X DELETE "http://localhost:8000/history"
```

**Ответ:**
```json
{
  "success": true,
  "message": "История очищена"
}
```

### 6. Проверка здоровья (`GET /health`)

**Запрос:**
```bash
curl -X GET "http://localhost:8000/health"
```

**Ответ:**
```json
{
  "status": "healthy",
  "service": "Competitor Monitor",
  "version": "1.0.0",
  "prompts_version": "1.1"
}
```

---

## Мультимодальные функции

### Поддержка текста

Приложение анализирует любой текстовый контент конкурентов:
- Описания продуктов
- Тексты с лендингов
- Рекламные объявления
- Посты в социальных сетях
- Email рассылки

**Минимальная длина текста:** 10 символов

### Поддержка изображений

Поддерживаемые форматы:
- JPEG/JPG
- PNG
- GIF
- WebP

**Что можно анализировать:**
- Рекламные баннеры
- Скриншоты сайтов
- Фотографии упаковки
- Креативы для социальных сетей
- Логотипы и фирменный стиль

**Максимальный размер:** 10MB (рекомендуется до 4MB для быстрой обработки)

### Парсинг веб-страниц (Selenium)

Реализация: `backend/services/parser_service.py`, конфигурация конкурентов: `backend/competitor_sites.py`.

| Компания | Квартира | Загородный дом |
|----------|----------|----------------|
| РЕСО-Гарантия | https://reso.ru/individual/property/flat/ | https://reso.ru/individual/property/reso-dom/ |
| Ингосстрах | https://www.ingos.ru/property/flat | https://www.ingos.ru/property/house |
| АльфаСтрахование | https://www.alfastrah.ru/individuals/housing/flat/ | https://www.alfastrah.ru/individuals/housing/house/ |

Автоматически извлекаемые элементы:
- `<title>`, `<h1>`, первый абзац `<p>` (≥ 50 символов)
- PNG-скриншот viewport 1920×1080 (headless Chrome)

**Особенности:**
- ChromeDriver через `webdriver-manager`
- Таймаут загрузки: `PARSER_TIMEOUT` (по умолчанию 10 с)
- Для известных доменов — доп. ожидание и попытка закрыть cookie-баннеры (`dismiss_selectors`)
- При успешном скриншоте анализ через vision API; при отсутствии скриншота — fallback на текст (избегать лишних вызовов в тестах)

**Проверка без вызова модели:** `scripts/task04_dry_parse.py`.

---

## Модели данных

### TextAnalysisRequest
```typescript
{
  text: string  // Минимум 10 символов
}
```

### ParseDemoRequest
```typescript
{
  url: string  // URL сайта для парсинга
}
```

### Анализ текста (`TextInsuranceAnalysis`, промпт v1.0)

Структура JSON соответствует `prompts/text_analysis_system.txt` и Pydantic-модели `backend/models/insurance_schemas.py`: сведения о компании и продукте, `product_details.tariffs[]`, конкурентные блоки, `product_clarity_criteria` (поля `score` + `reason`), итоговый `product_clarity_score` (пересчитывается сервером), `missing_information`, `recommendations`, `summary`.

### Анализ изображения (`ImageInsuranceAnalysis`, промпт v1.0)

Структура из `prompts/image_analysis_system.txt`: описание, тарифы, `visual_style_criteria`, `product_clarity_criteria`, `customer_journey_criteria` и корневые оценки `visual_style_score`, `product_clarity_score`, `customer_journey_score` (суммы критериев считает Python).

### Системные промпты

| Файл | Версия |
|------|--------|
| `prompts/text_analysis_system.txt` | 1.1 |
| `prompts/image_analysis_system.txt` | 1.1 |
| `prompts/baseline/*_v0_teacher.txt` | исходные промпты преподавателя |

Загрузка: `backend/prompts/loader.py` (корень проекта или `sys._MEIPASS/prompts` для будущего PyInstaller).

Ответ модели запрашивается через **Structured Outputs** (`response_format: json_schema`, strict), валидация — Pydantic.

### HistoryItem
```typescript
{
  id: string              // UUID записи
  timestamp: datetime     // Время запроса
  request_type: string    // "text" | "image" | "parse"
  request_summary: string // Краткое описание запроса
  response_summary: string // Краткое описание ответа
}
```

---

## Коды ошибок

| Код | Описание |
|-----|----------|
| 200 | Успешный запрос |
| 400 | Некорректный запрос (неверный формат, короткий текст) |
| 422 | Ошибка валидации данных |
| 500 | Внутренняя ошибка сервера |

---

## Конфигурация

### Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `AI_PROVIDER` | `openai` или `proxyapi` | `proxyapi` |
| `OPENAI_API_KEY` | Ключ OpenAI | - |
| `PROXY_API_KEY` | API ключ [ProxyAPI](https://proxyapi.ru/) | - |
| `API_BASE_URL` | Переопределение base URL (опционально) | по провайдеру |
| `OPENAI_MODEL` | Модель для текста | `gpt-4o-mini` |
| `OPENAI_VISION_MODEL` | Модель для изображений | `gpt-4o-mini` |
| `API_HOST` | Хост сервера | `0.0.0.0` |
| `API_PORT` | Порт сервера | `8000` |

### ProxyAPI

Проект использует [ProxyAPI](https://proxyapi.ru/) — OpenAI-совместимый API для России.
- Без VPN и блокировок
- Оплата в рублях
- [Документация](https://proxyapi.ru/docs/openai-text-generation)

### Настройки истории

- Максимум записей: **10**
- Файл хранения: `history.json`
- Формат: JSON с UTF-8 кодировкой

---

## Безопасность

⚠️ **Важно:**
- Не храните API ключи в коде
- Используйте `.env` файл для секретов
- Добавьте `.env` в `.gitignore`
- В продакшене используйте HTTPS
- Настройте CORS для конкретных доменов

