from abc import ABC, abstractmethod
from typing import Any

from vigilforms_data.models.case import AdverseEventCase


class BaseCaseSource(ABC):
    """Abstract base class for all case safety data sources."""

    @abstractmethod
    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        """Generate or retrieve a single adverse event case."""
        raise NotImplementedError
