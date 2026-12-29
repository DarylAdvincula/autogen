from abc import ABC, abstractmethod


class BaseCompositionProvider(ABC):


    @abstractmethod
    def generate_composition(self, project_name: str) -> None:
        """Generate composition for the specified project."""


