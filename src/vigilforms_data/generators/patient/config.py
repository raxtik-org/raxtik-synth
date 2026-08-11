import json
import xml.etree.ElementTree as ET
from typing import Any, Literal, cast

import pandas as pd
import yaml
from pydantic import BaseModel, Field, ValidationError

from vigilforms_data.generators.patient.exceptions import PatientDataError


class PatientGenConfigError(PatientDataError):
    """Raised when there is an error loading or validating the patient generator

    configuration.
    """

    pass


class PatientGenConfig(BaseModel):
    """Configuration class for generating synthetic patient profiles."""

    # Faker locale settings: supports string, list of strings, or dict of weights
    locale: str | list[str] | dict[str, float] | None = Field(
        default=None,
        description=(
            "Faker locale settings: supports string (e.g., 'es_ES'), "
            "list of strings, or dict of weights"
        ),
    )

    # Date formatting string for generated dates (e.g. "%Y-%m-%d")
    date_format: str = Field(
        default="%Y-%m-%d",
        description="Date formatting string (strftime compatible) for generated dates",
    )

    # Masking settings: maps field names to a replacement string or symbol pattern
    # e.g., {"patient_id": "MASKED_ID", "first_name": "pattern:*"}
    mask_rules: dict[str, str] = Field(default_factory=dict)

    # ID settings
    include_patient_id: bool = True
    id_prefix: str = ""
    id_suffix: str = ""

    # Name settings
    include_salutation: bool = True
    include_first_name: bool = True
    include_middle_name: bool = False
    include_last_name: bool = True
    salutations_pool: list[str] = Field(
        default_factory=lambda: ["Mr.", "Mrs.", "Ms.", "Dr.", "Prof."]
    )

    # Unit System settings
    unit_system: Literal["metric", "imperial"] = "metric"
    include_height: bool = False
    height_format: Literal["cm", "in", "ft_in"] = "cm"

    # Multilingual / Custom Gender Mapping
    gender_map: dict[str, str | list[str]] = Field(
        default_factory=lambda: cast(
            dict[str, str | list[str]],
            {
                "Male": ["Male", "M"],
                "Female": ["Female", "F"],
                "Other": ["Other", "O"],
            },
        )
    )

    gender_probability: dict[str, float] = Field(
        default_factory=lambda: {"Male": 49.0, "Female": 49.0, "Other": 2.0}
    )

    # Death choices overrides
    death_probability: float = 0.10
    death_causes: list[str] = Field(
        default_factory=lambda: [
            "Cardiac arrest",
            "Acute kidney failure",
            "Respiratory failure",
            "Anaphylactic shock",
        ]
    )

    # Autopsy choice mapping
    autopsy_map: dict[str, str | list[str]] = Field(
        default_factory=lambda: cast(
            dict[str, str | list[str]],
            {
                "Yes": ["Yes", "Y"],
                "No": ["No", "N"],
                "Unknown": ["Unknown", "UNK"],
            },
        )
    )

    @classmethod
    def from_json(cls, filepath: str) -> "PatientGenConfig":
        """Load configuration parameters from a JSON file."""
        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
            return cls.model_validate(data)
        except FileNotFoundError as e:
            raise PatientGenConfigError(
                f"Configuration file not found: {filepath}"
            ) from e
        except json.JSONDecodeError as e:
            raise PatientGenConfigError(
                f"Invalid JSON format in {filepath}: {e}"
            ) from e
        except ValidationError as e:
            details = "; ".join(
                [
                    f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
                    for err in e.errors()
                ]
            )
            raise PatientGenConfigError(
                f"Configuration schema validation failed for {filepath}: {details}"
            ) from e
        except Exception as e:
            raise PatientGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_yaml(cls, filepath: str) -> "PatientGenConfig":
        """Load configuration parameters from a YAML file."""
        try:
            with open(filepath, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return cls.model_validate(data)
        except FileNotFoundError as e:
            raise PatientGenConfigError(
                f"Configuration file not found: {filepath}"
            ) from e
        except yaml.YAMLError as e:
            raise PatientGenConfigError(
                f"Invalid YAML format in {filepath}: {e}"
            ) from e
        except ValidationError as e:
            details = "; ".join(
                [
                    f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
                    for err in e.errors()
                ]
            )
            raise PatientGenConfigError(
                f"Configuration schema validation failed for {filepath}: {details}"
            ) from e
        except Exception as e:
            raise PatientGenConfigError(
                f"Failed to load configuration from {filepath}: {e}"
            ) from e

    @classmethod
    def from_csv(cls, filepath: str, column_name: str) -> list[str]:
        """Load selection pools (e.g. death causes) from a CSV column."""
        try:
            df = pd.read_csv(filepath)
            if column_name not in df.columns:
                raise PatientGenConfigError(
                    f"Column '{column_name}' not found in CSV file: {filepath}"
                )
            return [str(val) for val in df[column_name].dropna()]
        except FileNotFoundError as e:
            raise PatientGenConfigError(f"CSV file not found: {filepath}") from e
        except Exception as e:
            raise PatientGenConfigError(
                f"Failed to load CSV data from {filepath}: {e}"
            ) from e

    @classmethod
    def from_excel(cls, filepath: str, sheet_name: str, column_name: str) -> list[str]:
        """Utility method to load selection pools from an Excel column."""
        try:
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            if column_name not in df.columns:
                raise PatientGenConfigError(
                    f"Column '{column_name}' not found in "
                    f"sheet '{sheet_name}' of Excel file: {filepath}"
                )
            return [str(val) for val in df[column_name].dropna()]
        except FileNotFoundError as e:
            raise PatientGenConfigError(f"Excel file not found: {filepath}") from e
        except Exception as e:
            raise PatientGenConfigError(
                f"Failed to load Excel data from {filepath}: {e}"
            ) from e

    @classmethod
    def from_xml(cls, filepath: str) -> "PatientGenConfig":
        """Load configuration parameters from a simple XML file structure."""
        try:
            tree = ET.parse(filepath)
            root = tree.getroot()
        except FileNotFoundError as e:
            raise PatientGenConfigError(f"XML file not found: {filepath}") from e
        except ET.ParseError as e:
            raise PatientGenConfigError(f"Invalid XML format in {filepath}: {e}") from e
        except Exception as e:
            raise PatientGenConfigError(
                f"Failed to parse XML from {filepath}: {e}"
            ) from e

        try:
            config_dict: dict[str, Any] = {}
            for child in root:
                if len(child) > 0:
                    # Handle lists of string values
                    if child.tag in [
                        "death_causes",
                        "salutations_pool",
                        "autopsy_choices",
                    ]:
                        config_dict[child.tag] = [
                            item.text for item in child if item.text
                        ]
                    # Handle mapping dict values
                    elif child.tag in [
                        "mask_rules",
                        "gender_map",
                        "autopsy_map",
                        "gender_probability",
                    ]:
                        sub_dict: dict[str, Any] = {}
                        for subchild in child:
                            if len(subchild) > 0:
                                sub_dict[subchild.tag] = [
                                    item.text for item in subchild if item.text
                                ]
                            else:
                                if child.tag == "gender_probability":
                                    try:
                                        sub_dict[subchild.tag] = (
                                            float(subchild.text)
                                            if subchild.text
                                            else 0.0
                                        )
                                    except ValueError:
                                        sub_dict[subchild.tag] = subchild.text
                                else:
                                    sub_dict[subchild.tag] = subchild.text
                        config_dict[child.tag] = sub_dict
                else:
                    # Handle simple values
                    val = child.text
                    if val is not None:
                        if val.lower() == "true":
                            config_dict[child.tag] = True
                        elif val.lower() == "false":
                            config_dict[child.tag] = False
                        elif val.isdigit():
                            config_dict[child.tag] = int(val)
                        else:
                            try:
                                config_dict[child.tag] = float(val)
                            except ValueError:
                                config_dict[child.tag] = val
            return cls.model_validate(config_dict)
        except ValidationError as e:
            details = "; ".join(
                [
                    f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
                    for err in e.errors()
                ]
            )
            raise PatientGenConfigError(
                f"Configuration schema validation failed for XML {filepath}: {details}"
            ) from e
        except Exception as e:
            raise PatientGenConfigError(
                f"Failed to validate configuration from XML {filepath}: {e}"
            ) from e
