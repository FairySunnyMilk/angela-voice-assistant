"""Контекст выполнения обработчика."""

from collections.abc import Callable


class ConversationContext:
    """Ограниченный контекст обработчика высказывания.

    Attributes:
        text: Исходное высказывание пользователя.
    """

    def __init__(
        self,
        text: str,
        say_callback: Callable[[str], None],
        postfix: str = "",
    ) -> None:
        """Инициализирует контекст.

        Args:
            text: Исходное высказывание пользователя.
            say_callback: Callback для текстового или голосового ответа.
            postfix: Остаток текста после префикса обработчика.
        """

        self.text = text
        self.postfix = postfix
        self._say_callback = say_callback

    def say(self, text: str) -> None:
        """Отправляет ответ пользователю.

        Args:
            text: Текст ответа.
        """

        self._say_callback(text)
