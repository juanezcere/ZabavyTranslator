from abc import ABC, abstractmethod


class TextTranslator(ABC):
    @abstractmethod
    def translate(self, text: str) -> str:
        """Translates a text."""
        raise NotImplementedError
