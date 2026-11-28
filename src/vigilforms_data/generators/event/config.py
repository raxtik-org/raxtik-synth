import json

import pandas as pd
import yaml
from pydantic import BaseModel, Field

from vigilforms_data.generators.base import BaseLookupSource, GeneratorError


class EventGenConfigError(GeneratorError):
    """Raised when there is an error loading or validating the event configuration."""

    pass


class EventGenConfig(BaseModel):
    """Configuration class for generating synthetic adverse events."""

    # Default pool: (PT Name, Outcome, Reported Verbatim, LLT Name, LLT Code, PT Code)
    reactions_pool: BaseLookupSource | list[tuple[str, str, str, str, str, str]] = (
        Field(
            default_factory=lambda: [
                (
                    "Stevens-Johnson syndrome",
                    "Not recovered",
                    "Stevens Johnson Syndrome",
                    "Stevens-Johnson syndrome",
                    "10042033",
                    "10042033",
                ),
                (
                    "Acute kidney injury",
                    "Recovering",
                    "Acute renal failure",
                    "Acute kidney injury",
                    "10069339",
                    "10069339",
                ),
                (
                    "Anaphylaxis",
                    "Fatal",
                    "Anaphylactic shock",
                    "Anaphylactic shock",
                    "10002199",
                    "10002218",
                ),
                (
                    "Hepatotoxicity",
                    "Recovered with sequelae",
                    "Toxic liver disease",
                    "Hepatotoxicity",
                    "10019805",
                    "10054812",
                ),
                (
                    "Severe cutaneous adverse reaction",
                    "Recovered",
                    "SCAR",
                    "Severe cutaneous adverse reaction",
                    "10082294",
                    "10082294",
                ),
                (
                    "Dizziness",
                    "Recovered",
                    "Giddy feeling",
                    "Dizziness",
                    "10013573",
                    "10013573",
                ),
                (
                    "Granulocytopenia",
                    "Recovering",
                    "Low white cell count",
                    "Granulocytopenia",
                    "10018671",
                    "10018671",
                ),
            ]
        )
    )

    # Toggle to include MedDRA LLT and PT coding details
    include_meddra_codes: bool = Field(
        default=False,
        description="If True, includes LLT and PT codes and names in generated Reactions",
    )

    # Toggle to separate reported reaction verbatim from the coded term
    include_reported_reaction: bool = Field(
        default=False,
        description="If True, includes reported_reaction (raw text) alongside coded terms",
    )

    dechallenge_options: list[str] = Field(
        default_factory=lambda: ["Yes", "No", "N/A"],
        description="Allowed options for adverse reaction dechallenge outcome",
    )
    rechallenge_options: list[str] = Field(
        default_factory=lambda: ["Yes", "No", "N/A"],
        description="Allowed options for adverse reaction rechallenge outcome",
    )

    # Prevent pydantic from raising error on arbitrary classes like BaseLookupSource
    model_config = {"arbitrary_types_allowed": True}

    @classmethod
    def from_json(cls, filepath: str) -> "EventGenConfig":
        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
            return cls.model_validate(data)
        except Exception as e:
            raise EventGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_yaml(cls, filepath: str) -> "EventGenConfig":
        try:
            with open(filepath, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return cls.model_validate(data)
        except Exception as e:
            raise EventGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_csv(cls, filepath: str) -> list[tuple[str, str, str, str, str, str]]:
        """Load reaction pools from a CSV. Expected columns: pt_name, outcome, verbatim, llt_name, llt_code, pt_code."""
        try:
            df = pd.read_csv(filepath)
            required = [
                "pt_name",
                "outcome",
                "verbatim",
                "llt_name",
                "llt_code",
                "pt_code",
            ]
            for col in required:
                if col not in df.columns:
                    raise EventGenConfigError(
                        f"Required column '{col}' not found in CSV file: {filepath}"
                    )
            return [
                (
                    str(r["pt_name"]),
                    str(r["outcome"]),
                    str(r["verbatim"]),
                    str(r["llt_name"]),
                    str(r["llt_code"]),
                    str(r["pt_code"]),
                )
                for _, r in df.dropna(subset=["pt_name"]).iterrows()
            ]
        except Exception as e:
            if isinstance(e, EventGenConfigError):
                raise e
            raise EventGenConfigError(
                f"Failed to load CSV data from {filepath}: {e}"
            ) from e
