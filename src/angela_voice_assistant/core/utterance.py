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
        return (
            Levenshtein.distance(self.text[:len(prefix.text)], prefix.text)
            / len(prefix.text) < 0.5
        )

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

        return splitted_text[index]

    def remove_word_by_index(self, index: int) -> None:
        """Удаляет слово в высказывании по порядковому номеру.

        Args:
            index: Порядковый номер слова в тексте высказывания.
        """
        splitted_text = self.text.split()
        del splitted_text[index]
        
        self.text = "".join(splitted_text)

    def match(self, utterance: Utterance) -> bool:
        """Проверяет соответствие данного высказывания с переданным.

        Args:
            utterance: Другое высказывание, проверяемое на соответствие с
                данным.

        Returns:
            `True` если высказывания соответствуют друг другу или `False`, если
                нет.
        """
        return (
            Levenshtein.distance(self.text, utterance.text) 
            / max(len(self.text), len(utterance.text)) < 0.5
        )

    def get_postfix(self, prefix: str) -> str:
        return self.text[len(prefix):]
