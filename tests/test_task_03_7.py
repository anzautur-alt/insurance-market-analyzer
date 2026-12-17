"""Автотесты TASK-03.6–03.7: промпты v1.1, general_conditions, классификация (без API)."""
from tests.history_guard import isolate_history_for_tests

isolate_history_for_tests()

import json
import subprocess
import unittest
from pathlib import Path

from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.models.insurance_schemas import ImageInsuranceAnalysis, TextInsuranceAnalysis
from backend.openai_json_schema import build_strict_json_schema
from backend.prompts.loader import (
    IMAGE_PROMPT_FILE,
    PROMPTS_VERSION,
    TEXT_PROMPT_FILE,
    get_prompts_root,
    load_system_prompt,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RENDER_HARNESS = PROJECT_ROOT / "tests" / "render_insurance_node_harness.js"
FIXTURES = PROJECT_ROOT / "docs" / "task_reports" / "fixtures" / "TASK_03_5_4_ui_fixtures.json"


def _reso_optional_payload():
    return {
        "company_name": "РЕСО",
        "product_name": "Квартира",
        "property_type": "квартира",
        "target_audience": [],
        "product_details": {
            "general_conditions": None,
            "tariffs": [
                {
                    "tariff_name": "Базовый",
                    "annual_premium": 4500,
                    "coverage": [],
                    "covered_risks": ["пожар", "залив"],
                    "additional_options": [
                        {"name": "падение БПЛА", "status": "optional"},
                        {"name": "терроризм", "status": "optional"},
                        {"name": "Домовой-Сервис", "status": "optional"},
                    ],
                    "limitations": [],
                    "deductible": None,
                }
            ],
        },
        "strengths": [],
        "weaknesses": [],
        "unique_offers": [],
        "marketing_insights": [],
        "product_clarity_score": 10,
        "product_clarity_criteria": {
            "product_purpose": {"score": 2, "reason": "r"},
            "price_transparency": {"score": 2, "reason": "r"},
            "coverage_clarity": {"score": 2, "reason": "r"},
            "limitations_and_options": {"score": 2, "reason": "r"},
            "comparison_clarity": {"score": 2, "reason": "r"},
        },
        "missing_information": [],
        "recommendations": [],
        "summary": "",
    }


class Task037Tests(unittest.TestCase):
    def test_prompt_version_1_1(self):
        self.assertEqual(PROMPTS_VERSION, "1.1")
        version_file = PROJECT_ROOT / "prompts" / "PROMPTS_VERSION.txt"
        text = version_file.read_text(encoding="utf-8")
        self.assertIn("=1.1", text)

    def test_v10_baseline_copies_exist(self):
        root = get_prompts_root()
        for name in ("text_analysis_system_v1.0.txt", "image_analysis_system_v1.0.txt"):
            path = root / "baseline" / name
            self.assertTrue(path.is_file(), msg=str(path))
            self.assertIn("v1.0", path.read_text(encoding="utf-8")[:200])

    def test_prompts_general_conditions_and_classification(self):
        for filename in (TEXT_PROMPT_FILE, IMAGE_PROMPT_FILE):
            body = load_system_prompt(filename)
            self.assertIn("general_conditions", body)
            self.assertIn("Классификация рисков", body)
            self.assertIn("optional", body)
            self.assertIn("явно не выполнен", body)
            self.assertIn("v1.1", body[:120])

    def test_image_prompt_reso_optional_hint(self):
        body = load_system_prompt(IMAGE_PROMPT_FILE)
        self.assertIn("БПЛА", body)
        self.assertIn("Домовой-Сервис", body)

    def test_schema_includes_general_conditions(self):
        built = build_strict_json_schema(TextInsuranceAnalysis, name="t")
        props = (
            built["schema"]
            .get("properties", {})
            .get("product_details", {})
            .get("properties", {})
        )
        self.assertIn("general_conditions", props)

    def test_reso_optional_options_validate(self):
        model = TextInsuranceAnalysis.model_validate(_reso_optional_payload())
        opts = model.product_details.tariffs[0].additional_options
        names = {o.name: o.status for o in opts}
        self.assertEqual(names["падение БПЛА"], "optional")
        self.assertEqual(names["терроризм"], "optional")
        self.assertEqual(names["Домовой-Сервис"], "optional")
        self.assertNotIn("падение БПЛА", model.product_details.tariffs[0].covered_risks)

    def test_ui_fixture_general_conditions_text(self):
        data = json.loads(FIXTURES.read_text(encoding="utf-8"))
        pd = data["text_analysis"]["product_details"]
        self.assertIn("general_conditions", pd)
        self.assertEqual(pd["tariffs"], [])
        self.assertEqual(pd["general_conditions"]["annual_premium"], 3800)

    def test_render_js_general_conditions_node(self):
        if not RENDER_HARNESS.is_file():
            self.skipTest("harness missing")
        proc = subprocess.run(
            ["node", str(RENDER_HARNESS), "general_conditions"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        if proc.returncode == 127 or "not found" in (proc.stderr or "").lower():
            self.skipTest("node unavailable")
        self.assertEqual(
            proc.returncode,
            0,
            msg=(proc.stdout or "") + (proc.stderr or ""),
        )
        checks = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertTrue(checks["hasGeneralTitle"])

    def test_parse_demo_response_general_conditions_shape(self):
        gc = {
            "annual_premium": None,
            "coverage": [],
            "covered_risks": [],
            "additional_options": [],
            "limitations": [],
            "deductible": None,
        }
        sample = ImageInsuranceAnalysis.model_validate(
            {
                "company_name": "X",
                "product_name": "Y",
                "property_type": "квартира",
                "description": "d",
                "product_details": {"general_conditions": gc, "tariffs": []},
                "marketing_insights": [],
                "visual_style_score": 0,
                "visual_style_analysis": "",
                "visual_style_criteria": {
                    "readability": {"score": 0, "reason": "r"},
                    "visual_hierarchy": {"score": 0, "reason": "r"},
                    "color_and_contrast": {"score": 0, "reason": "r"},
                    "layout": {"score": 0, "reason": "r"},
                    "key_elements_visibility": {"score": 0, "reason": "r"},
                },
                "product_clarity_score": 0,
                "product_clarity_criteria": {
                    "product_purpose": {"score": 0, "reason": "r"},
                    "price_transparency": {"score": 0, "reason": "r"},
                    "coverage_clarity": {"score": 0, "reason": "r"},
                    "limitations_and_options": {"score": 0, "reason": "r"},
                    "comparison_clarity": {"score": 0, "reason": "r"},
                },
                "customer_journey_score": 0,
                "customer_journey_analysis": "",
                "customer_journey_criteria": {
                    "tariff_selection_clarity": {"score": 0, "reason": "r"},
                    "call_to_action_visibility": {"score": 0, "reason": "r"},
                    "next_step_clarity": {"score": 0, "reason": "r"},
                    "alternative_channels": {"score": 0, "reason": "r"},
                    "decision_information": {"score": 0, "reason": "r"},
                },
                "missing_information": [],
                "recommendations": [],
            }
        )
        with patch("backend.main.parser_service") as mock_parser, patch(
            "backend.main.openai_service"
        ) as mock_openai, patch(
            "backend.main.history_service.add_entry",
            return_value=MagicMock(),
        ):
            mock_parser.parse_url = AsyncMock(
                return_value=("t", "h", "p", b"png", None)
            )
            mock_parser.screenshot_to_base64 = MagicMock(return_value="aGVsbG8=")
            mock_openai.analyze_website_screenshot = AsyncMock(return_value=sample)
            client = TestClient(app)
            resp = client.post("/parse_demo", json={"url": "https://example.com"})
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["success"])
        pd = body["data"]["analysis"]["product_details"]
        self.assertIn("general_conditions", pd)
        self.assertEqual(pd["tariffs"], [])


if __name__ == "__main__":
    unittest.main()