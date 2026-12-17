"""
Сервис анализа страхового рынка через OpenAI API / ProxyAPI.
"""
from __future__ import annotations

import base64
import json
import logging
import re
import time
from typing import Optional, Type, TypeVar

from openai import OpenAI
from pydantic import BaseModel, ValidationError

from backend.config import settings
from backend.models.insurance_schemas import (
    CustomerJourneyCriteria,
    ImageInsuranceAnalysis,
    ProductClarityCriteria,
    ScoredCriterion,
    TextInsuranceAnalysis,
    VisualStyleCriteria,
)
from backend.openai_json_schema import build_strict_json_schema
from backend.prompts.loader import IMAGE_PROMPT_FILE, TEXT_PROMPT_FILE, load_system_prompt

logger = logging.getLogger("competitor_monitor.openai")

TModel = TypeVar("TModel", bound=BaseModel)


def _blank_criterion() -> ScoredCriterion:
    return ScoredCriterion(score=None, reason="")


def _default_product_clarity_criteria() -> ProductClarityCriteria:
    return ProductClarityCriteria(
        product_purpose=_blank_criterion(),
        price_transparency=_blank_criterion(),
        coverage_clarity=_blank_criterion(),
        limitations_and_options=_blank_criterion(),
        comparison_clarity=_blank_criterion(),
    )


def _default_visual_style_criteria() -> VisualStyleCriteria:
    return VisualStyleCriteria(
        readability=_blank_criterion(),
        visual_hierarchy=_blank_criterion(),
        color_and_contrast=_blank_criterion(),
        layout=_blank_criterion(),
        key_elements_visibility=_blank_criterion(),
    )


def _default_customer_journey_criteria() -> CustomerJourneyCriteria:
    return CustomerJourneyCriteria(
        tariff_selection_clarity=_blank_criterion(),
        call_to_action_visibility=_blank_criterion(),
        next_step_clarity=_blank_criterion(),
        alternative_channels=_blank_criterion(),
        decision_information=_blank_criterion(),
    )


class OpenAIService:
    """Анализ через OpenAI-совместимый API."""

    def __init__(self):
        logger.info("=" * 50)
        logger.info("Инициализация OpenAI сервиса")
        logger.info(f"  Провайдер: {settings.ai_provider}")
        api_key = settings.get_resolved_api_key()
        base_url = settings.get_resolved_base_url()
        logger.info(f"  Base URL: {base_url}")
        logger.info(f"  Модель текста: {settings.openai_model}")
        logger.info(f"  Модель vision: {settings.openai_vision_model}")
        logger.info(f"  API ключ: {'*' * 10}...{api_key[-4:]}")

        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = settings.openai_model
        self.vision_model = settings.openai_vision_model

        logger.info("OpenAI сервис инициализирован успешно ✓")
        logger.info("=" * 50)

    def _parse_json_fallback(self, content: str) -> dict:
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", content)
        if json_match:
            content = json_match.group(1)
        json_match = re.search(r"\{[\s\S]*\}", content)
        if json_match:
            content = json_match.group(0)
        return json.loads(content)

    def _validate_structured_response(
        self,
        response,
        response_model: Type[TModel],
    ) -> TModel:
        if not response.choices:
            raise ValueError("Модель не вернула вариант ответа")

        choice = response.choices[0]
        message = choice.message

        if getattr(message, "refusal", None):
            raise ValueError(f"Модель отказалась отвечать: {message.refusal}")

        if choice.finish_reason in ("content_filter",):
            raise ValueError("Ответ заблокирован политикой контента")

        content = message.content
        if not content or not content.strip():
            raise ValueError("Получен пустой или неполный ответ модели")

        try:
            data = json.loads(content)
        except json.JSONDecodeError as exc:
            try:
                data = self._parse_json_fallback(content)
            except json.JSONDecodeError as exc2:
                raise ValueError(f"Некорректный JSON в ответе модели: {exc2}") from exc2

        try:
            return response_model.model_validate(data)
        except ValidationError as exc:
            raise ValueError(f"Ответ модели не прошёл валидацию схемы: {exc}") from exc

    def _structured_completion(
        self,
        *,
        model: str,
        messages: list,
        response_model: Type[TModel],
        schema_name: str,
        max_tokens: int = 4000,
    ) -> TModel:
        json_schema = build_strict_json_schema(response_model, name=schema_name)
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.7,
            max_tokens=max_tokens,
            response_format={"type": "json_schema", "json_schema": json_schema},
        )
        return self._validate_structured_response(response, response_model)

    async def analyze_text(self, text: str) -> TextInsuranceAnalysis:
        logger.info("=" * 50)
        logger.info("📝 АНАЛИЗ ТЕКСТА (страхование)")
        logger.info(f"  Длина текста: {len(text)} символов")
        logger.info(f"  Модель: {self.model}")

        system_prompt = load_system_prompt(TEXT_PROMPT_FILE)
        start_time = time.time()

        try:
            result = self._structured_completion(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": f"Проанализируй следующий текст страхового предложения:\n\n{text}",
                    },
                ],
                response_model=TextInsuranceAnalysis,
                schema_name="insurance_text_analysis_v1",
            )
            logger.info(f"  ✓ Ответ за {time.time() - start_time:.2f} сек")
            logger.info("=" * 50)
            return result
        except Exception as e:
            logger.error(f"  ✗ Ошибка за {time.time() - start_time:.2f} сек: {e}")
            logger.error("=" * 50)
            raise

    async def analyze_image(
        self,
        image_base64: str,
        mime_type: str = "image/jpeg",
        *,
        user_context: Optional[str] = None,
    ) -> ImageInsuranceAnalysis:
        logger.info("=" * 50)
        logger.info("🖼️ АНАЛИЗ ИЗОБРАЖЕНИЯ (страхование)")
        logger.info(f"  MIME: {mime_type}, модель: {self.vision_model}")

        system_prompt = load_system_prompt(IMAGE_PROMPT_FILE)
        user_text = user_context or "Проанализируй изображение страхового предложения."
        start_time = time.time()

        try:
            result = self._structured_completion(
                model=self.vision_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": user_text},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{image_base64}",
                                },
                            },
                        ],
                    },
                ],
                response_model=ImageInsuranceAnalysis,
                schema_name="insurance_image_analysis_v1",
                max_tokens=5000,
            )
            logger.info(f"  ✓ Ответ за {time.time() - start_time:.2f} сек")
            logger.info("=" * 50)
            return result
        except Exception as e:
            logger.error(f"  ✗ Ошибка за {time.time() - start_time:.2f} сек: {e}")
            logger.error("=" * 50)
            raise

    async def analyze_parsed_content(
        self,
        title: Optional[str],
        h1: Optional[str],
        paragraph: Optional[str],
    ) -> TextInsuranceAnalysis:
        logger.info("📄 Анализ распарсенного текста (без скриншота)")
        parts = []
        if title:
            parts.append(f"Заголовок страницы (title): {title}")
        if h1:
            parts.append(f"Главный заголовок (H1): {h1}")
        if paragraph:
            parts.append(f"Первый абзац: {paragraph}")
        combined = "\n\n".join(parts)
        if not combined.strip():
            return TextInsuranceAnalysis(
                product_clarity_criteria=_default_product_clarity_criteria(),
                summary="Не удалось извлечь контент для анализа",
            )
        return await self.analyze_text(combined)

    async def analyze_website_screenshot(
        self,
        screenshot_base64: str,
        url: str,
        title: Optional[str] = None,
        h1: Optional[str] = None,
        first_paragraph: Optional[str] = None,
    ) -> ImageInsuranceAnalysis:
        context_parts = [f"URL сайта: {url}"]
        if title:
            context_parts.append(f"Title страницы: {title}")
        if h1:
            context_parts.append(f"Главный заголовок (H1): {h1}")
        if first_paragraph:
            context_parts.append(f"Текст на странице: {first_paragraph[:300]}")
        context = "\n".join(context_parts)
        user_text = (
            "Проанализируй изображение (скриншот) страхового предложения.\n\n"
            f"Контекст парсинга страницы:\n{context}"
        )
        return await self.analyze_image(
            screenshot_base64,
            mime_type="image/jpeg",
            user_context=user_text,
        )


class _OpenAIServiceLazyProxy:
    def __init__(self):
        self._service: Optional[OpenAIService] = None

    def _get_service(self) -> OpenAIService:
        if self._service is None:
            logger.info("Создание экземпляра OpenAI сервиса...")
            self._service = OpenAIService()
        return self._service

    def __getattr__(self, name):
        return getattr(self._get_service(), name)


openai_service = _OpenAIServiceLazyProxy()