import random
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


class BaseLookupSource(ABC):
    """Abstract base class for lazily fetching lookups (e.g. drugs, events)

    without loading large datasets entirely into memory.
    """

    @abstractmethod
    def get_random(self) -> Any:
        """Retrieve a random item from the source."""
        pass

    @abstractmethod
    def get_sample(self, k: int) -> list[Any]:
        """Retrieve k random unique items from the source."""
        pass


class InMemoryLookupSource(BaseLookupSource):
    """A lookup source that operates on an in-memory list (for defaults/small lists)."""

    def __init__(self, items: list[Any]) -> None:
        self._items = items

    def get_random(self) -> Any:
        if not self._items:
            return None
        return random.choice(self._items)

    def get_sample(self, k: int) -> list[Any]:
        if not self._items:
            return []
        # Clamp sample size to length of list to avoid ValueError
        count = min(k, len(self._items))
        return random.sample(self._items, k=count)
