import contextlib
import json
import random
import xml.etree.ElementTree as ET
from typing import Any, Literal, cast

import pandas as pd
import yaml
from faker import Faker
from pydantic import BaseModel, Field, ValidationError

from vigilforms_data.generators.base import BaseGenerator
from vigilforms_data.models.patient import DeathDetails, Patient

fake = Faker()


class PatientDataError(Exception):
    """Base exception for all errors in vigilforms-data."""

    pass


class PatientGenConfigError(PatientDataError):
    """Raised when there is an error loading or validating the patient generator

    configuration.
    """

    pass


class PatientGenerationError(PatientDataError):
    """Raised when there is an error during patient generation."""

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


class PatientGenerator(BaseGenerator):
    """Generate synthetic patient records using Faker and configurations."""

    default_config = PatientGenConfig()

    def __init__(self, config: PatientGenConfig | None = None) -> None:
        self.config = config or self.default_config
        # Initialize custom localized Faker instance or use default global Faker
        if self.config.locale:
            self.fake = Faker(self.config.locale)
        else:
            self.fake = fake

    def generate(self, **kwargs: Any) -> Patient:
        try:
            return self._generate(**kwargs)
        except Exception as e:
            if isinstance(e, PatientGenerationError):
                raise e
            raise PatientGenerationError(
                f"Failed to generate patient profile: {e}"
            ) from e

    def _generate(self, **kwargs: Any) -> Patient:
        config = self._override_config(kwargs)

        # 1. Demographics
        age, age_unit = self._generate_demographics(kwargs)
        is_baby = (
            (age_unit in ["Days", "Months"])
            or (age == 0)
            or (age_unit == "Years" and age <= 3)
        )

        # 2. Names
        salutation, first_name, middle_name, last_name, full_name = (
            self._generate_names(config, is_baby, kwargs)
        )

        # 3. Patient ID
        patient_id = self._generate_id(config, kwargs)

        # Gender
        gender = self._generate_gender(config, kwargs)

        # 4. Weight & Height
        (
            weight,
            weight_unit,
            height,
            height_ft,
            height_in,
            height_unit,
            height_display,
        ) = self._generate_weight_and_height(config, is_baby, kwargs)

        # 5. Death Details
        death_details = self._generate_death_details(config, kwargs)

        # Construct Patient
        patient = Patient(
            patient_id=patient_id,
            salutation=salutation,
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            full_name=full_name,
            age=age,
            age_unit=age_unit,
            gender=gender,
            weight=weight,
            weight_unit=weight_unit,
            height=height,
            height_ft=height_ft,
            height_in=height_in,
            height_unit=height_unit,
            height_display=height_display,
            death_details=death_details,
        )

        # 6. Apply Masking Rules
        return self._apply_masking_rules(config, patient)

    def _override_config(self, kwargs: dict[str, Any]) -> PatientGenConfig:
        config_override_dict = {
            k: v for k, v in kwargs.items() if k in self.config.__class__.model_fields
        }
        return (
            self.config.model_copy(update=config_override_dict)
            if config_override_dict
            else self.config
        )

    def _generate_names(
        self, config: PatientGenConfig, is_baby: bool, kwargs: dict[str, Any]
    ) -> tuple[str | None, str | None, str | None, str | None, str | None]:
        salutation = None
        if config.include_salutation and not is_baby:
            salutation = kwargs.get("salutation") or random.choice(
                config.salutations_pool
            )
        elif kwargs.get("salutation"):
            salutation = kwargs.get("salutation")

        first_name = None
        if config.include_first_name:
            first_name = kwargs.get("first_name") or self.fake.first_name()

        middle_name = None
        if config.include_middle_name:
            middle_name = kwargs.get("middle_name") or self.fake.first_name()

        last_name = None
        if config.include_last_name:
            last_name = kwargs.get("last_name") or self.fake.last_name()

        name_parts = [salutation, first_name, middle_name, last_name]
        full_name = " ".join([p for p in name_parts if p is not None]) or None

        return salutation, first_name, middle_name, last_name, full_name

    def _generate_id(
        self, config: PatientGenConfig, kwargs: dict[str, Any]
    ) -> str | None:
        if not config.include_patient_id:
            return None
        raw_id = kwargs.get("patient_id") or str(
            self.fake.random_int(min=1000, max=99999)
        )
        return f"{config.id_prefix}{raw_id}{config.id_suffix}"

    def _generate_demographics(self, kwargs: dict[str, Any]) -> tuple[int, str]:
        age = kwargs.get("age")
        age_unit = kwargs.get("age_unit") or "Years"

        if age is None:
            # 5% chance of being a baby (Days or Months)
            if random.random() < 0.05:
                if random.random() < 0.5:
                    age = random.randint(1, 28)
                    age_unit = "Days"
                else:
                    age = random.randint(1, 11)
                    age_unit = "Months"
            else:
                age = self.fake.random_int(min=1, max=92)
                age_unit = "Years"
        else:
            age = int(age)

        return age, age_unit

    def _generate_gender(
        self, config: PatientGenConfig, kwargs: dict[str, Any]
    ) -> str | None:
        genders = list(config.gender_probability.keys())
        weights = list(config.gender_probability.values())
        gender_seed = str(
            kwargs.get("gender") or random.choices(genders, weights=weights)[0]
        )
        mapped_genders = config.gender_map.get(gender_seed, gender_seed)
        if isinstance(mapped_genders, list):
            return random.choice(mapped_genders)
        return mapped_genders

    def _generate_weight_and_height(
        self, config: PatientGenConfig, is_baby: bool, kwargs: dict[str, Any]
    ) -> tuple[
        float | None,
        str | None,
        float | None,
        int | None,
        float | None,
        str | None,
        str | None,
    ]:
        # Weight
        has_weight_kwargs = "weight" in kwargs
        should_include_weight = has_weight_kwargs or random.random() < 0.95

        weight = None
        weight_unit = None
        if should_include_weight:
            weight = kwargs.get("weight")
            if weight is not None:
                weight = float(weight)

            weight_unit = kwargs.get("weight_unit")
            if weight_unit is None:
                if config.unit_system == "imperial":
                    if is_baby:
                        weight_unit = random.choice(["lb", "lbs", "oz", "ounces"])
                    else:
                        weight_unit = random.choice(["lb", "lbs", "pound", "pounds"])
                else:
                    if is_baby:
                        weight_unit = random.choice(["kg", "kgs", "g", "grams"])
                    else:
                        weight_unit = random.choice(
                            ["kg", "kgs", "kilogram", "kilograms"]
                        )

            if config.unit_system == "imperial":
                if weight is None:
                    if is_baby:
                        if weight_unit in ["oz", "ounces"]:
                            weight = round(random.uniform(70.0, 160.0), 1)
                        else:
                            weight = round(random.uniform(4.5, 10.0), 1)
                    else:
                        weight = round(random.uniform(105.0, 230.0), 1)
            else:
                if weight is None:
                    if is_baby:
                        if weight_unit in ["g", "grams"]:
                            weight = round(random.uniform(2000.0, 4500.0), 0)
                        else:
                            weight = round(random.uniform(2.0, 4.5), 1)
                    else:
                        weight = round(random.uniform(48.0, 105.0), 1)

        # Height logic
        height = None
        height_ft = None
        height_in = None
        height_unit = None
        height_display = None

        has_height_kwargs = any(
            k in kwargs for k in ["height", "height_ft", "height_in", "height_unit"]
        )
        should_include_height = config.include_height and (
            has_height_kwargs or random.random() < 0.90
        )

        if should_include_height:
            height_unit = config.height_format
            if config.height_format == "cm":
                if is_baby:
                    height = kwargs.get("height") or round(
                        random.uniform(45.0, 55.0), 1
                    )
                else:
                    height = kwargs.get("height") or round(
                        random.uniform(150.0, 195.0), 1
                    )
                if height is not None:
                    height = float(height)
                height_display = f"{height} cm"
            elif config.height_format == "in":
                if is_baby:
                    height = kwargs.get("height") or round(
                        random.uniform(17.5, 22.0), 1
                    )
                else:
                    height = kwargs.get("height") or round(
                        random.uniform(59.0, 77.0), 1
                    )
                if height is not None:
                    height = float(height)
                height_display = f"{height} in"
            elif config.height_format == "ft_in":
                if is_baby:
                    height_ft = kwargs.get("height_ft") or 1
                    if "height_in" in kwargs:
                        height_in = kwargs["height_in"]
                    else:
                        height_in = round(random.uniform(6.0, 10.0), 1)
                else:
                    height_ft = kwargs.get("height_ft") or self.fake.random_int(
                        min=4, max=6
                    )
                    # Make inches int for 90% of cases, and float for 10% of cases
                    if "height_in" in kwargs:
                        height_in = kwargs["height_in"]
                    elif random.random() < 0.90:
                        height_in = self.fake.random_int(min=0, max=11)
                    else:
                        height_in = round(random.uniform(0.0, 11.9), 1)

                height_ft = int(height_ft) if height_ft is not None else 0
                height_in = float(height_in) if height_in is not None else 0.0

                height = height_ft * 12 + height_in

                notation_choice = random.choice(
                    [
                        "ft_in_short",
                        "ft_in_long",
                        "ft_in_comma",
                        "symbols_space",
                        "symbols_compact",
                    ]
                )
                if notation_choice == "ft_in_short":
                    height_display = f"{height_ft} ft {height_in} in"
                elif notation_choice == "ft_in_long":
                    height_display = f"{height_ft} feet {height_in} inches"
                elif notation_choice == "ft_in_comma":
                    height_display = f"{height_ft} feet, {height_in} inches"
                elif notation_choice == "symbols_space":
                    height_display = f"{height_ft}' {height_in}\""
                else:
                    height_display = f"{height_ft}'{height_in}\""

        return (
            weight,
            weight_unit,
            height,
            height_ft,
            height_in,
            height_unit,
            height_display,
        )

    def _generate_death_details(
        self, config: PatientGenConfig, kwargs: dict[str, Any]
    ) -> DeathDetails | None:
        died = kwargs.get("died")
        if died is None:
            died = random.random() < config.death_probability

        if not (died or kwargs.get("death_details")):
            return None

        cause = kwargs.get("cause_of_death") or random.choice(config.death_causes)
        autopsy_val = str(kwargs.get("autopsy_performed") or "Unknown")

        mapped_autopsy = config.autopsy_map.get(autopsy_val, autopsy_val)
        if isinstance(mapped_autopsy, list):
            autopsy = random.choice(mapped_autopsy)
        else:
            autopsy = mapped_autopsy

        return DeathDetails(
            cause_of_death=cause,
            date_of_death=kwargs.get("date_of_death")
            or self.fake.date_this_year().strftime(config.date_format),
            autopsy_performed=autopsy,
        )

    def _apply_masking_rules(
        self, config: PatientGenConfig, patient: Patient
    ) -> Patient:
        for field, rule in config.mask_rules.items():
            if hasattr(patient, field) or (
                patient.death_details and hasattr(patient.death_details, field)
            ):
                target: Patient | DeathDetails = patient
                if (
                    not hasattr(patient, field)
                    and patient.death_details
                    and hasattr(patient.death_details, field)
                ):
                    target = patient.death_details

                current_val = getattr(target, field)
                if current_val is None:
                    continue

                if isinstance(current_val, int | float):
                    setattr(target, field, None)
                elif isinstance(current_val, str):
                    if rule.startswith("pattern:"):
                        symbol = rule.split(":", 1)[1]
                        setattr(target, field, symbol * len(current_val))
                    else:
                        setattr(target, field, rule)
        return patient

    @classmethod
    def generate_from_df(cls, df: "pd.DataFrame") -> list[Patient]:
        """Generate patient profiles from a Pandas DataFrame representing batch

        configurations.
        """
        patients = []
        for _, row in df.iterrows():
            # Convert keys to str to satisfy mypy's dict[str, Any] requirement
            row_dict = {str(k): v for k, v in row.to_dict().items()}
            # Extract count, default to 1
            count = int(row_dict.pop("count", 1))

            # Clean and parse the config fields
            cleaned_config = _parse_config_row(row_dict)

            # Initialize config and generator
            config = PatientGenConfig.model_validate(cleaned_config)
            generator = cls(config=config)

            # Generate the requested count of patients
            for _ in range(count):
                patients.append(generator.generate())
        return patients

    # TODO: Add support to generate from JSONL files (similar to CSV batch
    # configuration)
    @classmethod
    def generate_from_csv(cls, csv_filepath: str) -> list[Patient]:
        """Generate patient profiles from a CSV batch configuration file."""
        df = pd.read_csv(csv_filepath)
        return cls.generate_from_df(df)

    @classmethod
    def generate_from_excel(
        cls, excel_filepath: str, sheet_name: str | None = None
    ) -> list[Patient]:
        """Generate patient profiles from an Excel batch configuration file."""
        # If sheet_name is None, try to find a sheet named 'patient' or 'Patient',
        # otherwise default to first sheet
        try:
            with pd.ExcelFile(excel_filepath) as xl:
                if sheet_name is None:
                    sheet_names_lower = [str(s).lower() for s in xl.sheet_names]
                    if "patient" in sheet_names_lower:
                        idx = sheet_names_lower.index("patient")
                        sheet_name = str(xl.sheet_names[idx])
        except Exception:
            pass

        df = cast(pd.DataFrame, pd.read_excel(excel_filepath, sheet_name=sheet_name))
        return cls.generate_from_df(df)


def _parse_config_row(row_dict: dict[str, Any]) -> dict[str, Any]:
    cleaned = {}
    for k, v in row_dict.items():
        if pd.isna(v) or v is None:
            continue
        # Convert values if they are strings
        if isinstance(v, str):
            v_stripped = v.strip()
            # Check if it looks like a JSON array or object
            if (v_stripped.startswith("{") and v_stripped.endswith("}")) or (
                v_stripped.startswith("[") and v_stripped.endswith("]")
            ):
                with contextlib.suppress(Exception):
                    v = json.loads(
                        v_stripped.replace("'", '"')
                    )  # support single quotes as well
            elif v_stripped.lower() == "true":
                v = True
            elif v_stripped.lower() == "false":
                v = False
        cleaned[k] = v
    return cleaned
