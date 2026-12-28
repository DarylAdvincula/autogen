from abc import ABC, abstractmethod


class BaseScriptProvider(ABC):


    @abstractmethod
    def generate_script(self, project_name: str) -> None:
        """Generate a script for the specified project."""


