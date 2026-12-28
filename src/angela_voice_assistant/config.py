from pathlib import Path

import sounddevice as sd # type: ignore
from pydantic_settings import BaseSettings


class Config(BaseSettings):
    PATH: str = Path(__file__).resolve().parent.parent.parent # type: ignore

    APPLICATIONS_PATHS: tuple[str, ...] = (
        '/usr/share/applications',
        '~/.local/share/applications',
    )

    ADD_PROGRAMM:dict[str, str] = {'блендер':r'/home/stmac/Документы/blender 3.6/blender-3.6.23-linux-x64/blender'}

    VOSK_MODEL_PATH: str= f"{PATH}/models/vosk-model-small-ru-0.22"
    
    print(f"VOSK_MODEL_PATH: {VOSK_MODEL_PATH}")
    
    VOSK_SAMPLE_RATE: int = 16000
    VOSK_MICROPHONE_NUMBER: int = -1
    
    if VOSK_MICROPHONE_NUMBER == -1:
        VOSK_MICROPHONE_NUMBER = sd.query_devices(device="default")["index"] # type: ignore
    
    LLM_MODEL: str = "lakomoor/vikhr-llama-3.2-1b-instruct:1b"

    CACHE_DIR: str = f"{PATH}/cache"

    # 2D avatar window (Chromium app mode, dimensions in CSS pixels, position in screen pixels).
    AVATAR_ENABLED: bool = True
    AVATAR_BROWSER: str = "chromium"
    AVATAR_MODEL_PATH: str = "/home/stmac/Документы/angela-voice-assistant/src/angela_voice_assistant/2D_avatar/livliv-player/characters/v05/"  # Optional .livliv/.zip package or folder with model.json.
    AVATAR_WINDOW_WIDTH: int = 210
    AVATAR_WINDOW_HEIGHT: int = 260
    AVATAR_WINDOW_BORDERLESS: bool = True
    AVATAR_WINDOW_X: int = 40
    AVATAR_WINDOW_Y: int = 40
    AVATAR_ALWAYS_ON_TOP: bool = True
    AVATAR_MOUSE_TRACKING: bool = True

    VOICE_ASSISTANT_NAME_VARIATIONS: tuple[str, ...] = (
        "ангелла",
        "анджелла",
        "ангела",
        "анджела",
        "анжелла",
        "анжела",
        "анжело",
        "анжелой",
        "от жалость",
        "также она",
        "анджела очка",
        "анжелу осечка",
        "моя дорогая",
        "моя девочка",
        "анджелу осечка",
        "да ласточка",
        "моя заинька",
        "наша заинька",
        "милочка",
        "моя милочка",
        "лапочка",
        "лампочка",
        "моя лапочка",
        "моя лапой",
        "моя душенька",
        "душенька",
        "им душенька",
        "энджела",
        "анжелы",
    )

    SPEED_ANSWER: tuple[str, ...] = (
        "Говорите",
        "Что вы хотели?",
        "Чем могу помочь?",
    )


config = Config()
