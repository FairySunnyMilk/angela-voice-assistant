"""Автоматическая установка моделей ассистента."""

import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from loguru import logger


def ensure_vosk_model(model_path: str, model_url: str) -> bool:
    """Скачивает русскую модель Vosk, если она отсутствует.

    Args:
        model_path: Путь к распакованной модели.
        model_url: URL ZIP-архива модели.

    Returns:
        True, если модель уже была или была установлена.
    """

    target = Path(model_path)
    if target.is_dir() and any(target.iterdir()):
        return True

    target.parent.mkdir(parents=True, exist_ok=True)
    archive_path = Path(tempfile.gettempdir()) / "angela-vosk-model.zip"
    try:
        logger.info("Скачиваю модель Vosk...")
        urllib.request.urlretrieve(model_url, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            archive.extractall(target.parent)

        extracted = target.parent / target.name
        if extracted != target and extracted.is_dir():
            if target.exists():
                shutil.rmtree(target)
            extracted.rename(target)
        return target.is_dir() and any(target.iterdir())
    except (OSError, urllib.error.URLError, zipfile.BadZipFile) as error:
        logger.exception("Не удалось установить модель Vosk: {}", error)
        return False
    finally:
        if archive_path.exists():
            archive_path.unlink(missing_ok=True)


def ensure_ollama_model(model_name: str) -> bool:
    """Загружает модель Ollama через установленный CLI.

    Args:
        model_name: Имя модели Ollama.

    Returns:
        True, если модель доступна или была установлена.
    """

    try:
        shown = subprocess.run(
            ["ollama", "show", model_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if shown.returncode == 0:
            return True

        logger.info("Загружаю модель Ollama: {}", model_name)
        pulled = subprocess.run(
            ["ollama", "pull", model_name],
            check=False,
        )
        return pulled.returncode == 0
    except FileNotFoundError:
        logger.warning("Ollama не установлена; загрузка резервной модели пропущена.")
        return False


def ensure_tts_model() -> bool:
    """Загружает модель Silero TTS через torch.hub.

    Returns:
        True, если инициализация прошла успешно.
    """

    try:
        from angela_voice_assistant.adapters.torch_tts import TorchTTS

        TorchTTS()
        return True
    except (ImportError, OSError, RuntimeError) as error:
        logger.exception("Не удалось инициализировать модель Silero: {}", error)
        return False


def ensure_models(
    *,
    vosk_model_path: str,
    vosk_model_url: str,
    ollama_model: str,
    install_silero: bool,
) -> None:
    """Запускает установку настроенных моделей.

    Args:
        vosk_model_path: Путь к модели Vosk.
        vosk_model_url: URL ZIP-архива Vosk.
        ollama_model: Имя Ollama-модели.
        install_silero: Инициализировать Silero.
    """

    ensure_vosk_model(vosk_model_path, vosk_model_url)
    ensure_ollama_model(ollama_model)
    if install_silero:
        ensure_tts_model()
