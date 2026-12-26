import os
import threading
from pathlib import Path
from typing import Protocol

import sounddevice # type: ignore
import soundfile # type: ignore
from silero_tts.silero_tts import SileroTTS # type: ignore

from angela_voice_assistant.core import utils


class AvatarOutput(Protocol):
    def say(
        self,
        audio_path: str | Path,
        text: str = "",
        *,
        wait: bool = True,
        timeout: float = 120,
    ) -> None: ...


class TTS:
    __slots__ = ("listening", "tts", "avatar_client")

    def __init__(self, avatar_client: AvatarOutput | None = None) -> None:
        self.listening = threading.Event()
        self.listening.set()
        self.avatar_client = avatar_client

        self.tts = SileroTTS(
            model_id="v5_ru",
            language="ru",
            speaker="baya",
            sample_rate=8000,
            device="cpu",
        )

    def set_avatar_client(self, avatar_client: AvatarOutput | None) -> None:
        """Use a browser avatar for subsequent TTS playback, or restore local audio."""
        self.avatar_client = avatar_client

    def to_voice(self, text: str) -> None:
        """Воспроизводит переданный текст.

        Args:
            text: Текст для воспроизведения.
        """
        self.listening.clear()
        
        try:
            filename = utils.generate_cached_speech_filename(text)
        
            if not os.path.exists(filename):
                self.tts.tts(text=text, output_file=filename) # type: ignore

            if self.avatar_client is not None:
                try:
                    self.avatar_client.say(filename, text=text, wait=True)
                    return
                except TimeoutError as error:
                    print(f"Не дождались окончания воспроизведения 2D-аватара: {error}")
                    return
                except Exception as error:
                    print(f"Не удалось передать речь 2D-аватару, использую обычный вывод: {error}")

            data, sample_rate = soundfile.read(filename)
        
            sounddevice.play(data, sample_rate) # type: ignore
            sounddevice.wait()
        finally:
            self.listening.set()
