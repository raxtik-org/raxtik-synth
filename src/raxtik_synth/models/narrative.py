from pydantic import BaseModel, Field


class MedicalHistoryItem(BaseModel):
    from_date: str | None = Field(None, description="Start date of condition")
    to_date: str | None = Field(None, description="End date of condition (or Ongoing)")
    condition_type: str = Field(
        ..., description="Condition type (e.g. Current, Historical)"
    )
    description: str = Field(
        ..., description="Medical history description or MedDRA term"
    )


class CaseNarrative(BaseModel):
    narrative_summary: str = Field(
        ..., description="Full unstructured clinical case narrative text"
    )
    medical_history: list[MedicalHistoryItem] = Field(
        default_factory=list,
        description="Relevant pre-existing conditions and history items",
    )
