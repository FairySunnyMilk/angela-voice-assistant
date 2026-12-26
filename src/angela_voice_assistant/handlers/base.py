import time
import webbrowser

from angela_voice_assistant.core.routing import Router
from angela_voice_assistant.handlers.local_music import local_music
from angela_voice_assistant.handlers.timer import off_timer
from angela_voice_assistant.instances import assistant, tts

base_router = Router()


@base_router.on_utterance("сколько времени", "который час")
def tell_time() -> None:
    tts.to_voice(str(time.strftime("%H часов %M минут")))


@base_router.on_utterance(
    "посмотри в интернете", 
    "найди в интернете", 
    "загугли", 
    "найди в поисковике", 
    "за гугле",
    templates_as_prefixes=True,
)
def search_in_internet(postfix: str) -> None:
    webbrowser.open_new(f"https://www.google.com/search?client=firefox-b-d&channel=entpr&q={postfix}")


@base_router.on_utterance(
    "выключись", 
    "отключись", 
    "заверши работу", 
    "выход", 
    "закройся", 
    "прекрати работу", 
    "завершить работу", 
    "заверши работа", 
    "завершила работу", 
    "завершил работу",
    "завершена работа",
)
def off_assistant() -> None:
    assistant.tts.to_voice("Завершаю работу")
    assistant.is_working = False
    tts.listening.clear()
    off_timer()
    local_music.off_music()
    assistant.local_llm.close_model()

    if assistant.tts.avatar_client is not None:
        assistant.tts.avatar_client.close()
