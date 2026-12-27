"""Реестр обработчиков высказываний."""

import inspect
from types import ModuleType

from .decorators import UTTERANCE_CONFIG_ATTRIBUTE
from .exceptions import HandlerRegistrationError
from .models import HandlerCallback, HandlerConfig, RegisteredHandler


class HandlerRegistry:
    """Хранит обработчики и предоставляет их маршрутизатору."""

    def __init__(self) -> None:
        """Инициализирует пустой реестр."""
        self._handlers: dict[str, RegisteredHandler] = {}

    def register(self, callback: HandlerCallback) -> RegisteredHandler:
        """Регистрирует декорированный обработчик.

        Args:
            callback: Функция обработчика.

        Returns:
            Зарегистрированный обработчик.

        Raises:
            HandlerRegistrationError: Если обработчик не декорирован или ID занят.
        """

        config = getattr(callback, UTTERANCE_CONFIG_ATTRIBUTE, None)
        if not isinstance(config, HandlerConfig):
            raise HandlerRegistrationError(
                f"{callback.__name__} не помечен декоратором utterance"
            )

        handler_id = callback.__name__
        if handler_id in self._handlers:
            raise HandlerRegistrationError(
                f"Обработчик с ID '{handler_id}' уже зарегистрирован"
            )

        handler = RegisteredHandler(
            handler_id=handler_id,
            callback=callback,
            phrases=config.phrases + config.aliases,
            threshold=config.threshold,
            priority=config.priority,
            prefixes=config.prefixes,
        )
        self._handlers[handler_id] = handler
        return handler

    def register_module(self, module: ModuleType) -> None:
        """Регистрирует декорированные функции из модуля.

        Args:
            module: Модуль с обработчиками.
        """

        for _, member in inspect.getmembers(module, inspect.isfunction):
            if hasattr(member, UTTERANCE_CONFIG_ATTRIBUTE):
                self.register(member)

    def handlers(self) -> tuple[RegisteredHandler, ...]:
        """Возвращает все зарегистрированные обработчики.

        Returns:
            Кортеж обработчиков.
        """

        return tuple(self._handlers.values())

    def clear(self) -> None:
        """Удаляет все обработчики из реестра."""

        self._handlers.clear()
