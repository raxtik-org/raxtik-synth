import random
from typing import Any, cast

import pandas as pd
from faker import Faker

from vigilforms_data.generators.base import BaseGenerator, fake
from vigilforms_data.generators.patient.config import PatientGenConfig
from vigilforms_data.generators.patient.exceptions import PatientGenerationError
from vigilforms_data.generators.utils import parse_config_row
from vigilforms_data.models.patient import DeathDetails, Patient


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

        # Gender
        gender = self._generate_gender(config, kwargs)

        # 2. Names & Initials
        salutation, first_name, middle_name, last_name, full_name, initials = (
            self._generate_names(config, is_baby, gender, age, age_unit, kwargs)
        )

        # 3. Patient ID
        patient_id = self._generate_id(config, kwargs)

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

        # Date of Birth (DOB)
        dob = kwargs.get("dob")
        if not dob and age is not None:
            if age_unit == "Years":
                birth_year = max(1900, 2024 - int(age))
                month = self.fake.random_int(min=1, max=12)
                day = self.fake.random_int(min=1, max=28)
                dob = f"{birth_year}-{month:02d}-{day:02d}"
            elif age_unit == "Months":
                birth_year = 2024
                month = max(1, 12 - min(int(age), 11))
                day = self.fake.random_int(min=1, max=28)
                dob = f"{birth_year}-{month:02d}-{day:02d}"
            elif age_unit == "Days":
                dob = "2024-01-01"

        # Construct Patient
        patient = Patient(
            patient_id=patient_id,
            initials=initials,
            salutation=salutation,
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            full_name=full_name,
            age=age,
            age_unit=age_unit,
            dob=dob,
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
        self,
        config: PatientGenConfig,
        is_baby: bool,
        gender: str | None,
        age: int | None,
        age_unit: str | None,
        kwargs: dict[str, Any],
    ) -> tuple[str | None, str | None, str | None, str | None, str | None, str | None]:
        gender_lower = (gender or "").lower()
        is_female = gender_lower == "f" or any(
            x in gender_lower
            for x in ["female", "fem", "mujer", "woman", "sra", "mrs", "ms"]
        )
        is_male = gender_lower == "m" or any(
            x in gender_lower for x in ["male", "hombre", "man", "sr", "mr", "masc"]
        )

        salutation = None
        if kwargs.get("salutation"):
            salutation = kwargs.get("salutation")
        elif config.include_salutation and not is_baby:
            # Pediatric patients (< 18 years, or months/days) should not have adult titles like Mr./Mrs./Prof.
            is_child = (age_unit in ["Days", "Months"]) or (
                age is not None and age < 18
            )

            if is_child:
                # Pediatric salutations or None
                if is_male:
                    salutation = random.choice(["Master", None])
                elif is_female:
                    salutation = random.choice(["Miss", None])
                else:
                    salutation = None
            else:
                # Adult salutations strictly matching gender
                if is_male:
                    male_salutations = [
                        s
                        for s in config.salutations_pool
                        if s in ["Mr.", "Dr.", "Prof."]
                    ]
                    salutation = random.choice(male_salutations or ["Mr."])
                elif is_female:
                    female_salutations = [
                        s
                        for s in config.salutations_pool
                        if s in ["Mrs.", "Ms.", "Miss", "Dr.", "Prof."]
                    ]
                    salutation = random.choice(female_salutations or ["Ms.", "Mrs."])
                else:
                    salutation = random.choice(config.salutations_pool)

        first_name = None
        if config.include_first_name:
            if kwargs.get("first_name"):
                first_name = kwargs.get("first_name")
            elif is_female:
                first_name = self.fake.first_name_female()
            elif is_male:
                first_name = self.fake.first_name_male()
            else:
                first_name = self.fake.first_name()

        middle_name = None
        if config.include_middle_name:
            if kwargs.get("middle_name"):
                middle_name = kwargs.get("middle_name")
            elif is_female:
                middle_name = self.fake.first_name_female()
            elif is_male:
                middle_name = self.fake.first_name_male()
            else:
                middle_name = self.fake.first_name()

        last_name = None
        if config.include_last_name:
            last_name = kwargs.get("last_name") or self.fake.last_name()

        name_parts = [salutation, first_name, middle_name, last_name]
        full_name = " ".join([p for p in name_parts if p is not None]) or None

        # Initials (D.1: e.g. J.D. or J.M.)
        initials = None
        if first_name and last_name:
            initials = f"{first_name[0].upper()}.{last_name[0].upper()}."
        elif first_name:
            initials = f"{first_name[0].upper()}."
        elif last_name:
            initials = f"{last_name[0].upper()}."

        return salutation, first_name, middle_name, last_name, full_name, initials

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
        patients: list[Patient] = []
        for _, row in df.iterrows():
            # Convert keys to str to satisfy mypy's dict[str, Any] requirement
            row_dict = {str(k): v for k, v in row.to_dict().items()}
            # Extract count, default to 1
            count = int(row_dict.pop("count", 1))

            # Clean and parse the config fields
            cleaned_config = parse_config_row(row_dict)

            # Separate config settings from generation kwargs
            config_data: dict[str, Any] = {}
            gen_kwargs: dict[str, Any] = {}
            config_fields = PatientGenConfig.model_fields
            for k, v in cleaned_config.items():
                if k in config_fields:
                    config_data[k] = v
                else:
                    gen_kwargs[k] = v

            # Initialize config and generator
            config = PatientGenConfig.model_validate(config_data)
            generator = cls(config=config)

            # Generate the requested count of patients
            for _ in range(count):
                patients.append(generator.generate(**gen_kwargs))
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
