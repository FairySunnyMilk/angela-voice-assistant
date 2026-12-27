"""Обработчик запуска приложений."""

import os
import subprocess

from angela_voice_assistant.core.context import ConversationContext
from angela_voice_assistant.core.decorators import utterance


@utterance(prefixes=("запусти приложение", "открой приложение", "запусти", "открой"))
def open_program(context: ConversationContext) -> None:
    """Запускает приложение из системного каталога или настроенного пути.

    Args:
        context: Контекст обработчика.
    """

    name = context.postfix.casefold().strip()
    if not name:
        context.say("Не понимаю, какое приложение открыть.")
        return

    program_path = os.environ.get("ANGELA_PROGRAM_PATH", "/usr/bin")
    candidate = os.path.join(program_path, name)
    if not os.path.isfile(candidate) or not os.access(candidate, os.X_OK):
        context.say("Не удалось найти приложение.")
        return

    subprocess.Popen([candidate])
    context.say("Открываю.")
