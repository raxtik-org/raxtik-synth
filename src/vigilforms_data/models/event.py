from pydantic import BaseModel, Field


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
