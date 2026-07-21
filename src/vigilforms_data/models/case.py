from pydantic import BaseModel, Field

from vigilforms_data.models.admin import Manufacturer, Reporter
from vigilforms_data.models.drug import Product
from vigilforms_data.models.event import Reaction, SeriousnessCriteria
from vigilforms_data.models.narrative import CaseNarrative
from vigilforms_data.models.patient import Patient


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

    # Allows arbitrary extra fields at model creation time
    model_config = {"extra": "allow"}
