"""Адаптер распознавания речи Vosk."""

import json
from collections.abc import Callable, Iterator

from loguru import logger


class VoskRecognizer:
    """Итератор финальных результатов распознавания Vosk."""

    def __init__(self, model_path: str, sample_rate: int = 16000) -> None:
        """Инициализирует распознаватель.

        Args:
            model_path: Путь к модели Vosk.
            sample_rate: Частота дискретизации.
        """

        try:
            from vosk import KaldiRecognizer, Model
        except ImportError as error:
            raise RuntimeError("Модуль vosk не установлен.") from error

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, sample_rate)

    def accept_audio(self, audio: bytes) -> Iterator[str]:
        """Принимает блок аудио и возвращает финальные текстовые результаты.

        Args:
            audio: PCM-аудио int16.

        Yields:
            Финально распознанный текст.
        """

        if self.recognizer.AcceptWaveform(audio):
            result = json.loads(self.recognizer.Result())
            text = str(result.get("text", "")).strip()
            if text:
                yield text

    def run_microphone(
        self,
        on_text: Callable[[str], None],
        *,
        sample_rate: int = 16000,
        device: int | str | None = None,
        blocksize: int = 8000,
    ) -> None:
        """Распознаёт речь с микрофона до остановки приложения.

        Args:
            on_text: Callback финального распознанного текста.
            sample_rate: Частота дискретизации аудио.
            device: Устройство sounddevice или None для устройства по умолчанию.
            blocksize: Размер блока аудио.

        Raises:
            RuntimeError: Если sounddevice недоступен.
        """

        try:
            import sounddevice
        except ImportError as error:
            raise RuntimeError("Модуль sounddevice не установлен.") from error

        logger.info("Анджелла слушает...")
        with sounddevice.RawInputStream(
            samplerate=sample_rate,
            blocksize=blocksize,
            dtype="int16",
            channels=1,
            device=device,
        ) as stream:
            while True:
                audio, overflowed = stream.read(blocksize)
                if overflowed:
                    logger.warning("Буфер микрофона переполнен.")
                for text in self.accept_audio(bytes(audio)):
                    logger.info("Распознанное высказывание: {}", text)
                    on_text(text)
