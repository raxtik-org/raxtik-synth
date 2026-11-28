from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

from vigilforms_data.models.case import AdverseEventCase
from vigilforms_data.models.drug import Product
from vigilforms_data.models.event import Reaction, SeriousnessCriteria


class CaseSourceType(str, Enum):
    """Supported adverse event case data sources."""

    SYNTHETIC = "synthetic"
    FAERS = "faers"
    # VAERS = "vaers"
    # MAUDE = "maude"


class BaseCaseSource(ABC):
    """Abstract base class for all real-world or external case safety data sources."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:  # noqa: B027
        pass

    @abstractmethod
    def get_case_demographics(self) -> dict[str, Any]:
        """Retrieve core patient demographics and dates from the source."""
        raise NotImplementedError

    @abstractmethod
    def get_products(self) -> list[Product]:
        """Retrieve suspect and concomitant products from the source."""
        raise NotImplementedError

    @abstractmethod
    def get_reactions_and_seriousness(
        self,
    ) -> tuple[list[Reaction], SeriousnessCriteria]:
        """Retrieve adverse reactions and evaluated seriousness criteria."""
        raise NotImplementedError

    @abstractmethod
    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        """Generate a complete validated AdverseEventCase."""
        raise NotImplementedError


# Global pluggable registry for case sources
SOURCE_REGISTRY: dict[str, type[BaseCaseSource]] = {}


def register_case_source(name: str, source_cls: type[BaseCaseSource]) -> None:
    """Register a new case data source provider."""
    SOURCE_REGISTRY[name.lower()] = source_cls


def get_case_source(name: str) -> type[BaseCaseSource] | None:
    """Look up a registered case data source provider by name."""
    return SOURCE_REGISTRY.get(name.lower())
