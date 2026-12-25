from angela_voice_assistant.core.routing import Router
from angela_voice_assistant.modules.open_program import open
from angela_voice_assistant.instances import tts


op_pr_router = Router()

O = open()

@op_pr_router.on_utterance(
    "запусти приложение",
    "открой приложение",
    "запусти",
    "включи",
    "открой",
    templates_as_prefixes=True,
)
def open_program(postfix: str) -> None:
    postfix = postfix.strip()

    reserved_prefixes = (
        "музык",
        "музыку",
        "трек",
        "пауза",
        "погода",
        "таймер",
    )

    if postfix.casefold().startswith(reserved_prefixes):
        return

    if not postfix:
        tts.to_voice("Не понимаю, какое приложение открыть")
        return

    if O.start_program(postfix):
        tts.to_voice("Открываю")
    else:
        tts.to_voice("Не удалось найти приложение")