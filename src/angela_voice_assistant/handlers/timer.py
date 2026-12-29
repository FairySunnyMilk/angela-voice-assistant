import time
from queue import Queue

from Levenshtein import distance

from angela_voice_assistant.core.routing import Router
from angela_voice_assistant.instances import assistant, tts
from angela_voice_assistant.time_fraze import dict_time #type: ignore

timer_router = Router()

q_timer = Queue() #type: ignore


@assistant.server_utterance()
def run_server() -> None:
    while True:
        command = str(q_timer.get()) #type: ignore
        
        if command == "-1":
            break
        if command.isdigit():
            tts.to_voice('Таймер запущен')
            time.sleep(int(command))
            tts.to_voice("Таймер остановлен")


def get_time_from_str(postfix: str) -> int:
    for lt, it in dict_time.items(): 
        if any([distance(postfix, h) < 2 for h in lt]):
            return it
    
    return 0


@timer_router.on_utterance(
    "таймер",
    "поставь таймер",
    "запусти таймер",
    templates_as_prefixes=True,
)
def on_timer(postfix: str) -> None:
    text_time = get_time_from_str(postfix)
    q_timer.put(str(text_time))


def off_timer() -> None:
    q_timer.put("-1")
