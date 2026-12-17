"""
Pydantic схемы для API
"""
from datetime import datetime
from typing import Optional, List, Union

from pydantic import BaseModel, Field

from backend.models.insurance_schemas import (
    TextInsuranceAnalysis,
    ImageInsuranceAnalysis,
)


# === Запросы ===

class TextAnalysisRequest(BaseModel):
    """Запрос на анализ текста"""
    text: str = Field(..., min_length=10, description="Текст для анализа")


class ParseDemoRequest(BaseModel):
    """Запрос на парсинг URL"""
    url: str = Field(..., description="URL для парсинга")


# === Ответы ===

# Обратная совместимость имён
CompetitorAnalysis = TextInsuranceAnalysis
ImageAnalysis = ImageInsuranceAnalysis

AnalysisResult = Union[TextInsuranceAnalysis, ImageInsuranceAnalysis]


class ParsedContent(BaseModel):
    """Результат парсинга страницы"""
    url: str
    title: Optional[str] = None
    h1: Optional[str] = None
    first_paragraph: Optional[str] = None
    analysis: Optional[AnalysisResult] = None
    error: Optional[str] = None


class TextAnalysisResponse(BaseModel):
    """Ответ на анализ текста"""
    success: bool
    analysis: Optional[TextInsuranceAnalysis] = None
    error: Optional[str] = None


class ImageAnalysisResponse(BaseModel):
    """Ответ на анализ изображения"""
    success: bool
    analysis: Optional[ImageInsuranceAnalysis] = None
    error: Optional[str] = None


class ParseDemoResponse(BaseModel):
    """Ответ на парсинг"""
    success: bool
    data: Optional[ParsedContent] = None
    error: Optional[str] = None


# === История ===

class HistoryItem(BaseModel):
    """Элемент истории"""
    id: str
    timestamp: datetime
    request_type: str  # "text", "image", "parse"
    request_summary: str
    response_summary: str


class HistoryResponse(BaseModel):
    """Ответ со списком истории"""
    items: List[HistoryItem]
    total: int


def analysis_response_summary(analysis: AnalysisResult) -> str:
    """Краткая строка для history.json без изменения формата файла."""
    if isinstance(analysis, TextInsuranceAnalysis):
        if analysis.summary:
            return analysis.summary[:500]
        parts = [p for p in (analysis.company_name, analysis.product_name) if p]
        return " — ".join(parts)[:500] if parts else "Анализ текста"
    if isinstance(analysis, ImageInsuranceAnalysis):
        if analysis.description:
            return analysis.description[:500]
        parts = [p for p in (analysis.company_name, analysis.product_name) if p]
        return " — ".join(parts)[:500] if parts else "Анализ изображения"
    return "Анализ"