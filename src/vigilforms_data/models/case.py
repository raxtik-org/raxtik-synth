from pydantic import BaseModel, Field

from vigilforms_data.models.drug import Product
from vigilforms_data.models.event import Reaction, SeriousnessCriteria
from vigilforms_data.models.narrative import CaseNarrative
from vigilforms_data.models.patient import Patient
from vigilforms_data.models.reporter import Manufacturer, Reporter


class AdverseEventCase(BaseModel):
    """Unified, extensible Case model. Supports dynamic runtime section injection."""

    case_id: str = Field(..., description="Unique case safety report identifier")

    # Standard default sections
    patient: Patient | None = None
    products: list[Product] | None = None
    reactions: list[Reaction] | None = None
    seriousness: SeriousnessCriteria | None = None
    narrative: CaseNarrative | None = None
    reporter: Reporter | None = None
    manufacturer: Manufacturer | None = None
    event_country: str | None = Field(
        None, description="Country where the adverse event occurred"
    )

    # Allows arbitrary extra fields at model creation time
    model_config = {"extra": "allow"}
