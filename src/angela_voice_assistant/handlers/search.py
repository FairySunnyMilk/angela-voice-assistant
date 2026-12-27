"""Обработчики поиска в интернете."""

import webbrowser

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance(
    prefixes=("найди в интернете", "посмотри в интернете", "загугли"),
)
def search_in_internet(context: ConversationContext) -> None:
    """Открывает поиск с остатком фразы.

    Args:
        context: Контекст обработчика.
    """

    query = context.postfix
    if not query:
        context.say("Что нужно найти?")
        return
    webbrowser.open_new(
        "https://www.google.com/search?q=" + query.replace(" ", "+")
    )
    context.say("Открываю поиск.")
