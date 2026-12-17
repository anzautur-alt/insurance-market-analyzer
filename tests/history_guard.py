"""Защита рабочего history.json при автотестах (TASK-03.4.1)."""
import hashlib
import os
import tempfile
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_HISTORY_PATH = WORKSPACE_ROOT / "history.json"

WORKSPACE_HISTORY_SHA256: str | None = None
if WORKSPACE_HISTORY_PATH.is_file():
    WORKSPACE_HISTORY_SHA256 = hashlib.sha256(
        WORKSPACE_HISTORY_PATH.read_bytes()
    ).hexdigest()

_isolated = False


def isolate_history_for_tests() -> None:
    """Направить HistoryService на временный файл до импорта backend."""
    global _isolated
    if _isolated:
        return
    if not os.environ.get("HISTORY_FILE"):
        temp_dir = tempfile.mkdtemp(prefix="pem08_test_history_")
        os.environ["HISTORY_FILE"] = str(Path(temp_dir) / "history.json")
    _isolated = True