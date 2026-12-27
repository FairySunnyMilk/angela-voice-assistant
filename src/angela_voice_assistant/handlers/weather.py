"""Обработчик прогноза погоды."""

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance("какая погода", "скажи какая погода", "какая сейчас погода")
def tell_weather(context: ConversationContext) -> None:
    """Получает краткий прогноз с wttr.in.

    Args:
        context: Контекст обработчика.
    """

    try:
        import requests
        response = requests.get(
            "https://wttr.in/?format=%t+%C",
            params={"lang": "ru"},
            timeout=10,
        )
        response.raise_for_status()
        context.say(response.text.strip())
    except (ImportError, OSError):
        context.say("Возникли проблемы с прогнозом погоды.")
