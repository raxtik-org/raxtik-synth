from pydantic import BaseModel, Field

from vigilforms_data.models.narrative import MedicalHistoryItem


class ParentInfo(BaseModel):
    """Information concerning the parent for parent-child / foetus reports (E2B Section D.10)."""

    parent_id: str | None = Field(
        None, description="D.10.1: Parent identification (initials or record code)"
    )
    age: int | None = Field(None, ge=0, le=125, description="D.10.2.2a: Age of parent")
    age_unit: str = Field("Years", description="D.10.2.2b: Parent age unit")
    date_of_birth: str | None = Field(
        None, description="D.10.2.1: Date of birth of parent (YYYY-MM-DD)"
    )
    sex: str = Field(
        "Female", description="Sex of parent (typically Female for maternal exposure)"
    )
    weight: float | None = Field(
        None, ge=0.0, description="D.10.4: Body weight in kg of parent"
    )
    weight_unit: str = Field("kg", description="Weight unit")
    height: float | None = Field(
        None, ge=0.0, description="D.10.5: Height in cm of parent"
    )
    height_unit: str = Field("cm", description="Height unit")
    last_menstrual_period: str | None = Field(
        None, description="D.10.3: Last menstrual period date of parent (YYYY-MM-DD)"
    )
    gestation_period_at_exposure: str | None = Field(
        None,
        description="Gestation period when exposure occurred (e.g. '12 Weeks', '1st Trimester')",
    )
    medical_history: list[MedicalHistoryItem] = Field(
        default_factory=list,
        description="D.10.7: Relevant medical history and concurrent conditions of parent",
    )


class StudyInfo(BaseModel):
    """Clinical study identification where event occurred (E2B Section C.5)."""

    study_name: str | None = Field(
        None, description="C.5.2: Study name or clinical trial protocol title"
    )
    sponsor_study_number: str | None = Field(
        None,
        description="C.5.3: Sponsor study or protocol number (e.g. PROTOCOL-XYZ-301)",
    )
    study_type: str | None = Field(
        None,
        description="C.5.4: Study type (Clinical Trials, Non-interventional, Compassionate Use, Post-marketing)",
    )
    study_phase: str | None = Field(
        None,
        description="Clinical trial phase (Phase I, Phase II, Phase III, Phase IV)",
    )
    study_registration_number: str | None = Field(
        None, description="C.5.1.r.1: Trial registry number (e.g. NCT01234567, EudraCT)"
    )


class DeviceDetails(BaseModel):
    """Medical device details for medical device or drug-device combination products."""

    device_name: str = Field(
        ..., description="Trade or proprietary name of the medical device"
    )
    common_name: str | None = Field(
        None,
        description="Common or generic device name (e.g. Infusion Pump, Autoinjector)",
    )
    device_type: str | None = Field(
        None,
        description="Device classification/category (e.g. Combination product, Prefilled syringe)",
    )
    manufacturer_name: str | None = Field(None, description="Device manufacturer name")
    model_number: str | None = Field(None, description="Device model or catalog number")
    lot_serial_number: str | None = Field(
        None, description="Lot number or serial number of device"
    )
    device_problem: str | None = Field(
        None,
        description="Device malfunction or issue (e.g. Needle jam, Leakage, Dose under-delivery)",
    )


class CausalityAssessment(BaseModel):
    """Assessment of relatedness between a drug and an adverse reaction (E2B Section G.k.9.i.2.r)."""

    drug_name: str = Field(..., description="Name of the evaluated product")
    reaction_term: str = Field(
        ..., description="Name or MedDRA term of the evaluated adverse reaction"
    )
    source_of_assessment: str = Field(
        ...,
        description="Source of assessment (e.g. Reporter, Primary Source, Company/Manufacturer)",
    )
    method_of_assessment: str = Field(
        "WHO-UMC",
        description="Methodology used for causality (e.g. WHO-UMC, Naranjo, Global Intrinsic, FDA Criteria)",
    )
    result_of_assessment: str = Field(
        ...,
        description="Causality determination (e.g. Certain, Probable, Possible, Unlikely, Not Related, Conditional)",
    )
