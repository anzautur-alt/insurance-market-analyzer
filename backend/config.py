"""
Конфигурация приложения
"""
import logging
import sys
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()

# === Настройка логирования ===
def setup_logging():
    """Настройка логирования для всего приложения"""
    log_format = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Основной логгер
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Уменьшаем логи от сторонних библиотек
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("selenium").setLevel(logging.WARNING)
    logging.getLogger("WDM").setLevel(logging.WARNING)
    
    return logging.getLogger("competitor_monitor")

# Инициализация логгера
logger = setup_logging()

OPENAI_DEFAULT_BASE_URL = "https://api.openai.com/v1"
PROXYAPI_DEFAULT_BASE_URL = "https://api.proxyapi.ru/openai/v1"


class Settings(BaseSettings):
    """Настройки приложения"""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # AI-провайдер: openai | proxyapi
    ai_provider: Literal["openai", "proxyapi"] = "proxyapi"
    openai_api_key: str = ""
    proxy_api_key: str = ""
    # Необязательное переопределение base URL для выбранного провайдера
    api_base_url: str = ""

    openai_model: str = "gpt-4o-mini"
    openai_vision_model: str = "gpt-4o-mini"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # История
    history_file: str = "history.json"
    max_history_items: int = 10

    # Парсер
    parser_timeout: int = 10
    parser_user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    @field_validator("ai_provider", mode="before")
    @classmethod
    def normalize_ai_provider(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value

    def validate_ai_provider(self) -> None:
        if self.ai_provider not in ("openai", "proxyapi"):
            raise ValueError(
                f"Некорректное значение AI_PROVIDER='{self.ai_provider}'. "
                "Допустимо: openai, proxyapi."
            )

    def get_resolved_api_key(self) -> str:
        """Ключ для активного провайдера с понятной ошибкой, если он не задан."""
        self.validate_ai_provider()
        if self.ai_provider == "openai":
            key = self.openai_api_key.strip()
            if not key:
                raise ValueError(
                    "Для провайдера 'openai' не задан OPENAI_API_KEY. "
                    "Добавьте ключ в файл .env или укажите AI_PROVIDER=proxyapi."
                )
            return key
        key = self.proxy_api_key.strip()
        if not key:
            raise ValueError(
                "Для провайдера 'proxyapi' не задан PROXY_API_KEY. "
                "Добавьте ключ в файл .env или укажите AI_PROVIDER=openai."
            )
        return key

    def get_resolved_base_url(self) -> str:
        """Базовый URL API: override из API_BASE_URL или адрес по провайдеру."""
        self.validate_ai_provider()
        override = self.api_base_url.strip()
        if override:
            return override.rstrip("/")
        if self.ai_provider == "openai":
            return OPENAI_DEFAULT_BASE_URL
        return PROXYAPI_DEFAULT_BASE_URL

    @property
    def is_api_key_configured(self) -> bool:
        try:
            self.get_resolved_api_key()
            return True
        except ValueError:
            return False


settings = Settings()