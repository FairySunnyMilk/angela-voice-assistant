"""Адаптер локальной LLM через Ollama."""


class LocalLLM:
    """Генерирует ответы через установленную Ollama-модель."""

    def __init__(self, model_name: str) -> None:
        """Инициализирует адаптер.

        Args:
            model_name: Имя Ollama-модели.
        """

        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        """Генерирует краткий ответ.

        Args:
            prompt: Текст запроса.

        Returns:
            Ответ модели или сообщение об ошибке.
        """

        try:
            import ollama
        except ImportError:
            return "Модуль Ollama не установлен."

        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты — Анджелла, дружелюбный голосовой помощник. Отвечай кратко только на русском.",
                    },
                    {"role": "user", "content": prompt},
                ],
            )
            return str(response["message"]["content"])
        except (ConnectionError, TimeoutError, OSError):
            return "Не удалось получить ответ от локальной модели."
