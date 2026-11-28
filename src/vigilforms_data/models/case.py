from pydantic import BaseModel, Field

from vigilforms_data.models.clinical import (
    CausalityAssessment,
    DeviceDetails,
    ParentInfo,
    StudyInfo,
)
from vigilforms_data.models.drug import Product
from vigilforms_data.models.event import Reaction, SeriousnessCriteria
from vigilforms_data.models.narrative import CaseNarrative
from vigilforms_data.models.patient import Patient
from vigilforms_data.models.reporter import Manufacturer, Reporter
from vigilforms_data.models.tests import LabTest


class AdverseEventCase(BaseModel):
    """Unified, extensible Case model. Supports dynamic runtime section injection."""

    case_id: str = Field(..., description="Unique case safety report identifier")

    # Standard BFC / E2B sections
    patient: Patient | None = None
    parent_info: ParentInfo | None = Field(
        None,
        description="D.10: Information concerning parent for parent-child/foetus reports",
    )
    products: list[Product] | None = None
    reactions: list[Reaction] | None = None
    seriousness: SeriousnessCriteria | None = None
    tests: list[LabTest] | None = Field(
        None, description="Section F.r / CIOMS Box 12: Laboratory tests and procedures"
    )
    study_info: StudyInfo | None = Field(
        None, description="Section C.5: Clinical study/protocol identification"
    )
    device_details: DeviceDetails | None = Field(
        None,
        description="Medical device details if combination product or device issue",
    )
    causality: list[CausalityAssessment] | None = Field(
        None, description="Section G.k.9.i.2.r: Drug-reaction causality assessments"
    )
    narrative: CaseNarrative | None = None
    reporters: list[Reporter] | None = Field(
        None,
        description="Section C.2 / CIOMS Box 24-25: List of primary and secondary reporters",
    )
    manufacturer: Manufacturer | None = None
    event_country: str | None = Field(
        None, description="Country where the adverse event occurred"
    )

    # Allows arbitrary extra fields at model creation time
    model_config = {"extra": "allow"}
