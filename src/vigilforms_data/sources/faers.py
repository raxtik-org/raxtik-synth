import logging
from pathlib import Path
from typing import Any, Literal

from vigilforms_data.generators.base import BaseLookupSource
from vigilforms_data.generators.narrative import NarrativeGenerator
from vigilforms_data.generators.patient import PatientGenerator
from vigilforms_data.generators.reporter import ReporterGenerator
from vigilforms_data.models.case import AdverseEventCase
from vigilforms_data.models.drug import Product
from vigilforms_data.models.event import Reaction, SeriousnessCriteria
from vigilforms_data.models.patient import DeathDetails
from vigilforms_data.sources.base import BaseCaseSource, register_case_source

logger = logging.getLogger(__name__)

# Query against canonical raxtik-etl tables joined with semantic code dimensions
FAERS_CANONICAL_QUERY = """
SELECT
    c.primary_id,
    c.case_id,
    c.standard_age_years AS age,
    c.standard_sex_label AS gender,
    c.event_date,
    c.init_fda_dt,
    c.reporter_country,
    -- Suspect Drug
    d.reported_drug_name AS suspect_drug,
    d.route,
    d.reported_dose_verbatim AS dose,
    d.role_code,
    -- Reaction & Outcome
    r.reported_reaction_term AS adverse_reaction,
    o.outcome_code,
    co.outcome_label,
    sem.is_serious,
    sem.ich_seriousness_category,
    -- Primary Source Occupation
    rp.rpsr_cod
FROM cases c
JOIN drug d
    ON c.primary_id = d.primary_id AND d.role_code IN ('PS', 'SS')
JOIN reac r
    ON c.primary_id = r.primary_id
LEFT JOIN outc o
    ON c.primary_id = o.primary_id
LEFT JOIN _code_outcomes co
    ON o.outcome_code = co.outcome_code
LEFT JOIN _code_outcome_semantics sem
    ON o.outcome_code = sem.outcome_code
LEFT JOIN rpsr rp
    ON c.primary_id = rp.primary_id
WHERE c.standard_age_years IS NOT NULL
  AND d.reported_drug_name IS NOT NULL
LIMIT 500;
"""


class ETLLookupSource(BaseLookupSource):
    """A lazy lookup source backed by a raxtik-etl dataset table (e.g. drug, reac)."""

    def __init__(
        self,
        table_name: str,
        column_name: str,
        period: str = "2004Q1",
        package_dir: str | Path | None = None,
        limit: int = 1000,
    ) -> None:
        self.table_name = table_name
        self.column_name = column_name
        self.period = period
        self.package_dir = str(package_dir) if package_dir else None
        self.limit = limit
        self._cached_items: list[Any] = []

    def _ensure_loaded(self) -> None:
        if not self._cached_items:
            try:
                from raxtik_etl import FAERS
            except ImportError as e:
                raise ImportError(
                    "raxtik-etl is required for ETLLookupSource. Install via 'pip install raxtik-etl'."
                ) from e

            kwargs: dict[str, Any] = {}
            if self.package_dir:
                kwargs["package_dir"] = self.package_dir

            with FAERS(self.period, **kwargs) as faers:
                df = faers.query(
                    f"SELECT DISTINCT {self.column_name} FROM {self.table_name} WHERE {self.column_name} IS NOT NULL LIMIT {self.limit}"
                )
                self._cached_items = df[self.column_name].to_list()

    def get_random(self) -> Any:
        self._ensure_loaded()
        if not self._cached_items:
            return None
        import random

        return random.choice(self._cached_items)

    def get_sample(self, k: int) -> list[Any]:
        self._ensure_loaded()
        if not self._cached_items:
            return []
        import random

        sample_k = min(k, len(self._cached_items))
        return random.sample(self._cached_items, sample_k)


class FAERSSource(BaseCaseSource):
    """Source provider that extracts and synthesizes adverse event cases from FDA FAERS packages

    via raxtik-etl, using existing vigilforms generators for clinical orchestration.
    """

    def __init__(
        self,
        period: str = "2004Q1",
        package_dir: str | Path | None = None,
        tier: Literal["bronze", "silver"] = "silver",
        enrich_pii: bool = True,
        sample_limit: int = 500,
        patient_gen: PatientGenerator | None = None,
        narrative_gen: NarrativeGenerator | None = None,
        reporter_gen: ReporterGenerator | None = None,
    ) -> None:
        try:
            from raxtik_etl import FAERS
        except ImportError as e:
            raise ImportError(
                "The 'raxtik-etl' package is required for FAERSSource. "
                "Install it via 'pip install raxtik-etl'."
            ) from e

        self.period = period
        self.package_dir = str(package_dir) if package_dir else None
        self.tier = tier
        self.enrich_pii = enrich_pii
        self.sample_limit = sample_limit
        self._faers_client = FAERS

        # Reuse existing vigilforms generator sub-systems
        self._patient_gen = patient_gen or PatientGenerator()
        self._narrative_gen = narrative_gen or NarrativeGenerator()
        self._reporter_gen = reporter_gen or ReporterGenerator()

        self._cached_records: list[dict[str, Any]] = []
        self._cursor = 0

    def _ensure_records(self) -> None:
        if not self._cached_records:
            kwargs: dict[str, Any] = {}
            if self.package_dir:
                kwargs["package_dir"] = self.package_dir

            with self._faers_client(self.period, **kwargs) as faers:
                df = faers.query(FAERS_CANONICAL_QUERY)
                self._cached_records = df.to_dicts()
                self._cursor = 0

            if not self._cached_records:
                raise ValueError(
                    f"No records found in FAERS dataset for period '{self.period}'."
                )

    def get_case_demographics(self) -> dict[str, Any]:
        """Retrieve current case's raw demographic attributes."""
        self._ensure_records()
        record = self._cached_records[self._cursor % len(self._cached_records)]
        return {
            "case_id": record.get("case_id") or record.get("primary_id"),
            "age": int(record["age"]) if record.get("age") is not None else None,
            "gender": record.get("gender"),
            "event_date": record.get("event_date"),
            "init_fda_dt": record.get("init_fda_dt"),
            "country": record.get("reporter_country"),
        }

    def get_products(self) -> list[Product]:
        """Extract products from current record."""
        self._ensure_records()
        record = self._cached_records[self._cursor % len(self._cached_records)]
        drug_val = record.get("suspect_drug")
        drug_name = drug_val.title() if drug_val else ""

        return [
            Product(
                product_name=drug_name,
                dosage=record.get("dose"),
                route=record.get("route"),
                is_suspect=True,
                start_date=record.get("event_date"),
            )
        ]

    def get_reactions_and_seriousness(
        self,
    ) -> tuple[list[Reaction], SeriousnessCriteria]:
        """Extract reaction and evaluate seriousness criteria via raxtik-etl semantics."""
        self._ensure_records()
        record = self._cached_records[self._cursor % len(self._cached_records)]

        reaction_val = record.get("adverse_reaction")
        reaction_term = reaction_val.title() if reaction_val else ""

        reactions = [
            Reaction(
                reaction_term=reaction_term,
                reported_reaction=reaction_val,
                onset_date=record.get("event_date"),
                outcome=record.get("outcome_label"),
            )
        ]

        seriousness = SeriousnessCriteria.from_outcome_codes(record.get("outcome_code"))

        return reactions, seriousness

    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        """Synthesize and return an AdverseEventCase combining empirical FAERS facts with

        existing vigilforms generator sub-systems.
        """
        self._ensure_records()
        record = self._cached_records[self._cursor % len(self._cached_records)]
        self._cursor += 1

        demo = self.get_case_demographics()
        products = self.get_products()
        reactions, seriousness = self.get_reactions_and_seriousness()

        # 1. Synthesize Patient using existing PatientGenerator
        if self.enrich_pii:
            patient = self._patient_gen.generate(age=demo["age"], gender=demo["gender"])
        else:
            patient = self._patient_gen.generate(
                age=demo["age"],
                gender=demo["gender"],
                first_name="[REDACTED]",
                last_name="[REDACTED]",
                address="[REDACTED]",
            )

        # Death details if outcome was fatal
        if record.get("outcome_code") == "DE":
            patient.death_details = DeathDetails(
                date_of_death=demo.get("event_date"),
                autopsy_performed="Unknown",
            )

        # 2. Synthesize Reporters using existing ReporterGenerator
        reporters = self._reporter_gen.generate()
        if not self.enrich_pii:
            for r in reporters:
                r.name = "[REDACTED]"
                r.address = "[REDACTED]"

        # 3. Clinical Narrative using existing NarrativeGenerator
        narrative = self._narrative_gen.generate(
            patient=patient,
            products=products,
            reactions=reactions,
        )

        return AdverseEventCase(
            case_id=f"FAERS-{demo['case_id']}",
            patient=patient,
            products=products,
            reactions=reactions,
            seriousness=seriousness,
            reporters=reporters,
            narrative=narrative,
            event_country=demo["country"],
            tests=kwargs.get("tests"),
            causality=kwargs.get("causality"),
        )


# Register FAERS source in registry
register_case_source("faers", FAERSSource)
register_case_source("silver", FAERSSource)
register_case_source("bronze", FAERSSource)
