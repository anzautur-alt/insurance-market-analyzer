"""
Pydantic-схемы ответов анализа страхового рынка (промпты v1.0).
"""
from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


AdditionalOptionStatus = Literal["included", "optional", "excluded", "unknown"]


def sum_criterion_scores(criteria) -> Optional[int]:
    total = 0
    for item in criteria:
        if item.score is None:
            return None
        total += item.score
    if total < 0 or total > 10:
        return None
    return total


CriterionScoreValue = Literal[0, 1, 2]


class ScoredCriterion(BaseModel):
    score: Optional[CriterionScoreValue] = None
    reason: str = ""

    @field_validator("score", mode="before")
    @classmethod
    def validate_score_value(cls, value):
        if value is None:
            return None
        if isinstance(value, bool):
            raise ValueError("Оценка критерия не может быть boolean")
        if isinstance(value, str):
            raise ValueError("Оценка критерия не может быть строкой")
        if isinstance(value, float):
            if not value.is_integer():
                raise ValueError("Оценка критерия не может быть дробным числом")
            value = int(value)
        if value not in (0, 1, 2):
            raise ValueError("Оценка критерия должна быть 0, 1, 2 или null")
        return value


class CoverageItem(BaseModel):
    object: str = ""
    insured_amount: Optional[float] = None

    @field_validator("insured_amount", mode="before")
    @classmethod
    def reject_bool_amount(cls, value):
        if isinstance(value, bool):
            raise ValueError("insured_amount не может быть boolean")
        return value


class AdditionalOption(BaseModel):
    name: str = ""
    status: AdditionalOptionStatus = "unknown"


class GeneralConditions(BaseModel):
    """Общие условия продукта без привязки к именованному тарифу (v1.1)."""

    annual_premium: Optional[float] = None
    coverage: List[CoverageItem] = Field(default_factory=list)
    covered_risks: List[str] = Field(default_factory=list)
    additional_options: List[AdditionalOption] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    deductible: Optional[float] = None

    @field_validator("annual_premium", "deductible", mode="before")
    @classmethod
    def reject_bool_money(cls, value):
        if isinstance(value, bool):
            raise ValueError("Денежное поле не может быть boolean")
        return value

    model_config = {"extra": "forbid"}


class InsuranceTariff(BaseModel):
    tariff_name: Optional[str] = None
    annual_premium: Optional[float] = None
    coverage: List[CoverageItem] = Field(default_factory=list)
    covered_risks: List[str] = Field(default_factory=list)
    additional_options: List[AdditionalOption] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    deductible: Optional[float] = None

    @field_validator("annual_premium", "deductible", mode="before")
    @classmethod
    def reject_bool_money(cls, value):
        if isinstance(value, bool):
            raise ValueError("Денежное поле не может быть boolean")
        return value

    model_config = {"extra": "forbid"}


class ProductDetails(BaseModel):
    general_conditions: Optional[GeneralConditions] = None
    tariffs: List[InsuranceTariff] = Field(default_factory=list)

    model_config = {"extra": "forbid"}


class ProductClarityCriteria(BaseModel):
    product_purpose: ScoredCriterion
    price_transparency: ScoredCriterion
    coverage_clarity: ScoredCriterion
    limitations_and_options: ScoredCriterion
    comparison_clarity: ScoredCriterion

    def iter_criteria(self):
        return (
            self.product_purpose,
            self.price_transparency,
            self.coverage_clarity,
            self.limitations_and_options,
            self.comparison_clarity,
        )

    model_config = {"extra": "forbid"}


class VisualStyleCriteria(BaseModel):
    readability: ScoredCriterion
    visual_hierarchy: ScoredCriterion
    color_and_contrast: ScoredCriterion
    layout: ScoredCriterion
    key_elements_visibility: ScoredCriterion

    def iter_criteria(self):
        return (
            self.readability,
            self.visual_hierarchy,
            self.color_and_contrast,
            self.layout,
            self.key_elements_visibility,
        )

    model_config = {"extra": "forbid"}


class CustomerJourneyCriteria(BaseModel):
    tariff_selection_clarity: ScoredCriterion
    call_to_action_visibility: ScoredCriterion
    next_step_clarity: ScoredCriterion
    alternative_channels: ScoredCriterion
    decision_information: ScoredCriterion

    def iter_criteria(self):
        return (
            self.tariff_selection_clarity,
            self.call_to_action_visibility,
            self.next_step_clarity,
            self.alternative_channels,
            self.decision_information,
        )

    model_config = {"extra": "forbid"}


class TextInsuranceAnalysis(BaseModel):
    company_name: Optional[str] = None
    product_name: Optional[str] = None
    property_type: Optional[str] = None
    target_audience: List[str] = Field(default_factory=list)
    product_details: ProductDetails = Field(default_factory=ProductDetails)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    unique_offers: List[str] = Field(default_factory=list)
    marketing_insights: List[str] = Field(default_factory=list)
    product_clarity_score: Optional[int] = None
    product_clarity_criteria: ProductClarityCriteria
    missing_information: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    summary: str = ""

    @model_validator(mode="after")
    def recalc_product_clarity_score(self):
        computed = sum_criterion_scores(self.product_clarity_criteria.iter_criteria())
        object.__setattr__(self, "product_clarity_score", computed)
        return self

    model_config = {"extra": "forbid"}


class ImageInsuranceAnalysis(BaseModel):
    company_name: Optional[str] = None
    product_name: Optional[str] = None
    property_type: Optional[str] = None
    description: str = ""
    product_details: ProductDetails = Field(default_factory=ProductDetails)
    marketing_insights: List[str] = Field(default_factory=list)
    visual_style_score: Optional[int] = None
    visual_style_analysis: str = ""
    visual_style_criteria: VisualStyleCriteria
    product_clarity_score: Optional[int] = None
    product_clarity_criteria: ProductClarityCriteria
    customer_journey_score: Optional[int] = None
    customer_journey_analysis: str = ""
    customer_journey_criteria: CustomerJourneyCriteria
    missing_information: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def recalc_scores(self):
        object.__setattr__(
            self,
            "visual_style_score",
            sum_criterion_scores(self.visual_style_criteria.iter_criteria()),
        )
        object.__setattr__(
            self,
            "product_clarity_score",
            sum_criterion_scores(self.product_clarity_criteria.iter_criteria()),
        )
        object.__setattr__(
            self,
            "customer_journey_score",
            sum_criterion_scores(self.customer_journey_criteria.iter_criteria()),
        )
        return self

    model_config = {"extra": "forbid"}