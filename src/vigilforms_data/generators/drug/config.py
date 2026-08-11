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

    suspect_pool: BaseLookupSource | list[tuple[str, str, str, str]] = Field(
        default_factory=lambda: [
            ("Aspirin", "100mg QD", "Oral", "Prophylaxis"),
            ("Ibuprofen", "400mg TID", "Oral", "Pain relief"),
            ("Amoxicillin", "500mg TID", "Oral", "Infection"),
            ("Warfarin", "5mg QD", "Oral", "Anticoagulation"),
            ("Contrast Media", "100ml", "Intravenous", "Imaging contrast"),
        ]
    )

    concomitant_pool: BaseLookupSource | list[tuple[str, str, str, str]] = Field(
        default_factory=lambda: [
            ("Metformin", "1000mg BID", "Oral", "Type 2 Diabetes"),
            ("Lisinopril", "10mg QD", "Oral", "Hypertension"),
            ("Atorvastatin", "20mg QD", "Oral", "Hypercholesterolemia"),
            ("Omeprazole", "20mg QD", "Oral", "GERD"),
            ("Levothyroxine", "75mcg QD", "Oral", "Hypothyroidism"),
        ]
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
    ) -> list[tuple[str, str, str, str]]:
        """Load lookup pools from a CSV file. Expected columns: product_name, dosage, route, indication."""
        try:
            df = pd.read_csv(filepath)
            required = ["product_name", "dosage", "route", "indication"]
            for col in required:
                if col not in df.columns:
                    raise DrugGenConfigError(
                        f"Required column '{col}' not found in CSV file: {filepath}"
                    )
            return [
                (
                    str(r["product_name"]),
                    str(r["dosage"]),
                    str(r["route"]),
                    str(r["indication"]),
                )
                for _, r in df.dropna(subset=["product_name"]).iterrows()
            ]
        except Exception as e:
            if isinstance(e, DrugGenConfigError):
                raise e
            raise DrugGenConfigError(
                f"Failed to load CSV data from {filepath}: {e}"
            ) from e
