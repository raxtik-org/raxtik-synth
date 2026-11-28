from collections.abc import Iterable
from typing import ClassVar

from pydantic import BaseModel, Field


def _load_outcome_code_mapping() -> dict[str, str]:
    """Dynamically resolve code-to-attribute mapping using raxtik-etl reference definitions."""
    try:
        from raxtik_source_faers.reference.outcomes import FDA_OUTCOMES_REFERENCE

        return {
            entry.code: entry.label.lower().replace("-", "_").replace(" ", "_")
            for entry in FDA_OUTCOMES_REFERENCE
        }
    except ImportError:
        try:
            from raxtik_etl.reference import RAXTIK_OUTCOME_SEMANTICS

            semantic_map = {
                "Fatal": "death",
                "Life-Threatening": "life_threatening",
                "Inpatient/Prolonged Hospitalization": "hospitalization",
                "Disability / Incapacity": "disability",
                "Congenital Anomaly / Birth Defect": "congenital_anomaly",
                "Required Intervention to Prevent Permanent Harm": "required_intervention",
                "Other Medically Important Event": "other_serious",
            }
            return {
                entry.outcome_code: semantic_map[entry.ich_seriousness_category]
                for entry in RAXTIK_OUTCOME_SEMANTICS
                if entry.ich_seriousness_category in semantic_map
            }
        except ImportError:
            return {
                "DE": "death",
                "LT": "life_threatening",
                "HO": "hospitalization",
                "DS": "disability",
                "CA": "congenital_anomaly",
                "RI": "required_intervention",
                "OT": "other_serious",
            }


class SeriousnessCriteria(BaseModel):
    death: bool = Field(False, description="Patient died due to the adverse event")
    life_threatening: bool = Field(
        False, description="Adverse event was life-threatening"
    )
    hospitalization: bool = Field(
        False, description="Required or prolonged hospitalization"
    )
    disability: bool = Field(
        False, description="Resulted in persistent or significant disability/incapacity"
    )
    congenital_anomaly: bool = Field(
        False, description="Resulted in congenital anomaly or birth defect"
    )
    required_intervention: bool = Field(
        False, description="Requires intervention to prevent permanent impairment"
    )
    other_serious: bool = Field(
        False, description="Other medically significant serious event"
    )

    # Dynamic ICH E2B(R3) Section E.i.3.2 / FDA MedWatch 3500A outcome mapping from raxtik-etl
    _CODE_MAPPING: ClassVar[dict[str, str]] = _load_outcome_code_mapping()

    @classmethod
    def from_outcome_codes(
        cls, codes: str | Iterable[str] | None = None
    ) -> "SeriousnessCriteria":
        """Instantiate SeriousnessCriteria mapped from FDA / ICH outcome code(s) (DE, LT, HO, DS, CA, RI, OT)."""
        if not codes:
            return cls()
        code_list = [codes] if isinstance(codes, str) else list(codes)
        criteria_kwargs: dict[str, bool] = {}
        for c in code_list:
            if c:
                field_name = cls._CODE_MAPPING.get(c.upper().strip())
                if field_name:
                    criteria_kwargs[field_name] = True
        return cls(**criteria_kwargs)


class Reaction(BaseModel):
    reaction_term: str = Field(
        ..., description="Adverse event description or MedDRA Preferred Term"
    )
    onset_date: str | None = Field(None, description="Date the reaction started")
    end_date: str | None = Field(None, description="Date the reaction ended")
    duration: str | None = Field(None, description="Duration of the reaction")
    outcome: str | None = Field(
        None, description="Outcome of the reaction (e.g. Recovered, Fatal)"
    )
    abated_after_stopping: str | None = Field(
        "N/A", description="Did reaction abate after stopping drug? (Yes/No/N/A)"
    )
    reappeared_after_restart: str | None = Field(
        "N/A", description="Did reaction reappear after restart? (Yes/No/N/A)"
    )
    reported_reaction: str | None = Field(
        None, description="The verbatim reaction term as reported"
    )
    llt_code: str | None = Field(None, description="MedDRA Lower Level Term Code")
    llt_name: str | None = Field(None, description="MedDRA Lower Level Term Name")
    pt_code: str | None = Field(None, description="MedDRA Preferred Term Code")
    pt_name: str | None = Field(None, description="MedDRA Preferred Term Name")
