from abc import ABC, abstractmethod


class BaseTranscriptionProvider(ABC):


    @abstractmethod
    def generate_transcription(self, project_name: str) -> None:
        """Generate a transcription of the voice over of the specified project."""


