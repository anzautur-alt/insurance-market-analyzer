"""TASK-03.8: два реальных запроса к API и сохранение JSON (без лишних вызовов)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "task_reports" / "results"
TEXT_PAYLOAD = {
    "text": (
        "Страхование квартиры. Защита внутренней отделки, мебели и бытовой техники "
        "от пожара, залива и противоправных действий третьих лиц. Возможность "
        "страхования гражданской ответственности перед соседями. Клиент может "
        "самостоятельно выбрать страховую сумму и оформить полис онлайн."
    )
}
IMAGE_PATH = ROOT / "data" / "reso" / "Reso kvartira.png"
BASE = "http://127.0.0.1:8000"


def validate_text(analysis: dict) -> list[str]:
    issues = []
    pd = analysis.get("product_details") or {}
    tariffs = pd.get("tariffs")
    gc = pd.get("general_conditions")
    if tariffs is None:
        issues.append("tariffs отсутствует")
    elif len(tariffs) != 0:
        issues.append(f"ожидался пустой tariffs, получено {len(tariffs)}")
    if gc is None:
        issues.append("general_conditions должен быть заполнен для текста без тарифов")
    return issues


def _collect_risks_and_options(analysis: dict) -> tuple[set[str], set[str]]:
    covered: set[str] = set()
    options: set[str] = set()
    pd = analysis.get("product_details") or {}
    for block in [pd.get("general_conditions")] + (pd.get("tariffs") or []):
        if not block:
            continue
        for r in block.get("covered_risks") or []:
            covered.add(r.lower())
        for o in block.get("additional_options") or []:
            options.add((o.get("name") or "").lower())
    return covered, options


def validate_image(analysis: dict) -> list[str]:
    issues = []
    pd = analysis.get("product_details") or {}
    tariffs = pd.get("tariffs") or []
    if len(tariffs) != 4:
        issues.append(f"ожидалось 4 тарифа, получено {len(tariffs)}")
    premiums = [t.get("annual_premium") for t in tariffs if t.get("annual_premium") is not None]
    if len(premiums) != 4:
        issues.append(f"ожидалось 4 стоимости (annual_premium), не null: {len(premiums)}")
    amounts = 0
    for t in tariffs:
        for c in t.get("coverage") or []:
            if c.get("insured_amount") is not None:
                amounts += 1
    if amounts != 16:
        issues.append(f"ожидалось 16 страховых сумм, получено {amounts}")
    covered, options = _collect_risks_and_options(analysis)
    bad_included = []
    for needle in ("бпла", "террор"):
        for r in covered:
            if needle in r:
                bad_included.append(r)
    if bad_included:
        issues.append(
            "доп. риски БПЛА/терроризм в covered_risks: " + ", ".join(bad_included)
        )
    return issues


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=300.0) as client:
        health = client.get(f"{BASE}/health").json()
        print("health:", json.dumps(health, ensure_ascii=False))
        if health.get("prompts_version") != "1.1":
            print("FAIL: prompts_version != 1.1", file=sys.stderr)
            return 2

        hist_before = client.get(f"{BASE}/history").json().get("total")
        print("history before:", hist_before)

        text_resp = client.post(f"{BASE}/analyze_text", json=TEXT_PAYLOAD)
        text_body = text_resp.json()
        (RESULTS / "TASK_03_8_analyze_text.json").write_text(
            json.dumps(text_body, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        if not text_body.get("success"):
            print("FAIL text:", text_body.get("error"), file=sys.stderr)
            return 3
        text_issues = validate_text(text_body["analysis"])

        with IMAGE_PATH.open("rb") as img:
            image_resp = client.post(
                f"{BASE}/analyze_image",
                files={"file": (IMAGE_PATH.name, img, "image/png")},
            )
        image_body = image_resp.json()
        (RESULTS / "TASK_03_8_analyze_image.json").write_text(
            json.dumps(image_body, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        if not image_body.get("success"):
            print("FAIL image:", image_body.get("error"), file=sys.stderr)
            return 4
        image_issues = validate_image(image_body["analysis"])

        hist_after = client.get(f"{BASE}/history").json().get("total")
        print("history after:", hist_after)

    summary = {
        "text_issues": text_issues,
        "image_issues": image_issues,
        "history_before": hist_before,
        "history_after": hist_after,
    }
    (RESULTS / "TASK_03_8_validation.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("validation:", json.dumps(summary, ensure_ascii=False))
    critical = text_issues + [i for i in image_issues if "covered_risks" in i or "4 тариф" in i or "4 стоим" in i or "16 страх" in i]
    if critical:
        print("CRITICAL:", critical, file=sys.stderr)
        return 5
    return 0


if __name__ == "__main__":
    raise SystemExit(main())