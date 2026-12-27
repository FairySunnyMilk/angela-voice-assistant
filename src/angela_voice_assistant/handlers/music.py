"""Обработчик управления локальной музыкой."""

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance("останови музыку", "пауза", "стоп")
def pause_music(context: ConversationContext) -> None:
    """Приостанавливает музыку.

    Args:
        context: Контекст обработчика.
    """

    try:
        from pygame import mixer
        mixer.music.pause()
    except ImportError:
        context.say("Модуль pygame-ce не установлен.")
        return
    context.say("Музыка на паузе.")


@utterance("продолжи музыку", "продолжи")
def resume_music(context: ConversationContext) -> None:
    """Возобновляет музыку.

    Args:
        context: Контекст обработчика.
    """

    try:
        from pygame import mixer
        mixer.music.unpause()
    except ImportError:
        context.say("Модуль pygame-ce не установлен.")
        return
    context.say("Продолжаю.")
