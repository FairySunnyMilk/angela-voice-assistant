"""Минимальный фреймворк обработки высказываний."""

from .app import Application
from .decorators import utterance
from .registry import HandlerRegistry

__all__ = ["Application", "HandlerRegistry", "utterance"]
