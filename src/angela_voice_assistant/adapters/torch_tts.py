"""Адаптер озвучивания текста через модель Silero, загружаемую PyTorch."""

from pathlib import Path


class TorchTTS:
    """Синтезирует речь напрямую через torch.hub без файловых побочных эффектов."""

    def __init__(
        self,
        *,
        language: str = "ru",
        speaker: str = "v5_ru",
        voice: str = "baya",
        sample_rate: int = 8000,
        device: str = "cpu",
    ) -> None:
        try:
            import torch
        except ImportError as error:
            raise RuntimeError("Модуль torch не установлен.") from error

        loaded = torch.hub.load(
            repo_or_dir="snakers4/silero-models",
            model="silero_tts",
            language=language,
            speaker=speaker,
            trust_repo=True,
        )
        self.model = loaded[0]
        self.model.to(torch.device(device))
        self.voice = voice
        self.sample_rate = sample_rate

    def synthesize(self, text: str, output_path: str | Path) -> Path:
        """Синтезирует текст в указанный WAV-файл."""

        import numpy as np
        import soundfile

        audio = self.model.apply_tts(
            text=text,
            speaker=self.voice,
            sample_rate=self.sample_rate,
        )
        audio_array = audio.detach().cpu().numpy()
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        soundfile.write(path, np.asarray(audio_array), self.sample_rate, format="WAV")
        return path
