from abc import ABC, abstractmethod


class BaseVoiceOverProvider(ABC):


    @abstractmethod
    def generate_voice_over(self, project_name: str) -> None:
        """Generate a voice-over for the specified project."""


