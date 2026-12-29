from __future__ import annotations

import json
import random
import threading
from collections.abc import Callable
from queue import Empty, Queue
from threading import Thread
from typing import Any

import Levenshtein
import sounddevice # type: ignore
from vosk import KaldiRecognizer, Model # type: ignore

from angela_voice_assistant.config import config
from angela_voice_assistant.core.filtration import (
    AssistantAddressFilter,
    Filter,
    NotEmptyFilter,
    is_utterance_pass_filters,
)
from angela_voice_assistant.core.routing import Router
from angela_voice_assistant.core.tts import TTS
from angela_voice_assistant.core.utterance import Utterance
from angela_voice_assistant.modules.local_llm import LocalLLM


class VoiceAssistant(Router):
    """Предоставляет интерфейс для распознования и воспроизведения речи."""

    def __init__(self, tts: TTS, local_llm: LocalLLM, *filters: Filter) -> None:
        super().__init__(*filters)
        self.tts = tts
        self.local_llm = local_llm
        self.vosk_model = Model(config.VOSK_MODEL_PATH)
        self.utterances: Queue[Utterance] = Queue()
        self.questions_for_llm: Queue[str] = Queue()

        self.server_utterance_handlers: list[threading.Thread] = []

        self.answers: dict[tuple[str, ...], tuple[str, ...]] | None = None

        self.is_working = True

    def recognize_speech(self) -> None:
        """Запускает цикл распознования речи, который добавляет распознанное
        выражение в очередь.
        """
        audio_queue: Queue[bytes] = Queue()
        recognizer = KaldiRecognizer(
            self.vosk_model,
            config.VOSK_SAMPLE_RATE,
        )

        def audio_callback(indata, frames, time, status): # type: ignore
            if status:
                print(status) # type: ignore
            audio_queue.put(bytes(indata)) # type: ignore

        with sounddevice.RawInputStream(
            device=config.VOSK_MICROPHONE_NUMBER,
            samplerate=config.VOSK_SAMPLE_RATE,
            blocksize=8000,
            dtype="int16",
            channels=1,
            callback=audio_callback,
        ):
            while self.is_working:
                self.tts.listening.wait()

                try:
                    raw_data = audio_queue.get(timeout=0.1)
                except Empty:
                    continue

                if recognizer.AcceptWaveform(raw_data): # type: ignore
                    utterance_text = json.loads(
                        recognizer.Result() # type: ignore
                    ).get("text", "")
                    utterance = Utterance(utterance_text)

                    print("Распознанное выражение:", utterance.text)
                    self.utterances.put(utterance)

    def process_utterances(self) -> None:
        """Запускает цикл обработки распознанных высказваний."""
        while self.is_working:
            try:
                utterance = self.utterances.get(timeout=0.1)
            except Empty:
                continue

            address_filters = tuple(
                filter_
                for filter_ in self.filters
                if isinstance(filter_, (AssistantAddressFilter, NotEmptyFilter))
            )

            if not is_utterance_pass_filters(utterance, address_filters):
                continue

            utterance.text = " ".join(utterance.text.casefold().strip().split())

            utterance.remove_address(config.VOICE_ASSISTANT_NAME_VARIATIONS)

            if not utterance.text:
                continue

            replied = self.reply_with_answers(utterance)

            if not replied:
                handler_called = self.call_appropriate_handler(utterance)

                if not handler_called:
                    self.reply_with_llm(utterance)

    def process_server_modules(self) -> None:
        """Start modules serve."""
        for mod_serv in self.server_utterance_handlers:
            try:
                mod_serv.start()
            except Exception as e:
                print(f'Не удалось запустить сервер для модуля {mod_serv.name} - ошибка {e}')
        for mod_serv in self.server_utterance_handlers:
            try:
                mod_serv.join()
            except:
                pass

    def reply_with_llm(self, utterance: Utterance) -> None:
        text = utterance.text.casefold().strip()
        self.questions_for_llm.put(text)
    
    def run_server(self) -> None:
        while self.is_working:
            try:
                text = self.questions_for_llm.get(timeout=0.1)
            except Empty:
                continue
            
            self.tts.to_voice(self.local_llm.generate(prompt=text))

    def reply_with_answers(self, utterance: Utterance) -> bool:
        text = utterance.text.casefold().strip()

        if self.answers:
            for q, a in self.answers.items():
                if any(Levenshtein.distance(question, text) < 2 for question in q):
                    self.tts.to_voice(random.choice(a))
                    return True

        return False

    def server_utterance(self) -> Callable[..., Any]:
        """Start server for your module"""
        def decorator(function: Callable[..., Any]) -> Callable[..., Any]:
            self.server_utterance_handlers.append(
                threading.Thread(target=function)
            )
            return function

        return decorator

    def set_answers(
        self, answers: dict[tuple[str, ...], tuple[str, ...]],
    ) -> None:
        """Устанавливает готовые ответы на высказывания.

        Args:
            answers: словарь, в котором ключ - высказывание, а значение -
                ответ на это высказывание."""
        self.answers = answers.copy()


class Dispatcher:
    __slots__ = (
        "_assistant",
        "_llm_thread",
        "_recognition_thread",
        "_utterance_proccessing_thread",
        "_utterance_server_thread",
    )

    def __init__(self, assistant: VoiceAssistant) -> None:
        self._recognition_thread = Thread(target=assistant.recognize_speech)
        self._utterance_proccessing_thread = Thread(target=assistant.process_utterances)
        self._utterance_server_thread = Thread(target=assistant.process_server_modules)
        self._llm_thread = Thread(target=assistant.run_server)

    def run(self) -> None:
        self._recognition_thread.start()
        self._utterance_proccessing_thread.start()
        self._utterance_server_thread.start()
        self._llm_thread.start()

        self._recognition_thread.join()
        self._utterance_proccessing_thread.join()
        self._utterance_server_thread.join()
        self._llm_thread.join()

    def stop(self) -> None:
        ...
