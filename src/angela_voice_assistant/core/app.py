"""Точка композиции мини-фреймворка."""

from collections.abc import Callable
from types import ModuleType

from . import matching
from .context import ConversationContext
from .models import Utterance
from .registry import HandlerRegistry
from .router import Router


class Application:
    """Связывает реестр, маршрутизатор и обработчики."""

    def __init__(
        self,
        registry: HandlerRegistry,
        say_callback: Callable[[str], None] = print,
        ambiguity_gap: float = 0.05,
        fallback_callback: Callable[[str], None] | None = None,
    ) -> None:
        """Инициализирует приложение.

        Args:
            registry: Реестр обработчиков.
            say_callback: Callback для ответов.
            ambiguity_gap: Допуск неоднозначности маршрутизатора.
            fallback_callback: Callback для нераспознанных высказываний.
        """

        self.registry = registry
        self.say_callback = say_callback
        self.fallback_callback = fallback_callback
        self.router = Router(registry, ambiguity_gap=ambiguity_gap)

    def include_modules(self, *modules: ModuleType) -> None:
        """Регистрирует обработчики из модулей.

        Args:
            *modules: Модули с декорированными обработчиками.
        """

        for module in modules:
            self.registry.register_module(module)

    def process(self, text: str) -> bool:
        """Обрабатывает одно текстовое высказывание.

        Args:
            text: Текст пользователя.

        Returns:
            True, если обработчик найден и вызван.
        """

        normalized = matching.normalize(text)
        match = self.router.route(Utterance(text=text, normalized_text=normalized))
        if match is None:
            if self.fallback_callback is not None:
                self.fallback_callback(text)
            return False

        postfix = ""
        if match.is_prefix:
            postfix = normalized[len(matching.normalize(match.matched_phrase)):].strip()
        context = ConversationContext(text, self.say_callback, postfix=postfix)
        match.handler.callback(context)
        return True

    def run_console(self, prompt: str = "> ") -> None:
        """Запускает простой консольный режим.

        Args:
            prompt: Приглашение ввода.
        """

        print("Введите фразу. Для выхода: exit.")
        while True:
            try:
                text = input(prompt).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return

            if text.lower() in {"exit", "выход"}:
                return
            if text:
                self.process(text)
