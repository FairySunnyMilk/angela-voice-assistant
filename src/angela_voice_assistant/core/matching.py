"""Нормализация текста и нечёткое сопоставление фраз."""

import re
import string
from difflib import SequenceMatcher

try:
    from rapidfuzz.fuzz import WRatio
except ImportError:
    WRatio = None


def normalize(text: str) -> str:
    """Нормализует текст для сопоставления.

    Args:
        text: Исходный текст.

    Returns:
        Нормализованный текст.
    """

    normalized = text.lower().replace("ё", "е")
    normalized = normalized.translate(str.maketrans("", "", string.punctuation))
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def score(text: str, phrase: str) -> float:
    """Вычисляет score совпадения текста и фразы.

    Args:
        text: Нормализованный текст пользователя.
        phrase: Нормализованная фраза обработчика.

    Returns:
        Значение от 0 до 1.
    """

    normalized_text = normalize(text)
    normalized_phrase = normalize(phrase)
    if not normalized_text or not normalized_phrase:
        return 0.0

    if WRatio is not None:
        return float(WRatio(normalized_text, normalized_phrase)) / 100.0

    return SequenceMatcher(None, normalized_text, normalized_phrase).ratio()
