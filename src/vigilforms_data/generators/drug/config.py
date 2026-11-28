import json

import pandas as pd
import yaml
from pydantic import BaseModel, Field

from vigilforms_data.generators.base import (
    BaseLookupSource,
    GeneratorError,
)


class DrugGenConfigError(GeneratorError):
    """Raised when there is an error loading or validating the drug configuration."""

    pass


class DrugGenConfig(BaseModel):
    """Configuration class for generating synthetic product medications."""

    suspect_pool: (
        BaseLookupSource
        | list[tuple[str, str, str, str]]
        | list[tuple[str, str, str, str, str, str]]
    ) = Field(
        default_factory=lambda: [
            (
                "Aspirin",
                "Acetylsalicylic Acid",
                "Tablet",
                "100mg QD",
                "Oral",
                "Prophylaxis",
            ),
            ("Ibuprofen", "Ibuprofen", "Tablet", "400mg TID", "Oral", "Pain relief"),
            ("Amoxicillin", "Amoxicillin", "Capsule", "500mg TID", "Oral", "Infection"),
            ("Warfarin", "Warfarin", "Tablet", "5mg QD", "Oral", "Anticoagulation"),
            (
                "Contrast Media",
                "Iodinated Contrast",
                "Injection",
                "100ml",
                "Intravenous",
                "Imaging contrast",
            ),
        ]
    )

    concomitant_pool: (
        BaseLookupSource
        | list[tuple[str, str, str, str]]
        | list[tuple[str, str, str, str, str, str]]
    ) = Field(
        default_factory=lambda: [
            (
                "Metformin",
                "Metformin Hydrochloride",
                "Tablet",
                "1000mg BID",
                "Oral",
                "Type 2 Diabetes",
            ),
            ("Lisinopril", "Lisinopril", "Tablet", "10mg QD", "Oral", "Hypertension"),
            (
                "Atorvastatin",
                "Atorvastatin Calcium",
                "Tablet",
                "20mg QD",
                "Oral",
                "Hypercholesterolemia",
            ),
            ("Omeprazole", "Omeprazole", "Capsule", "20mg QD", "Oral", "GERD"),
            (
                "Levothyroxine",
                "Levothyroxine Sodium",
                "Tablet",
                "75mcg QD",
                "Oral",
                "Hypothyroidism",
            ),
        ]
    )

    action_taken_pool: list[str] = Field(
        default_factory=lambda: [
            "Drug withdrawn",
            "Dose reduced",
            "Dose not changed",
            "Unknown",
        ],
        description="Allowed options for action taken with the drug (ICH E2B G.k.8)",
    )

    # Prevent pydantic from raising error on arbitrary classes like BaseLookupSource
    model_config = {"arbitrary_types_allowed": True}

    @classmethod
    def from_json(cls, filepath: str) -> "DrugGenConfig":
        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
            return cls.model_validate(data)
        except Exception as e:
            raise DrugGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_yaml(cls, filepath: str) -> "DrugGenConfig":
        try:
            with open(filepath, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return cls.model_validate(data)
        except Exception as e:
            raise DrugGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_csv(
        cls, filepath: str, suspect: bool = True
    ) -> list[tuple[str, str, str, str] | tuple[str, str, str, str, str, str]]:
        """Load lookup pools from a CSV file. Expected columns: product_name, dosage, route, indication. Optional: generic_name, formulation."""
        try:
            df = pd.read_csv(filepath)
            required = ["product_name", "dosage", "route", "indication"]
            for col in required:
                if col not in df.columns:
                    raise DrugGenConfigError(
                        f"Required column '{col}' not found in CSV file: {filepath}"
                    )

            has_extended = "generic_name" in df.columns and "formulation" in df.columns

            rows: list[
                tuple[str, str, str, str] | tuple[str, str, str, str, str, str]
            ] = []

            for _, r in df.dropna(subset=["product_name"]).iterrows():
                if has_extended:
                    rows.append(
                        (
                            str(r["product_name"]),
                            str(r["generic_name"])
                            if not pd.isna(r["generic_name"])
                            else "",
                            str(r["formulation"])
                            if not pd.isna(r["formulation"])
                            else "",
                            str(r["dosage"]),
                            str(r["route"]),
                            str(r["indication"]),
                        )
                    )
                else:
                    rows.append(
                        (
                            str(r["product_name"]),
                            str(r["dosage"]),
                            str(r["route"]),
                            str(r["indication"]),
                        )
                    )
            return rows
        except Exception as e:
            if isinstance(e, DrugGenConfigError):
                raise e
            raise DrugGenConfigError(
                f"Failed to load CSV data from {filepath}: {e}"
            ) from e
