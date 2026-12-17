"""Регрессия DEF-UI-12-01: безопасное отображение ошибок в frontend/app.js."""
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_JS = PROJECT_ROOT / "frontend" / "app.js"


class TestShowErrorXssRegression(unittest.TestCase):
    def test_show_error_uses_escape_html(self):
        src = APP_JS.read_text(encoding="utf-8")
        idx = src.find("showError(message)")
        self.assertGreater(idx, 0, "Метод showError не найден")
        chunk = src[idx : idx + 700]
        self.assertIn(
            "InsuranceUI.escapeHtml(message)",
            chunk,
            "Сообщение об ошибке должно проходить через escapeHtml",
        )
        self.assertNotIn(
            "<span>${message}</span>",
            chunk,
            "Запрещена прямая подстановка message в HTML",
        )


if __name__ == "__main__":
    unittest.main()