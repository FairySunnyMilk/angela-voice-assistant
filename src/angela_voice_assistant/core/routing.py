from __future__ import annotations

import inspect
from collections.abc import Callable, Sequence
from typing import Any

from angela_voice_assistant.core import filtration
from angela_voice_assistant.core.filtration import Filter, PrefixesFilter
from angela_voice_assistant.core.utterance import Utterance


class Router:
    """Управляет обработчиками высказываний.

    Attributes:
        filters: Фильтры, которые необходимо пройти высказыванию для
            передачи его в любой из обработчиков роутера.
        handlers: Список обработчиков высказываний.
    """

    __slots__ = ("filters", "handlers",)

    def __init__(self, *filters: Filter) -> None:
        """Инициализизирует `Router`.
        
        Args:
            filters: Фильтры, которые необходимо пройти высказыванию для
                передачи его в любой из обработчиков.
        """
        self.filters = list(filters)
        self.handlers: list[Handler] = []

    def call_appropriate_handler(self, utterance: Utterance) -> bool:
        """Вызывает подходящий обработчик для высказывания `utterance`.

        Если указанное высказывание проходит фильтры роутера, то будет вызван
        первый обработчик, фильтры которого пройдет указанное высказывание.

        Args:
            utterance: Высказывание, для которого подбирается обработчик.

        Returns:
            `True`, если обработчик был вызван, `False` если нет.
        """
        if filtration.is_utterance_pass_filters(utterance, self.filters):
            for handler in self.handlers:
                called = handler.call(utterance)

                if called:
                    return True

        return False

    def on_utterance(
        self,
        *strings_and_filters: str | Filter,
        templates_as_prefixes: bool = False,
    ) -> Callable[..., Any]:
        """Регистрирует новый обработчик высказываний.

        Args:
            strings_and_filters: Последовательность строк и/или фильтров,
                определяющих условия вызова обработичка. Строки преобразуются к
                `TemplatesFilter`.
            templates_as_prefixes: Если `True`, то все фильтры типа
                `TemplatesFilter` будут преообразованы к `PrefixesFilter`.
        
        Returns:
            Функция, к которой применяется декоратор без изменений.
        """
        def decorator(function: Callable[..., Any]) -> Callable[..., Any]:
            self.register_handler(
                function,
                strings_and_filters,
                templates_as_prefixes=templates_as_prefixes
            )
            return function

        return decorator

    def register_handler(
        self,
        function: Callable[..., Any],
        strings_and_filters: Sequence[str | Filter],
        templates_as_prefixes: bool = False,
    ) -> None:
        """Регистрирует новый обработчик высказываний.

        Args:
            function: Функция, вызываемая при прохождении фильтров обработчика.
            strings_and_filters: Последовательность строк и/или фильтров,
                определяющих условия вызова обработичка. Строки преобразуются к
                `TemplatesFilter`.
            templates_as_prefixes: Если `True`, то все фильтры типа
                `TemplatesFilter` будут преообразованы к `PrefixesFilter`.
        """
        filters = filtration.strings_and_filters_to_filters(strings_and_filters)

        if templates_as_prefixes:
            filters = filtration.templates_filters_to_prefixes_filters(filters)

        self.handlers.append(Handler(function, filters))

    def include_routers(self, *routers: Router) -> None:
        """
        Объединяет роутер с указанными роутерами.

        Добавляет все обработчики и фильтры каждого из роутеров,
        к обработчикам и фильтрам этого роутера.

        Args:
            routers: Роутеры для объединения.
        """
        for router in routers:
            for handler in router.handlers:
                self.handlers.append(handler)

            for filter in router.filters:
                self.filters.append(filter)


class Handler:
    __slots__ = ("filters", "function",)

    def __init__(
        self,
        function: Callable[..., Any],
        filters: list[Filter],
    ) -> None:
        self.function = function
        self.filters = filters

    def call(self, utterance: Utterance) -> bool:
        for filter_ in self.filters:
            if filter_.is_utterance_pass(utterance):
                passed_parameters = self.get_passed_parameters(
                    filter_,
                    utterance,
                )

                self.function(**passed_parameters)
                return True

        return False
    
    def get_passed_parameters(
        self,
        filter_: Filter,
        utterance: Utterance,
    ) -> dict[str, Any]:
        expected_parameters = self.get_expected_parameters()
        passed_parameters: dict[str, Any] = {}

        if "postfix" in expected_parameters and isinstance(filter_, PrefixesFilter):
            prefix = filter_.find_matching_prefix(utterance)

            if prefix:
                passed_parameters["postfix"] = utterance.get_postfix(prefix.text)

        return passed_parameters

    def get_expected_parameters(self) -> tuple[str, ...]:
        """Возвращает параметры, которые требует `self.function`.

        Returns:
            Кортеж параметров.
        """
        return tuple(inspect.signature(self.function).parameters)
