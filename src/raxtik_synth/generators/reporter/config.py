from typing import Literal

from pydantic import BaseModel, Field


class ReporterGenConfig(BaseModel):
    """Configuration class for generating safety event reporter details."""

    locale: str | None = Field(
        default=None,
        description="Faker locale string (e.g. 'en_US', 'hi_IN') for reporter details",
    )
    country_format: Literal["name", "iso2", "iso3"] = Field(
        default="name",
        description="Format for the reporter_country output ('name', 'iso2', 'iso3')",
    )
    min_reporters: int = Field(
        default=1, ge=1, description="Minimum number of reporters per case"
    )
    max_reporters: int = Field(
        default=3, ge=1, description="Maximum number of reporters per case"
    )
    multi_reporter_probability: float = Field(
        default=0.30,
        ge=0.0,
        le=1.0,
        description="Probability of generating more than one reporter",
    )
    primary_occupations: list[str] = Field(
        default_factory=lambda: [
            "Physician",
            "Specialist",
            "Hospital Doctor",
            "Pharmacist",
        ],
        description="Pool of occupations for primary reporters",
    )
    secondary_occupations: list[str] = Field(
        default_factory=lambda: [
            "Pharmacist",
            "Nurse",
            "Consumer",
            "Legal Representative",
        ],
        description="Pool of occupations for secondary reporters",
    )
    report_sources: list[str] = Field(
        default_factory=lambda: ["Study", "Spontaneous", "Regulatory Authority"],
        description="Allowed report sources (Study, Spontaneous, Regulatory Authority)",
    )
    report_types: list[str] = Field(
        default_factory=lambda: ["Initial", "Followup"],
        description="Allowed report types (Initial, Followup)",
    )
    manufacturer_name: str | None = Field(
        default=None,
        description="Optional fixed manufacturer/marketing authorization holder name",
    )
