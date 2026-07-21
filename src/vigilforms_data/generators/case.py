import random
from typing import Any

from faker import Faker

from vigilforms_data.generators.admin import ManufacturerGenerator, ReporterGenerator
from vigilforms_data.generators.base import BaseGenerator
from vigilforms_data.generators.drug import ProductGenerator
from vigilforms_data.generators.event import ReactionGenerator, SeriousnessGenerator
from vigilforms_data.generators.narrative import NarrativeGenerator
from vigilforms_data.generators.patient import PatientGenerator
from vigilforms_data.models.case import AdverseEventCase

fake = Faker()


class CaseGenerator:
    """Orchestrates case generation using a dynamic registry of sub-generators."""

    def __init__(self, seed: int | None = None) -> None:
        if seed is not None:
            random.seed(seed)
            Faker.seed(seed)

        # Default registered generators mapping directly to AdverseEventCase fields
        self._generators: dict[str, BaseGenerator] = {
            "patient": PatientGenerator(),
            "products": ProductGenerator(),
            "reactions": ReactionGenerator(),
            "seriousness": SeriousnessGenerator(),
            "narrative": NarrativeGenerator(),
            "reporter": ReporterGenerator(),
            "manufacturer": ManufacturerGenerator(),
        }

    def register_section(self, name: str, generator: BaseGenerator) -> None:
        """Register a new section generator or overwrite an existing one."""
        self._generators[name] = generator

    def exclude_section(self, name: str) -> None:
        """Exclude a section from being generated."""
        self._generators.pop(name, None)

    def generate_case(self) -> AdverseEventCase:
        """Generate an adverse event case by running active sub-generators."""
        case_data: dict[str, Any] = {
            "case_id": f"CASE-{fake.random_int(min=100000, max=999999)}"
        }

        # Step 1: Run core dependency sections first
        for name in ["patient", "products", "reactions"]:
            if name in self._generators:
                case_data[name] = self._generators[name].generate()

        # Step 2: Run remaining generators, passing core elements as context
        for name, generator in self._generators.items():
            if name not in case_data:
                case_data[name] = generator.generate(**case_data)

        return AdverseEventCase(**case_data)
