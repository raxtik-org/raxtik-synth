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
