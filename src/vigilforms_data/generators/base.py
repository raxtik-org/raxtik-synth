from abc import ABC, abstractmethod
from typing import Any

from faker import Faker

fake = Faker()


class GeneratorError(Exception):
    """Base exception for all generator errors."""

    pass


class BaseGenerator(ABC):
    """Abstract base class for all section generators."""

    @abstractmethod
    def generate(self, **kwargs: Any) -> Any:
        """Generate data for the specific section."""
        pass
