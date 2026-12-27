"""Конфигурация мини-фреймворка."""

import os
from dataclasses import dataclass, replace
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Config:
    """Настройки сопоставления высказываний.

    Attributes:
        default_threshold: Порог по умолчанию для обработчиков.
        ambiguity_gap: Допустимый score-разрыв для неоднозначности.
        console_prompt: Приглашение консольного ввода.
        music_path: Каталог с локальной музыкой.
        program_path: Каталог исполняемых приложений.
        llm_model: Имя модели Ollama.
        avatar_enabled: Включить 2D-аватар.
        avatar_browser: Команда браузера.
        avatar_model_path: Путь к модели LivLiv.
        auto_install_models: Устанавливать модели автоматически при запуске.
        vosk_model_path: Путь к модели Vosk.
        vosk_model_url: URL архива модели Vosk.
        silero_auto_install: Инициализировать Silero для загрузки модели.
        input_mode: Режим ввода: voice или console.
        vosk_sample_rate: Частота дискретизации микрофона.
        vosk_microphone_device: Устройство sounddevice или None.
    """

    default_threshold: float = 0.75
    ambiguity_gap: float = 0.05
    console_prompt: str = "> "
    music_path: str = ""
    program_path: str = ""
    llm_model: str = "lakomoor/vikhr-llama-3.2-1b-instruct:1b"
    avatar_enabled: bool = False
    avatar_browser: str = "chromium"
    avatar_model_path: str = ""
    auto_install_models: bool = True
    vosk_model_path: str = str(PROJECT_ROOT / "models" / "vosk-model-small-ru-0.22")
    vosk_model_url: str = "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip"
    silero_auto_install: bool = True
    input_mode: str = "voice"
    vosk_sample_rate: int = 16000
    vosk_microphone_device: int | str | None = None


config = Config()


def load_config() -> Config:
    """Загружает конфигурацию из файла `.env` и переменных окружения.

    Returns:
        Конфигурация приложения с учётом окружения.
    """

    try:
        from dotenv import load_dotenv

        load_dotenv(PROJECT_ROOT / ".env")
    except ImportError:
        pass

    def boolean(name: str, default: bool) -> bool:
        value = os.getenv(name)
        if value is None:
            return default
        return value.casefold() in {"1", "true", "yes", "on"}

    microphone = os.getenv("ANGELA_VOSK_MICROPHONE_DEVICE")
    microphone_value: int | str | None
    if not microphone:
        microphone_value = None
    elif microphone.isdigit():
        microphone_value = int(microphone)
    else:
        microphone_value = microphone

    model_path = os.getenv("ANGELA_VOSK_MODEL_PATH")
    if model_path:
        model_path = str((PROJECT_ROOT / model_path).resolve()) if not Path(model_path).is_absolute() else model_path

    return replace(
        config,
        input_mode=os.getenv("ANGELA_INPUT_MODE", config.input_mode),
        vosk_sample_rate=int(os.getenv("ANGELA_VOSK_SAMPLE_RATE", str(config.vosk_sample_rate))),
        vosk_microphone_device=microphone_value,
        vosk_model_path=model_path or config.vosk_model_path,
        llm_model=os.getenv("ANGELA_LLM_MODEL", config.llm_model),
        auto_install_models=boolean("ANGELA_AUTO_INSTALL_MODELS", config.auto_install_models),
        silero_auto_install=boolean("ANGELA_SILERO_AUTO_INSTALL", config.silero_auto_install),
        avatar_enabled=boolean("ANGELA_AVATAR_ENABLED", config.avatar_enabled),
        avatar_browser=os.getenv("ANGELA_AVATAR_BROWSER", config.avatar_browser),
        avatar_model_path=os.getenv("ANGELA_AVATAR_MODEL_PATH", config.avatar_model_path),
    )
