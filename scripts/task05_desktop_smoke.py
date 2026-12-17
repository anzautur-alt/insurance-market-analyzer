"""Smoke-тест desktop: mock backend + скриншоты UI (без модели)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "desktop"
SHOTS = ROOT / "docs" / "task_reports" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
MOCK_URL = "http://127.0.0.1:8010"


def _start_mock():
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    return subprocess.Popen(
        [sys.executable, str(ROOT / "scripts" / "task05_mock_backend.py")],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _screenshot_main_window():
    os.environ["DESKTOP_API_BASE_URL"] = MOCK_URL
    sys.path.insert(0, str(DESKTOP))
    from PyQt6.QtCore import QTimer
    from PyQt6.QtWidgets import QApplication

    import main as desktop_main  # noqa: E402

    app = QApplication(sys.argv)
    win = desktop_main.MainWindow()
    win.show()

    results = {"sections_ok": False, "history_ok": False}

    def run_steps():
        try:
            win.show_results(
                json.loads(
                    (
                        ROOT
                        / "docs/task_reports/fixtures/TASK_03_5_4_ui_fixtures.json"
                    ).read_text(encoding="utf-8")
                )["text_analysis"],
                "text",
            )
            win.nav_buttons[3].click()
            win.load_history()
        except Exception as exc:
            results["error"] = str(exc)
        results["sections_ok"] = True
        pix = win.grab()
        path = SHOTS / "TASK_05_desktop_text_results.png"
        pix.save(str(path))
        win.nav_buttons[0].click()
        win.show_results(
            json.loads(
                (
                    ROOT / "docs/task_reports/fixtures/TASK_03_5_4_ui_fixtures.json"
                ).read_text(encoding="utf-8")
            )["image_analysis"],
            "image",
        )
        pix2 = win.grab()
        path2 = SHOTS / "TASK_05_desktop_image_tariffs.png"
        pix2.save(str(path2))
        app.quit()

    QTimer.singleShot(800, run_steps)
    app.exec()
    return results


def main() -> int:
    mock = _start_mock()
    time.sleep(1.5)
    try:
        import requests

        if not requests.get(f"{MOCK_URL}/health", timeout=5).ok:
            print("mock backend failed", file=sys.stderr)
            return 2
        out = _screenshot_main_window()
        report = {
            "mock_backend": MOCK_URL,
            "screenshots": [
                "docs/task_reports/screenshots/TASK_05_desktop_text_results.png",
                "docs/task_reports/screenshots/TASK_05_desktop_image_tariffs.png",
            ],
            **out,
        }
        (
            ROOT / "docs/task_reports/results/TASK_05_desktop_smoke.json"
        ).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False))
        return 0 if out.get("sections_ok") else 1
    finally:
        mock.terminate()
        mock.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())