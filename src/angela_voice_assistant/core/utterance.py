import Levenshtein


class Utterance:
    """Представляет высказывание.
    
    Attributes:
        text: текст высказвания.
    """
    
    __slots__ = ("text",)
    
    def __init__(self, text: str) -> None:
        """Инициализирует `Utterance`.

        Args:
            text: текст высказвания.
        """
        self.text = text

    def startswith(self, prefix: Utterance) -> bool:
        """Проверяет начинается ли высказывание с переданного префикса.

        Args:
            prefix: Префикс, на начало с которого происходит проверка.

        Returns:
            `True` если начинается, `False` если нет.
        """
        if not prefix.text:
            return False

        self_text = self.text.casefold().strip()
        prefix_text = prefix.text.casefold().strip()

        if len(prefix_text) > len(self_text):
            return False

        candidate = self_text[:len(prefix_text)]

        distance = Levenshtein.distance(candidate, prefix_text)

        return distance <= max(1, len(prefix_text) // 4)

    def is_empty(self) -> bool:
        """Проверяет является ли высказывание пустым.

        Returns:
            `True` если высказывание пустое или `False`, если нет.
        """
        return not bool(self.text)

    def get_word_by_index(self, index: int) -> str:
        """Возвращает слово из высказывания по порядковому номеру.

        Args:
            index: Порядковый номер слова в тексте высказывания.
        """
        splitted_text = self.text.split()
        if splitted_text:
            return splitted_text[index]
        else: return ""

    def remove_word_by_index(self, index: int) -> None:
        """Удаляет слово в высказывании по порядковому номеру.

        Args:
            index: Порядковый номер слова в тексте высказывания.
        """
        splitted_text = self.text.split()
        del splitted_text[index]
        
        self.text = "".join(splitted_text)

    def remove_address(self, variations: tuple[str, ...]) -> None:
        """Удаляет имя/вариацию обращения из начала фразы."""
        text = " ".join(self.text.casefold().strip().split())

        for variation in sorted(
            (item.casefold().strip() for item in variations if item.strip()),
            key=len,
            reverse=True,
        ):
            if text == variation:
                self.text = ""
                return

            if text.startswith(variation + " "):
                self.text = text[len(variation):].strip()
                return

    def match(self, utterance: Utterance) -> bool:
        """Проверяет соответствие данного высказывания с переданным.

        Args:
            utterance: Другое высказывание, проверяемое на соответствие с
                данным.

        Returns:
            `True` если высказывания соответствуют друг другу или `False`, если
                нет.
        """
        max_length = max(len(self.text), len(utterance.text))
        if max_length == 0:
            return True

        distance = Levenshtein.distance(self.text, utterance.text)

        if max_length <= 18:
            return distance == 0

        return distance / max_length < 0.5

    def get_postfix(self, prefix: str) -> str:
        if not prefix:
            return ""

        text = self.text.casefold().strip()
        prefix = prefix.casefold().strip()

        if not text.startswith(prefix):
            return ""

        return text[len(prefix):].strip()
