from pydantic import BaseModel, Field


class Product(BaseModel):
    product_name: str = Field(
        ..., description="Name of the suspect or concomitant drug/substance"
    )
    generic_name: str | None = Field(
        default=None, description="Generic name or active substance of the drug"
    )
    formulation: str | None = Field(
        default=None, description="Physical form of the drug (e.g. Tablet, Capsule)"
    )
    dosage: str | None = Field(
        default=None, description="Dosage details (e.g. 100mg BID)"
    )
    route: str | None = Field(
        default=None, description="Route of administration (e.g. Oral, IV)"
    )
    indication: str | None = Field(
        default=None, description="Indication for use (e.g. Hypertension)"
    )
    start_date: str | None = Field(
        default=None, description="Therapy start date (YYYY-MM-DD)"
    )
    stop_date: str | None = Field(
        default=None, description="Therapy stop date (YYYY-MM-DD)"
    )
    duration: str | None = Field(default=None, description="Duration of therapy")
    lot_number: str | None = Field(
        default=None, description="Manufacturer batch or lot number"
    )
    expiration_date: str | None = Field(
        default=None, description="Drug expiration date"
    )
    ndc: str | None = Field(
        default=None, description="National Drug Code (NDC) or Unique ID"
    )
    action_taken: str | None = Field(
        default=None,
        description="Action taken with the drug (e.g. Drug withdrawn, Dose reduced, No change)",
    )
    is_suspect: bool = Field(
        default=True,
        description="True if the drug is suspected to have caused the reaction",
    )
