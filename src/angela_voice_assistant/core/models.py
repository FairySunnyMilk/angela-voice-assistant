"""Модели данных фреймворка обработки высказываний."""

from collections.abc import Callable
from dataclasses import dataclass

from .context import ConversationContext


@dataclass(frozen=True)
class Utterance:
    """Распознанное высказывание пользователя.

    Attributes:
        text: Исходный текст.
        normalized_text: Текст после нормализации.
    """

    text: str
    normalized_text: str


@dataclass(frozen=True)
class HandlerConfig:
    """Настройки обработчика.

    Attributes:
        phrases: Фразы активации.
        aliases: Дополнительные фразы активации.
        threshold: Минимальный score совпадения.
        priority: Приоритет при одинаковом score.
        prefixes: Фразы-префиксы с извлечением остатка.
    """

    phrases: tuple[str, ...]
    aliases: tuple[str, ...] = ()
    threshold: float = 0.75
    priority: int = 0
    prefixes: tuple[str, ...] = ()


HandlerCallback = Callable[[ConversationContext], None]


@dataclass(frozen=True)
class RegisteredHandler:
    """Зарегистрированный обработчик.

    Attributes:
        handler_id: Уникальный идентификатор.
        callback: Функция обработчика.
        phrases: Все фразы активации.
        threshold: Минимальный score совпадения.
        priority: Приоритет обработчика.
        prefixes: Фразы-префиксы обработчика.
    """

    handler_id: str
    callback: HandlerCallback
    phrases: tuple[str, ...]
    threshold: float
    priority: int
    prefixes: tuple[str, ...] = ()


@dataclass(frozen=True)
class HandlerMatch:
    """Результат сопоставления текста и обработчика.

    Attributes:
        handler: Сопоставленный обработчик.
        score: Оценка совпадения от 0 до 1.
        matched_phrase: Наиболее подходящая фраза.
        is_prefix: Совпадение было с префиксом.
    """

    handler: RegisteredHandler
    score: float
    matched_phrase: str
    is_prefix: bool = False
