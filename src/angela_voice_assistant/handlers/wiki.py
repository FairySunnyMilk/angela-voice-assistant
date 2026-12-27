"""Обработчик запросов к русской Википедии."""

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance(prefixes=("расскажи о", "кто такой", "что такое", "поведай о"))
def search_wikipedia(context: ConversationContext) -> None:
    """Ищет краткое описание статьи.

    Args:
        context: Контекст обработчика.
    """

    question = context.postfix.strip()
    if not question:
        context.say("Уточните тему.")
        return

    try:
        import wikipediaapi
        wiki = wikipediaapi.Wikipedia(
            user_agent="AngelaVoiceAssistant/1.0",
            language="ru",
        )
        page = wiki.page(question)
        if not page.exists():
            context.say("Я не нашла информацию по вашему запросу.")
            return
        context.say(page.summary.split("\n")[0])
    except ImportError:
        context.say("Модуль Википедия не установлен.")
