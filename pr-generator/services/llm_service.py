from abc import ABC, abstractmethod


class LLMService(ABC):

    @abstractmethod
    def generate_pr(
        self,
        context
    ):
        pass