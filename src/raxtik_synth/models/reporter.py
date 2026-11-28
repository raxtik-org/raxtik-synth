from pydantic import BaseModel, Field


class Reporter(BaseModel):
    name: str = Field(..., description="Full name or identifier of reporter")
    address: str | None = Field(None, description="Reporter address details")
    phone: str | None = Field(None, description="Reporter contact number")
    email: str | None = Field(None, description="Reporter email address")
    occupation: str | None = Field(
        None, description="Reporter occupation (e.g. Physician, Pharmacist)"
    )
    is_health_professional: bool = Field(
        True, description="True if reporter is a healthcare professional"
    )
    is_primary: bool = Field(
        True, description="True if this is the primary reporter (C.2.r Primary Source)"
    )
    disclose_identity: bool = Field(
        True, description="True if reporter agrees to share identity with manufacturer"
    )
    reporter_country: str | None = Field(None, description="Country of the reporter")


class Manufacturer(BaseModel):
    manufacturer_name: str = Field(
        ..., description="Name of marketing authorization holder or manufacturer"
    )
    address: str | None = Field(None, description="Manufacturer address details")
    mfr_control_number: str = Field(
        ..., description="Unique manufacturer case safety report ID"
    )
    date_received: str = Field(
        ..., description="Date report was received by manufacturer (YYYY-MM-DD)"
    )
    date_of_report: str = Field(
        ..., description="Date the report was compiled (YYYY-MM-DD)"
    )
    report_source: str = Field(
        "Study",
        description="Report source (e.g. Study, Health Professional, Literature)",
    )
    report_type: str = Field(
        "Initial", description="Report type (e.g. Initial, Followup)"
    )
    remarks: str | None = Field(
        None, description="Any additional study/metadata remarks"
    )
