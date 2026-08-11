import json

import yaml
from pydantic import BaseModel, Field

from vigilforms_data.generators.base import GeneratorError


class NarrativeGenConfigError(GeneratorError):
    """Raised when there is an error loading or validating the narrative configuration."""

    pass


class NarrativeGenConfig(BaseModel):
    """Configuration class for narrative generation."""

    templates: list[str] = Field(
        default_factory=lambda: [
            "This is a report of a {age}-year-old {gender} patient weighing {weight} {weight_unit} with a relevant medical history of {history}. The patient experienced {reactions} following administration of the suspect drug {suspect_drugs}.",
            "A {age}-year-old {gender} patient (weight: {weight} {weight_unit}) with a medical history of {history} developed {reactions} after administration of {suspect_drugs}.",
            "Case report: A {age}-year-old {gender} patient experienced {reactions} after taking {suspect_drugs}. Medical history includes: {history}.",
        ]
    )

    @classmethod
    def from_json(cls, filepath: str) -> "NarrativeGenConfig":
        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
            return cls.model_validate(data)
        except Exception as e:
            raise NarrativeGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_yaml(cls, filepath: str) -> "NarrativeGenConfig":
        try:
            with open(filepath, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return cls.model_validate(data)
        except Exception as e:
            raise NarrativeGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e
