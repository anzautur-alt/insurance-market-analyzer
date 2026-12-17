"""Регрессия: автотесты не изменяют рабочий history.json (TASK-03.4.1)."""
import hashlib
import unittest
from pathlib import Path

from tests.history_guard import (
    WORKSPACE_HISTORY_PATH,
    WORKSPACE_HISTORY_SHA256,
    isolate_history_for_tests,
)

isolate_history_for_tests()


class TestWorkingHistoryIsolation(unittest.TestCase):
    def test_workspace_history_json_unchanged(self):
        self.assertTrue(
            WORKSPACE_HISTORY_PATH.is_file(),
            "В корне проекта должен существовать history.json",
        )
        self.assertIsNotNone(
            WORKSPACE_HISTORY_SHA256,
            "SHA-256 рабочего history.json должен быть зафиксирован при импорте tests",
        )
        current_sha = hashlib.sha256(
            WORKSPACE_HISTORY_PATH.read_bytes()
        ).hexdigest()
        self.assertEqual(
            current_sha,
            WORKSPACE_HISTORY_SHA256,
            "Автотесты не должны изменять рабочий history.json",
        )

    def test_isolated_history_file_not_workspace(self):
        from backend.config import settings

        resolved = Path(settings.history_file).resolve()
        workspace = WORKSPACE_HISTORY_PATH.resolve()
        self.assertNotEqual(
            resolved,
            workspace,
            "В тестовом процессе HISTORY_FILE должен указывать не на рабочий файл",
        )


if __name__ == "__main__":
    unittest.main()