from pydantic import BaseModel, Field

from vigilforms_data.models.narrative import MedicalHistoryItem


class DeathDetails(BaseModel):
    cause_of_death: str | None = Field(
        default=None, description="Reported cause of death"
    )
    date_of_death: str | None = Field(
        default=None, description="Date of death (YYYY-MM-DD)"
    )
    autopsy_performed: str | None = Field(
        default="No",
        description="Autopsy performed (e.g. Yes / No / Unknown, Y / N / UNK)",
    )


class Patient(BaseModel):
    patient_id: str | None = Field(
        default=None, description="Unique patient identifier (e.g. initials or code)"
    )
    initials: str | None = Field(
        default=None, description="D.1: Patient initials (e.g. J.D. or J.M.)"
    )
    salutation: str | None = Field(
        default=None, description="Salutation (e.g. Mr., Mrs., Dr.)"
    )
    first_name: str | None = Field(default=None, description="Patient first name")
    middle_name: str | None = Field(default=None, description="Patient middle name")
    last_name: str | None = Field(default=None, description="Patient last name")
    full_name: str | None = Field(default=None, description="Patient full name")
    age: int | None = Field(default=None, ge=0, le=125, description="Patient age")
    age_unit: str | None = Field(
        default="Years", description="Age unit (Years, Months, Days)"
    )
    dob: str | None = Field(
        default=None, description="D.2.1: Date of birth (YYYY-MM-DD)"
    )
    gender: str | None = Field(
        default=None, description="Gender (e.g. Male, Female, Other, or M, F, O)"
    )
    weight: float | None = Field(default=None, ge=0.0, description="Patient weight")
    weight_unit: str | None = Field(default="kg", description="Weight unit (kg, lb)")
    height: float | None = Field(
        default=None, ge=0.0, description="Patient height value (for cm or in)"
    )
    height_ft: int | None = Field(default=None, ge=0, description="Height feet portion")
    height_in: float | None = Field(
        default=None, ge=0.0, description="Height inches portion"
    )
    height_unit: str | None = Field(
        default=None, description="Height unit (cm, in, ft_in)"
    )
    height_display: str | None = Field(
        default=None, description="Formatted height string (e.g., 5 ft 10 in or 178 cm)"
    )
    death_details: DeathDetails | None = Field(
        default=None, description="Death details if patient died"
    )
    medical_history: list[MedicalHistoryItem] = Field(
        default_factory=list,
        description="D.7: Relevant medical history and concurrent conditions of patient",
    )
