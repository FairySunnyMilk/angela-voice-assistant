"""Консольный запуск Анджеллы."""

import atexit
import importlib
import os
import tempfile
import uuid
from pathlib import Path

from loguru import logger

from angela_voice_assistant.adapters.model_manager import ensure_models
from angela_voice_assistant.adapters.ollama_llm import LocalLLM
from angela_voice_assistant.adapters.torch_tts import TorchTTS
from angela_voice_assistant.adapters.vosk_recognizer import VoskRecognizer
from angela_voice_assistant.config import load_config
from angela_voice_assistant.core.app import Application
from angela_voice_assistant.core.registry import HandlerRegistry
from angela_voice_assistant.handlers import (
    example,
    music,
    open_program,
    search,
    small_talk,
    timer,
    weather,
    wiki,
)
from angela_voice_assistant.logging import setup_logging


def main() -> None:
    """Запускает консольный режим с примером обработчика.

    Возвращаемое значение отсутствует.
    """

    setup_logging()
    logger.info("Запуск голосового ассистента")
    config = load_config()

    if config.auto_install_models and os.getenv(
        "ANGELA_SKIP_MODEL_INSTALL"
    ) != "1":
        ensure_models(
            vosk_model_path=config.vosk_model_path,
            vosk_model_url=config.vosk_model_url,
            ollama_model=config.llm_model,
            install_silero=config.silero_auto_install,
        )

    avatar_client = None
    if config.avatar_enabled:
        avatar_module = importlib.import_module(
            "angela_voice_assistant.2D_avatar.client"
        )
        avatar_client = avatar_module.AvatarClient(
            browser=config.avatar_browser,
            avatar_only=True,
            model_path=config.avatar_model_path or None,
        )
        atexit.register(avatar_client.close)

    tts_engine: TorchTTS | None = None

    def say(text: str) -> None:
        """Печатает ответ и озвучивает его через Silero TTS.

        Args:
            text: Текст ответа.
        """

        print(text)
        nonlocal tts_engine
        try:
            if tts_engine is None:
                tts_engine = TorchTTS()
            output = Path(tempfile.gettempdir()) / f"angela-{uuid.uuid4().hex}.wav"
            tts_engine.synthesize(text, output)

            if avatar_client is not None:
                avatar_client.say(output, text=text, wait=True)
            else:
                try:
                    import sounddevice
                    import soundfile
                except ImportError as error:
                    raise RuntimeError(
                        "Для воспроизведения нужны sounddevice и soundfile"
                    ) from error

                audio, sample_rate = soundfile.read(output, dtype="float32")
                sounddevice.play(audio, sample_rate)
                sounddevice.wait()
        except (ImportError, OSError, RuntimeError) as error:
            logger.exception("Не удалось озвучить ответ: {}", error)
        finally:
            if "output" in locals():
                output.unlink(missing_ok=True)

    registry = HandlerRegistry()
    llm = LocalLLM(config.llm_model)
    application = Application(
        registry,
        ambiguity_gap=config.ambiguity_gap,
        say_callback=say,
        fallback_callback=lambda text: say(llm.generate(text)),
    )
    application.include_modules(
        example,
        music,
        open_program,
        search,
        small_talk,
        timer,
        weather,
        wiki,
    )
    input_mode = config.input_mode
    if input_mode == "console":
        application.run_console(prompt=config.console_prompt)
        return

    recognizer = VoskRecognizer(
        model_path=config.vosk_model_path,
        sample_rate=config.vosk_sample_rate,
    )
    try:
        recognizer.run_microphone(
            application.process,
            sample_rate=config.vosk_sample_rate,
            device=config.vosk_microphone_device,
        )
    except (KeyboardInterrupt, EOFError):
        logger.info("Остановка.")


if __name__ == "__main__":
    main()