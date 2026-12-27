"""Декораторы обработчиков высказываний."""

from collections.abc import Callable
from typing import cast

from .models import HandlerCallback, HandlerConfig

UTTERANCE_CONFIG_ATTRIBUTE = "_utterance_config"


def utterance(
    *phrases: str,
    aliases: tuple[str, ...] = (),
    threshold: float = 0.75,
    priority: int = 0,
    prefixes: tuple[str, ...] = (),
) -> Callable[[HandlerCallback], HandlerCallback]:
    """Помечает функцию как обработчик фраз активации.

    Args:
        *phrases: Основные фразы активации.
        aliases: Дополнительные фразы активации.
        threshold: Минимальный score совпадения.
        priority: Приоритет обработчика.
        prefixes: Фразы-префиксы с извлечением остатка.

    Returns:
        Декоратор обработчика.

    Raises:
        ValueError: Если не указана ни одна фраза.
    """

    if not phrases and not prefixes:
        raise ValueError("Нужно указать хотя бы одну фразу активации")

    def decorate(callback: HandlerCallback) -> HandlerCallback:
        """Добавляет настройки обработчика к функции.

        Args:
            callback: Функция обработчика.

        Returns:
            Та же функция с метаданными.
        """

        setattr(
            callback,
            UTTERANCE_CONFIG_ATTRIBUTE,
            HandlerConfig(
                phrases=phrases,
                aliases=aliases,
                threshold=threshold,
                priority=priority,
                prefixes=prefixes,
            ),
        )
        return cast(HandlerCallback, callback)

    return decorate
