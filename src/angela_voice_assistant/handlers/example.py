"""Пример обработчика высказывания."""

from datetime import UTC, datetime

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance("который час", aliases=("сколько времени",))
def tell_time(context: ConversationContext) -> None:
    """Сообщает текущее время.

    Args:
        context: Контекст обработчика.
    """

    now = datetime.now(UTC)
    context.say(f"Сейчас {now.hour}:{now.minute:02d}.")
