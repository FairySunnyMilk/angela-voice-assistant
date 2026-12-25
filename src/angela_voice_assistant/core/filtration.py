from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from angela_voice_assistant.core.utterance import Utterance


class Filter(Protocol):
    """Используется для проверки соответствия входного высказывания условиям
    фильтра через метод `is_utterance_pass()`.
    """

    def is_utterance_pass(self, utterance: Utterance) -> bool:
        """Проверяет, соответствует ли переданное высказывание условиям
        фильтра.
        
        Args:
            utterance: Высказывание для проверки.
        
        Returns:
            `True` если высказывание соответствует условия фильтра, `False`
                если нет.
        """
        ...


class TemplatesFilter:
    """Проверяет, соответствует ли входное высказывание любому из заданных
    шаблонов.

    Attributes:
        templates: Шаблоны, среди которых происходит поиск шаблона
            соответствующего входному высказыванию.
    """

    __slots__ = ("templates",)

    def __init__(self, templates: Sequence[Utterance]) -> None:
        """Инициализирует `TemplatesFilter`.

        Args:
            templates: Шаблоны, среди которых происходит поиск шаблона
                соответствующего входному высказыванию.
        """
        self.templates = templates

    def is_utterance_pass(self, utterance: Utterance) -> bool:
        return bool(self.find_matching_template(utterance))

    def find_matching_template(self, utterance: Utterance) -> Utterance | None:
        """Находит шаблон, которому соответствует переданное высказывание.

        Args:
            utterance: Высказывание, для которого подбирается шаблон.
        
        Returns:
            Шаблон, которому соответствует переданное высказывание, или `None`
                если такого не найдено.
        """
        for template in self.templates:
            if utterance.match(template):
                return template

        return None


class PrefixesFilter:
    """Проверяет, начинается ли входное высказывание с любого из заданных
    префиксов.

    Attributes:
        prefixes: Префиксы, среди которых происходит поиск префикса, с которого
            начинается входное высказывание.
    """

    __slots__ = ("prefixes",)

    def __init__(self, prefixes: Sequence[Utterance]) -> None:
        """Инициализирует `PrefixesFilter`.

        Args:
            prefixes: Префиксы, среди которых происходит поиск префикса, с
                которого начинается входное высказывание.
        """
        self.prefixes = prefixes

    def is_utterance_pass(self, utterance: Utterance) -> bool:
        return bool(self.find_matching_prefix(utterance))

    def find_matching_prefix(self, utterance: Utterance) -> Utterance | None:
        """Находит префикс, с которого начинается переданное высказывание.

        Args:
            utterance: Высказывание, для которого подбирается префикс, с
                которого оно должно начинаться.
        
        Returns:
            Префикс, с которого начинается переданное высказывание, или `None`
                если такого не найдено.
        """

        matching: Utterance | None = None

        for prefix in sorted(self.prefixes, key=lambda item: len(item.text), reverse=True):
            if utterance.startswith(prefix):
                if matching is None or len(prefix.text) > len(matching.text):
                    matching = prefix

        return matching


class AssistantAddressFilter:
    """Проверяет, адресовано ли входное высказывание ассистенту.

    Для этого смотрит, является ли первое слово входного высказывания вариацией
    имени ассистента.

    Attributes:
        assistant_name_variation: Вариации имени ассистента.
    """

    __slots__ = ("assistant_name_variation",)

    FIRST_WORD_INDEX = 0

    def __init__(self, assistant_name_variation: tuple[str, ...]) -> None:
        """Инициализирует `AssistantAddressFilter`.

        Args:
            assistant_name_variation: Вариации имени ассистента.
        """
        self.assistant_name_variation = tuple(
                                                sorted(
                                                    (variation.casefold().strip()
                                                    for variation in assistant_name_variation),
                                                    key=len,
                                                    reverse=True,
                                                )
                                            )

    def is_utterance_pass(self, utterance: Utterance) -> bool:
        return self._contain_call_to_assistant(utterance)

    def _contain_call_to_assistant(self, utterance: Utterance) -> bool:
        """Проверяет, является ли первое слово переданного высказывания
        вариацией имени ассистента.

        Args:
            utterance: Высказывание, в котром проверяется первое слово.
        
        Returns:
            `True`, если первое слово является вариацией имени ассистента,
                `False` если не является.
        """
        text = " ".join(utterance.text.casefold().strip().split())

        for variation in self.assistant_name_variation:
            if text == variation:
                return True

            if text.startswith(variation + " "):
                return True

        return False


class NotEmptyFilter:
    """Проверяет, является ли входное высказывание не пустым."""

    def is_utterance_pass(self, utterance: Utterance) -> bool:
        return bool(utterance.text)


def is_utterance_pass_filters(
    utterance: Utterance,
    filters: Sequence[Filter],
) -> bool:
    """Проверяет, проходит ли переданное высказывание одновременно все
    указанные фильтры.

    Args:
        utterance: Высказывание, проверяемое на прохождение фильтрами.
        filters: Последовательность фильтров, необходимых для прохождения.

    Returns:
        `True`, если высказывание проходит все фильтры, `False` если не
            проходит хотя бы один фильтр.
    """
    return all(filter.is_utterance_pass(utterance) for filter in filters)


def strings_and_filters_to_filters(
    strings_and_filters: Sequence[str | Filter],
) -> list[Filter]:
    templates: list[Utterance] = []
    filters: list[Filter] = []

    for string_or_filter in strings_and_filters:
        if isinstance(string_or_filter, str):
            templates.append(Utterance(string_or_filter))
        else:
            filters.append(string_or_filter)

    filters.append(TemplatesFilter(templates))

    return filters


# def template_filters_as_prefix_filters(
#     filters: Sequence[Filter],
# ) -> list[Filter]:
#     """Создаёт список фильтров на основе переданной последовательности, где
#     все элементы типа `TemplateFilter` преобразованы к типу `PrefixFilter`.

#     Args:
#         filters: Последовательность фильтров, фильтры которой преобразуются.
    
#     Returns:
#         Список фильтров, на основе переданной последовательности, с
#             преобразованными фильтрами.
#     """
#     transformed_filters: list[Filter] = []

#     for filter in filters:
#         if isinstance(filter, TemplateFilter):
#             transformed_filters.append(PrefixFilter(prefix=filter.template))
#         else:
#             transformed_filters.append(filter)

#     return transformed_filters


def templates_filters_to_prefixes_filters(
    filters: Sequence[Filter],
) -> list[Filter]:
    transformed_filters: list[Filter] = []

    for filter in filters:
        if isinstance(filter, TemplatesFilter):
            transformed_filters.append(PrefixesFilter(filter.templates))
        else:
            transformed_filters.append(filter)
    
    return transformed_filters
