"""TASK-04: Selenium-парсинг трёх сайтов без вызова модели."""
from __future__ import annotations

import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "task_reports" / "results" / "task04_parse"
sys.path.insert(0, str(ROOT))

from backend.competitor_sites import list_competitor_urls
from backend.services.parser_service import ParserService


async def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    svc = ParserService()
    report = {"started_at": datetime.now(timezone.utc).isoformat(), "sites": []}
    for entry in list_competitor_urls("flat"):
        url = entry["url"]
        title, h1, para, shot, err = await svc.parse_url(url)
        shot_path = None
        if shot:
            shot_path = OUT / f"{entry['site_id']}_flat.png"
            shot_path.write_bytes(shot)
        item = {
            **entry,
            "success": err is None and shot is not None,
            "error": err,
            "title": title,
            "h1": h1,
            "first_paragraph_preview": (para or "")[:200] if para else None,
            "screenshot_kb": round(len(shot) / 1024, 1) if shot else None,
            "screenshot_file": str(shot_path.relative_to(ROOT)) if shot_path else None,
        }
        report["sites"].append(item)
        print(entry["company_name"], "OK" if item["success"] else err)
    await svc.close()
    (OUT / "dry_parse_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))