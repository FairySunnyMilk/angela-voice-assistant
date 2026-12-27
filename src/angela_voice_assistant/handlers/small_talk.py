"""Готовые ответы на простые высказывания."""

import random

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance

ANSWERS: dict[tuple[str, ...], tuple[str, ...]] = {
    ("привет", "здравствуй"): ("Привет, чем могу помочь?", "Здравствуйте."),
    ("как дела", "как настроение"): ("Спасибо, всё отлично.", "Всё хорошо."),
    ("спасибо", "благодарю"): ("Не за что.", "Всегда рада помочь."),
    ("до свидания", "пока"): ("До свидания.", "Пока, хорошего дня."),
    ("ты меня слышишь", "ты работаешь"): ("Да, я вас слышу.", "Да, я здесь."),
    ("кто ты", "что ты такое"): ("Я голосовой помощник Анджелла.", "Я Анджелла, ваш виртуальный помощник."),
    ("расскажи шутку", "пошути"): ("Почему программисты путают Хэллоуин и Рождество? Потому что OCT 31 == DEC 25.",),
}


@utterance(*[phrase for phrases in ANSWERS for phrase in phrases])
def small_talk(context: ConversationContext) -> None:
    """Отвечает одним из готовых вариантов.

    Args:
        context: Контекст обработчика.
    """

    text = context.text.casefold().strip()
    for phrases, answers in ANSWERS.items():
        if text in phrases:
            context.say(random.choice(answers))
            return
    context.say("Мне приятно общаться.")
