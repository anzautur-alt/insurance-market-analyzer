"""Автотесты TASK-03.4 (без реального API)."""
from tests.history_guard import isolate_history_for_tests

isolate_history_for_tests()

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.config import Settings
from backend.main import app
from backend.models.insurance_schemas import (
    ImageInsuranceAnalysis,
    InsuranceTariff,
    ProductDetails,
    ScoredCriterion,
    TextInsuranceAnalysis,
)
from backend.openai_json_schema import build_strict_json_schema
from backend.prompts.loader import (
    IMAGE_PROMPT_FILE,
    TEXT_PROMPT_FILE,
    get_prompts_root,
    load_system_prompt,
)
from backend.services.history_service import HistoryService
from backend.services.openai_service import (
    _default_customer_journey_criteria,
    _default_product_clarity_criteria,
    _default_visual_style_criteria,
    OpenAIService,
)


def _c(score, reason="r"):
    return {"score": score, "reason": reason}


def _product_clarity_criteria_full(**overrides):
    base = {
        "product_purpose": _c(2),
        "price_transparency": _c(2),
        "coverage_clarity": _c(2),
        "limitations_and_options": _c(2),
        "comparison_clarity": _c(2),
    }
    base.update(overrides)
    return base


def _product_details(**overrides):
    base = {"general_conditions": None, "tariffs": []}
    base.update(overrides)
    return base


def _minimal_text_payload(**overrides):
    data = {
        "company_name": "РЕСО",
        "product_name": "Квартира",
        "property_type": "квартира",
        "target_audience": ["владельцы"],
        "product_details": _product_details(),
        "strengths": [],
        "weaknesses": [],
        "unique_offers": [],
        "marketing_insights": [],
        "product_clarity_score": 99,
        "product_clarity_criteria": _product_clarity_criteria_full(),
        "missing_information": [],
        "recommendations": [],
        "summary": "Итог",
    }
    data.update(overrides)
    return data


def _minimal_image_payload(**overrides):
    data = {
        "company_name": "РЕСО",
        "product_name": "Квартира",
        "property_type": "квартира",
        "description": "Скрин",
        "product_details": _product_details(),
        "marketing_insights": [],
        "visual_style_score": 99,
        "visual_style_analysis": "",
        "visual_style_criteria": {
            "readability": _c(2),
            "visual_hierarchy": _c(2),
            "color_and_contrast": _c(2),
            "layout": _c(2),
            "key_elements_visibility": _c(2),
        },
        "product_clarity_score": 99,
        "product_clarity_criteria": _product_clarity_criteria_full(),
        "customer_journey_score": 99,
        "customer_journey_analysis": "",
        "customer_journey_criteria": {
            "tariff_selection_clarity": _c(2),
            "call_to_action_visibility": _c(2),
            "next_step_clarity": _c(2),
            "alternative_channels": _c(2),
            "decision_information": _c(2),
        },
        "missing_information": [],
        "recommendations": [],
    }
    data.update(overrides)
    return data


class Task034Tests(unittest.TestCase):
    def test_01_load_both_prompts(self):
        self.assertGreater(len(load_system_prompt(TEXT_PROMPT_FILE)), 500)
        self.assertGreater(len(load_system_prompt(IMAGE_PROMPT_FILE)), 500)

    def test_02_missing_prompt_file(self):
        root = get_prompts_root()
        with self.assertRaises(FileNotFoundError):
            load_system_prompt("missing_prompt_xyz.txt", prompts_root=root)

    def test_03_validate_text_json(self):
        model = TextInsuranceAnalysis.model_validate(_minimal_text_payload())
        self.assertEqual(model.product_clarity_score, 10)

    def test_04_validate_image_json(self):
        model = ImageInsuranceAnalysis.model_validate(_minimal_image_payload())
        self.assertEqual(model.visual_style_score, 10)
        self.assertEqual(model.customer_journey_score, 10)

    def test_05_general_conditions_without_tariffs(self):
        payload = _minimal_text_payload(
            product_details=_product_details(
                general_conditions={
                    "annual_premium": 5000,
                    "coverage": [{"object": "квартира", "insured_amount": 1000000}],
                    "covered_risks": ["пожар"],
                    "additional_options": [],
                    "limitations": [],
                    "deductible": None,
                },
                tariffs=[],
            )
        )
        model = TextInsuranceAnalysis.model_validate(payload)
        self.assertEqual(model.product_details.tariffs, [])
        self.assertEqual(model.product_details.general_conditions.annual_premium, 5000)

    def test_05b_multiple_tariffs(self):
        payload = _minimal_text_payload(
            product_details=_product_details(
                tariffs=[
                    {
                        "tariff_name": "A",
                        "annual_premium": None,
                        "coverage": [],
                        "covered_risks": [],
                        "additional_options": [],
                        "limitations": [],
                        "deductible": None,
                    },
                    {
                        "tariff_name": "B",
                        "annual_premium": 12000,
                        "coverage": [{"object": "квартира", "insured_amount": None}],
                        "covered_risks": ["пожар"],
                        "additional_options": [],
                        "limitations": [],
                        "deductible": None,
                    },
                ]
            )
        )
        model = TextInsuranceAnalysis.model_validate(payload)
        self.assertEqual(len(model.product_details.tariffs), 2)
        self.assertIsNone(model.product_details.general_conditions)

    def test_06_unknown_money_null(self):
        t = InsuranceTariff(tariff_name="T", annual_premium=None, deductible=None)
        self.assertIsNone(t.annual_premium)

    def test_07_empty_arrays(self):
        model = TextInsuranceAnalysis.model_validate(_minimal_text_payload())
        self.assertEqual(model.product_details.tariffs, [])
        self.assertEqual(model.unique_offers, [])

    def test_08_option_status_invalid(self):
        payload = _minimal_text_payload(
            product_details=_product_details(
                tariffs=[
                    {
                        "tariff_name": "T",
                        "annual_premium": None,
                        "coverage": [],
                        "covered_risks": [],
                        "additional_options": [{"name": "x", "status": "bad"}],
                        "limitations": [],
                        "deductible": None,
                    }
                ]
            )
        )
        with self.assertRaises(ValidationError):
            TextInsuranceAnalysis.model_validate(payload)

    def test_09_invalid_criterion_values(self):
        for bad in (True, 1.5, "2", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValidationError):
                    ScoredCriterion.model_validate({"score": bad, "reason": "x"})

    def test_10_score_sum_full(self):
        payload = _minimal_text_payload(product_clarity_score=0)
        model = TextInsuranceAnalysis.model_validate(payload)
        self.assertEqual(model.product_clarity_score, 10)

    def test_11_score_null_if_any_null(self):
        crit = _product_clarity_criteria_full(
            comparison_clarity=_c(None, "нет данных")
        )
        payload = _minimal_text_payload(
            product_clarity_score=8,
            product_clarity_criteria=crit,
        )
        model = TextInsuranceAnalysis.model_validate(payload)
        self.assertIsNone(model.product_clarity_score)

    def test_12_recalculate_wrong_model_total(self):
        payload = _minimal_image_payload(visual_style_score=3)
        model = ImageInsuranceAnalysis.model_validate(payload)
        self.assertEqual(model.visual_style_score, 10)

    def test_13_invalid_json_handling(self):
        svc = OpenAIService.__new__(OpenAIService)
        with self.assertRaises(ValueError):
            svc._validate_structured_response(
                MagicMock(
                    choices=[
                        MagicMock(
                            message=MagicMock(content="not-json", refusal=None),
                            finish_reason="stop",
                        )
                    ]
                ),
                TextInsuranceAnalysis,
            )

    def test_14_missing_required_field(self):
        payload = _minimal_text_payload()
        del payload["product_clarity_criteria"]
        with self.assertRaises(ValidationError):
            TextInsuranceAnalysis.model_validate(payload)

    def test_15_endpoint_schema_with_mock(self):
        sample = _minimal_text_payload()
        with patch("backend.main.openai_service") as mock_svc:
            mock_svc.analyze_text = unittest.mock.AsyncMock(
                return_value=TextInsuranceAnalysis.model_validate(sample)
            )
            client = TestClient(app)
            with patch(
                "backend.main.history_service.add_entry",
                return_value=MagicMock(),
            ):
                resp = client.post(
                    "/analyze_text",
                    json={"text": "0123456789" * 2},
                )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["analysis"]["company_name"], "РЕСО")

    def test_16_history_service_unchanged_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            path.write_text("[]", encoding="utf-8")
            svc = HistoryService.__new__(HistoryService)
            svc.history_file = path
            svc.max_items = 10
            item = svc.add_entry("text", "req", "resp")
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(len(data), 1)
            self.assertIn("id", data[0])
            self.assertEqual(data[0]["request_type"], "text")

    def test_17_api_provider_settings(self):
        s = Settings(
            _env_file=None,
            ai_provider="openai",
            openai_api_key="sk-test",
            proxy_api_key="",
        )
        self.assertEqual(s.get_resolved_base_url(), "https://api.openai.com/v1")

    def test_18_tariff_schema_forbidden_fields(self):
        with self.assertRaises(ValidationError):
            InsuranceTariff.model_validate(
                {
                    "tariff_name": "T",
                    "currency": "RUB",
                }
            )

    def test_structured_schema_strict_flags(self):
        built = build_strict_json_schema(TextInsuranceAnalysis, name="t")
        schema = built["schema"]
        self.assertTrue(built["strict"])
        self.assertEqual(schema.get("additionalProperties"), False)
        self.assertIn("product_clarity_criteria", schema.get("required", []))


if __name__ == "__main__":
    unittest.main()