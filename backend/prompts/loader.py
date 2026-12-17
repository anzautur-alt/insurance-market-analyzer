"""
Загрузка системных промптов из каталога prompts/ (совместимо с PyInstaller).
"""
from __future__ import annotations

import sys
from pathlib import Path

PROMPTS_VERSION = "1.1"
TEXT_PROMPT_FILE = "text_analysis_system.txt"
IMAGE_PROMPT_FILE = "image_analysis_system.txt"


def get_project_root() -> Path:
    """Корень проекта: родитель каталога backend/."""
    return Path(__file__).resolve().parents[2]


def get_prompts_root() -> Path:
    """
    Каталог prompts/: в dev — корень проекта; в EXE — sys._MEIPASS/prompts.
    """
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        bundled = Path(meipass) / "prompts"
        if bundled.is_dir():
            return bundled
    return get_project_root() / "prompts"


def load_system_prompt(filename: str, *, prompts_root: Path | None = None) -> str:
    """Прочитать системный промпт UTF-8. Понятная ошибка, если файла нет."""
    root = prompts_root or get_prompts_root()
    path = root / filename
    if not path.is_file():
        raise FileNotFoundError(
            f"Не найден файл системного промпта: {path}. "
            f"Проверьте каталог prompts/ и версию {PROMPTS_VERSION}."
        )
    return path.read_text(encoding="utf-8")