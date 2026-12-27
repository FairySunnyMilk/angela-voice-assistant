"""Обработчик таймера."""

import re
import threading

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


def _parse_seconds(text: str) -> int | None:
    """Разбирает простые указания длительности таймера.

    Args:
        text: Остаток фразы таймера.

    Returns:
        Длительность в секундах или None.
    """

    match = re.search(r"(\d+)\s*(сек|мин)", text)
    if match is None:
        words = {"пять": 5, "десять": 10, "пятнадцать": 15, "тридцать": 30}
        for word, seconds in words.items():
            if word in text:
                return seconds * (60 if "минут" in text else 1)
        return None

    value = int(match.group(1))
    return value * (60 if match.group(2).startswith("мин") else 1)


@utterance(prefixes=("поставь таймер", "запусти таймер", "таймер"))
def set_timer(context: ConversationContext) -> None:
    """Запускает таймер по простой длительности.

    Args:
        context: Контекст обработчика.
    """

    seconds = _parse_seconds(context.postfix)
    if seconds is None:
        context.say("Не поняла длительность таймера.")
        return

    context.say(f"Таймер на {seconds} секунд запущен.")
    threading.Timer(seconds, context.say, args=("Таймер остановлен.",)).start()
