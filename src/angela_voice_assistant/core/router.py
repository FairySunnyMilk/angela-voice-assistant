"""Выбор обработчика для распознанного высказывания."""

from . import matching
from .models import HandlerMatch, RegisteredHandler, Utterance
from .registry import HandlerRegistry


class Router:
    """Выбирает наиболее подходящий обработчик."""

    def __init__(
        self,
        registry: HandlerRegistry,
        ambiguity_gap: float = 0.05,
    ) -> None:
        """Инициализирует маршрутизатор.

        Args:
            registry: Реестр обработчиков.
            ambiguity_gap: Минимальная разница для выбора одного кандидата.
        """

        self.registry = registry
        self.ambiguity_gap = ambiguity_gap

    def route(self, utterance: Utterance) -> HandlerMatch | None:
        """Находит подходящий обработчик.

        Args:
            utterance: Распознанное высказывание.

        Returns:
            Совпадение обработчика или None при отсутствии либо неоднозначности.
        """

        candidates: list[HandlerMatch] = []
        for handler in self.registry.handlers():
            match = self._match_handler(utterance, handler)
            if match is not None:
                candidates.append(match)

        if not candidates:
            return None

        candidates.sort(
            key=lambda item: (item.score, item.handler.priority),
            reverse=True,
        )
        if (
            len(candidates) > 1
            and candidates[0].score - candidates[1].score < self.ambiguity_gap
        ):
            return None

        return candidates[0]

    def _match_handler(
        self,
        utterance: Utterance,
        handler: RegisteredHandler,
    ) -> HandlerMatch | None:
        """Сопоставляет высказывание с одним обработчиком.

        Args:
            utterance: Распознанное высказывание.
            handler: Проверяемый обработчик.

        Returns:
            Совпадение или None.
        """

        best_phrase = handler.phrases[0] if handler.phrases else ""
        best_score = 0.0
        is_prefix = False
        for phrase in handler.phrases:
            phrase_score = matching.score(utterance.normalized_text, phrase)
            if phrase_score > best_score:
                best_score = phrase_score
                best_phrase = phrase

        for phrase in handler.prefixes:
            normalized_phrase = matching.normalize(phrase)
            normalized_text = utterance.normalized_text
            if normalized_text.startswith(normalized_phrase):
                prefix_score = 1.0
            else:
                candidate = normalized_text[: len(normalized_phrase)]
                prefix_score = matching.score(candidate, normalized_phrase)

            if prefix_score >= handler.threshold and prefix_score > best_score:
                best_score = prefix_score
                best_phrase = normalized_phrase
                is_prefix = True

        if best_score < handler.threshold:
            return None

        return HandlerMatch(
            handler=handler,
            score=best_score,
            matched_phrase=best_phrase,
            is_prefix=is_prefix,
        )
