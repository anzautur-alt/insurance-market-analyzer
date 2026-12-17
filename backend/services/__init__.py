from .history_service import HistoryService
from .parser_service import ParserService

__all__ = ["HistoryService", "ParserService", "OpenAIService"]


def __getattr__(name):
    if name == "OpenAIService":
        from .openai_service import OpenAIService
        return OpenAIService
    raise AttributeError(name)