"""Исключения фреймворка."""


class FrameworkError(Exception):
    """Базовое исключение фреймворка."""


class HandlerRegistrationError(FrameworkError):
    """Ошибка регистрации обработчика."""
