from abc import ABC, abstractmethod
from typing import Any


class BaseGenerator(ABC):
    """Abstract base class for all section generators."""

    @abstractmethod
    def generate(self, **kwargs: Any) -> Any:
        """Generate data for the specific section."""
        pass
