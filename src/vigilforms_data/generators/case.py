import random
from pathlib import Path
from typing import Any, Literal

from faker import Faker

from vigilforms_data.generators.base import BaseGenerator, fake
from vigilforms_data.generators.drug import ProductGenerator
from vigilforms_data.generators.event import ReactionGenerator, SeriousnessGenerator
from vigilforms_data.generators.narrative import NarrativeGenerator
from vigilforms_data.generators.patient import PatientGenerator
from vigilforms_data.generators.reporter import ManufacturerGenerator, ReporterGenerator
from vigilforms_data.models.case import AdverseEventCase
from vigilforms_data.sources.base import BaseCaseSource


class CaseGenerator:
    """Orchestrates case generation using a dynamic registry of sub-generators

    or real-world data sources (such as FDA FAERS via raxtik-etl).
    """

    def __init__(
        self,
        source: str | BaseCaseSource = "synthetic",
        period: str | None = None,
        package_dir: str | Path | None = None,
        enrich_pii: bool = True,
        seed: int | None = None,
        reporter_country_format: Literal["name", "iso2", "iso3"] = "name",
        event_country_format: Literal["name", "iso2", "iso3"] = "name",
        **source_kwargs: Any,
    ) -> None:
        if seed is not None:
            random.seed(seed)
            fake.seed_instance(seed)

        self.source_type = source
        self.reporter_country_format = reporter_country_format
        self.event_country_format = event_country_format
        self._source_instance: BaseCaseSource | None = None

        if isinstance(source, BaseCaseSource):
            self._source_instance = source
        elif isinstance(source, str) and source.lower() == "faers":
            from vigilforms_data.sources.faers import FAERSSource

            self._source_instance = FAERSSource(
                period=period or "2004Q1",
                package_dir=package_dir,
                enrich_pii=enrich_pii,
                **source_kwargs,
            )
        elif isinstance(source, str) and source.lower() != "synthetic":
            # Check for general raxtik-etl dataset source (e.g. vaers, maude)
            try:
                from vigilforms_data.sources.faers import FAERSSource

                self._source_instance = FAERSSource(
                    period=period or "2004Q1",
                    package_dir=package_dir,
                    enrich_pii=enrich_pii,
                    **source_kwargs,
                )
            except Exception as e:
                raise ValueError(
                    f"Unsupported case source: '{source}'. Supported: 'synthetic', 'faers'."
                ) from e

        # Default registered generators mapping directly to AdverseEventCase fields
        self._generators: dict[str, BaseGenerator] = {
            "patient": PatientGenerator(),
            "products": ProductGenerator(),
            "reactions": ReactionGenerator(),
            "seriousness": SeriousnessGenerator(),
            "narrative": NarrativeGenerator(),
            "reporters": ReporterGenerator(),
            "manufacturer": ManufacturerGenerator(),
        }

    def register_section(self, name: str, generator: BaseGenerator) -> None:
        """Register a new section generator or overwrite an existing one."""
        self._generators[name] = generator

    def exclude_section(self, name: str) -> None:
        """Exclude a section from being generated."""
        self._generators.pop(name, None)

    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        """Generate an adverse event case by running active sub-generators or source."""
        if self._source_instance is not None:
            return self._source_instance.generate_case(**kwargs)

        case_data: dict[str, Any] = {
            "case_id": f"CASE-{fake.random_int(min=100000, max=999999)}"
        }

        # Step 1: Run core dependency sections first
        for name in ["patient", "products", "reactions"]:
            if name in self._generators:
                case_data[name] = self._generators[name].generate()

        # Extract active locale from patient generator if configured
        locale = None
        patient_gen = self._generators.get("patient")
        if (
            patient_gen
            and hasattr(patient_gen, "config")
            and getattr(patient_gen.config, "locale", None)
        ):
            raw_locale = patient_gen.config.locale
            if isinstance(raw_locale, dict):
                locale = list(raw_locale.keys())[0]
            elif isinstance(raw_locale, list):
                locale = raw_locale[0]
            else:
                locale = str(raw_locale)

        # Configure reporter generator with active country format and locale
        reporter_gen = self._generators.get("reporters")
        if isinstance(reporter_gen, ReporterGenerator):
            # Update settings on config
            reporter_gen.config.country_format = self.reporter_country_format
            if locale and not reporter_gen.config.locale:
                reporter_gen.config.locale = locale
                # Re-initialize fake instance on reporter generator
                reporter_gen.fake = Faker(locale)

        # Resolve event country
        from vigilforms_data.generators.utils import (
            format_country,
            get_country_by_locale,
        )

        country_obj = get_country_by_locale(locale)
        case_data["event_country"] = format_country(
            country_obj, self.event_country_format
        )

        # Step 2: Run remaining generators, passing core elements as context
        for name, generator in self._generators.items():
            if name not in case_data:
                case_data[name] = generator.generate(**case_data)

        return AdverseEventCase(**case_data)
