import logging
from pathlib import Path
from typing import Any

from vigilforms_data.generators.patient import PatientGenerator
from vigilforms_data.generators.reporter import ReporterGenerator
from vigilforms_data.models.case import AdverseEventCase
from vigilforms_data.models.clinical import CausalityAssessment
from vigilforms_data.models.drug import Product
from vigilforms_data.models.event import Reaction, SeriousnessCriteria
from vigilforms_data.models.narrative import CaseNarrative, MedicalHistoryItem
from vigilforms_data.models.patient import DeathDetails
from vigilforms_data.models.tests import LabTest
from vigilforms_data.sources.base import BaseCaseSource

logger = logging.getLogger(__name__)

DEFAULT_FAERS_QUERY = """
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
    ON c.primary_id = d.primary_id AND d.role_code = 'PS'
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


class FAERSSource(BaseCaseSource):
    """Source provider that extracts and synthesizes adverse event cases from FDA FAERS packages

    via raxtik-etl.
    """

    def __init__(
        self,
        period: str = "2004Q1",
        package_dir: str | Path | None = None,
        enrich_pii: bool = True,
        sample_limit: int = 500,
    ) -> None:
        try:
            from raxtik_etl import FAERS
        except ImportError as e:
            raise ImportError(
                "The 'raxtik-etl' and 'raxtik-source-faers' packages are required for FAERSSource. "
                "Install them via 'pip install raxtik-source-faers'."
            ) from e

        self.period = period
        self.package_dir = str(package_dir) if package_dir else None
        self.enrich_pii = enrich_pii
        self.sample_limit = sample_limit
        self._faers_client = FAERS
        self._patient_gen = PatientGenerator()
        self._reporter_gen = ReporterGenerator()
        self._cached_records: list[dict[str, Any]] = []
        self._cursor = 0

    def _ensure_records(self) -> None:
        if not self._cached_records:
            kwargs: dict[str, Any] = {}
            if self.package_dir:
                kwargs["package_dir"] = self.package_dir

            with self._faers_client(self.period, **kwargs) as faers:
                df = faers.query(DEFAULT_FAERS_QUERY)
                self._cached_records = df.to_dicts()
                self._cursor = 0

            if not self._cached_records:
                raise ValueError(
                    f"No records found in FAERS dataset for period '{self.period}' matching query."
                )

    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        """Synthesize and return an AdverseEventCase from a FAERS record."""
        self._ensure_records()

        # Pick current record and increment cursor
        record = self._cached_records[self._cursor % len(self._cached_records)]
        self._cursor += 1

        age = int(record["age"]) if record.get("age") is not None else 45
        gender = record.get("gender") or "Unknown"

        # 1. Synthesize Patient (enriched with PII name & address if requested)
        if self.enrich_pii:
            patient = self._patient_gen.generate(age=age, gender=gender)
        else:
            patient = self._patient_gen.generate(
                age=age,
                gender=gender,
                first_name="[REDACTED]",
                last_name="[REDACTED]",
                address="[REDACTED]",
            )

        # 2. Death Details if outcome is fatal
        outcome_code = record.get("outcome_code")
        if outcome_code == "DE":
            patient.death_details = DeathDetails(
                date_of_death=record.get("event_date"),
                autopsy_performed="Unknown",
            )

        # 3. Suspect Product
        drug_name = (record.get("suspect_drug") or "Unknown Product").title()
        dose = record.get("dose") or "As Prescribed"
        route = record.get("route") or "Oral"

        product = Product(
            product_name=drug_name,
            dosage=dose,
            route=route,
            is_suspect=True,
            start_date=record.get("event_date") or "2004-01-01",
        )

        # 4. Reaction & Outcome
        reaction_term = (record.get("adverse_reaction") or "Adverse Event").title()
        outcome_label = record.get("outcome_label") or "Not Recovered"

        reaction = Reaction(
            reaction_term=reaction_term,
            reported_reaction=record.get("adverse_reaction") or reaction_term,
            onset_date=record.get("event_date") or "2004-01-01",
            outcome=outcome_label,
            abated_after_stopping="Yes",
            reappeared_after_restart="N/A",
        )

        # 5. Seriousness Criteria
        seriousness = SeriousnessCriteria(
            death=(outcome_code == "DE"),
            life_threatening=(outcome_code == "LT"),
            hospitalization=(outcome_code == "HO"),
            disability=(outcome_code == "DS"),
            congenital_anomaly=(outcome_code == "CA"),
            required_intervention=(outcome_code == "RI"),
            other_serious=bool(record.get("is_serious")),
        )

        # 6. Reporters (Enriched or Verbatim)
        if self.enrich_pii:
            reporters = self._reporter_gen.generate()
        else:
            reporters = self._reporter_gen.generate()
            for r in reporters:
                r.name = "[REDACTED]"
                r.address = "[REDACTED]"

        # 7. Lab Battery & Causality
        lab_tests = [
            LabTest(
                test_name="Serum Chemistry Panel",
                test_date=record.get("event_date"),
                test_result_code="COMPLETED",
                comments="Routine safety laboratory screening.",
            )
        ]

        causality = [
            CausalityAssessment(
                drug_name=product.product_name,
                reaction_term=reaction.reaction_term,
                source_of_assessment="Primary Source Reporter",
                method_of_assessment="WHO-UMC",
                result_of_assessment="Probable/Likely",
            )
        ]

        # 8. Clinical Narrative
        narrative_text = (
            f"Case report for a {age}-year-old {gender.lower()} patient "
            f"(Initials: {patient.initials}) who developed {reaction.reaction_term} "
            f"while undergoing treatment with {product.product_name} ({product.dosage}). "
            f"Outcome at time of report was documented as: {reaction.outcome}."
        )

        narrative = CaseNarrative(
            narrative_summary=narrative_text,
            medical_history=[
                MedicalHistoryItem(
                    description="Reported Medical Condition",
                    condition_type="Historical",
                    to_date="Ongoing",
                )
            ],
        )

        case_id = f"FAERS-{record.get('case_id') or record.get('primary_id')}"
        event_country = record.get("reporter_country") or "United States"

        return AdverseEventCase(
            case_id=case_id,
            patient=patient,
            products=[product],
            reactions=[reaction],
            seriousness=seriousness,
            reporters=reporters,
            tests=lab_tests,
            causality=causality,
            narrative=narrative,
            event_country=event_country,
        )
