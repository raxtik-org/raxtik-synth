import pytest

from vigilforms_data.generators.patient import PatientGenConfig, PatientGenerator
from vigilforms_data.models.patient import Patient


def test_patient_generator_defaults() -> None:
    generator = PatientGenerator()
    patient = generator.generate()

    assert isinstance(patient, Patient)
    assert patient.patient_id is not None
    assert patient.full_name is not None
    assert patient.age is not None
    assert patient.gender in ["Male", "M", "Female", "F", "Other", "O"]
    assert patient.weight is None or isinstance(patient.weight, float)
    assert patient.weight_unit is None or patient.weight_unit in [
        "kg",
        "kgs",
        "kilogram",
        "kilograms",
        "g",
        "grams",
        "gram",
        "lb",
        "lbs",
        "pound",
        "pounds",
        "oz",
        "ounces",
    ]
    assert patient.height is None  # False by default


def test_patient_id_prefix_suffix() -> None:
    config = PatientGenConfig(id_prefix="TEST-", id_suffix="-XYZ")
    generator = PatientGenerator(config=config)
    patient = generator.generate(patient_id="1234")

    assert patient.patient_id == "TEST-1234-XYZ"


def test_name_formatting() -> None:
    config = PatientGenConfig(
        include_salutation=True,
        include_first_name=True,
        include_middle_name=True,
        include_last_name=True,
        salutations_pool=["Dr."],
    )
    generator = PatientGenerator(config=config)
    patient = generator.generate(
        first_name="John", middle_name="Michael", last_name="Doe", age=30
    )

    assert patient.salutation == "Dr."
    assert patient.first_name == "John"
    assert patient.middle_name == "Michael"
    assert patient.last_name == "Doe"
    assert patient.full_name == "Dr. John Michael Doe"


def test_fuzzy_gender_mapping() -> None:
    config = PatientGenConfig(gender_map={"Male": ["M_SHORT"], "Female": ["F_SHORT"]})
    generator = PatientGenerator(config=config)

    # Test Male mapping
    patient_m = generator.generate(gender="Male")
    assert patient_m.gender == "M_SHORT"

    # Test Female mapping
    patient_f = generator.generate(gender="Female")
    assert patient_f.gender == "F_SHORT"


def test_autopsy_fuzzy_mapping() -> None:
    config = PatientGenConfig(
        autopsy_map={"Yes": ["Y_CODE"], "No": ["N_CODE"], "Unknown": ["UNK_CODE"]}
    )
    generator = PatientGenerator(config=config)

    patient = generator.generate(died=True, autopsy_performed="Yes")
    assert patient.death_details is not None
    assert patient.death_details.autopsy_performed == "Y_CODE"


def test_field_and_pattern_masking() -> None:
    config = PatientGenConfig(
        mask_rules={
            "patient_id": "HIDDEN_ID",
            "first_name": "pattern:*",
            "age": "HIDDEN_AGE",  # Age is numeric, so should map to None
        }
    )
    generator = PatientGenerator(config=config)
    patient = generator.generate(patient_id="12345", first_name="John", age=45)

    assert patient.patient_id == "HIDDEN_ID"
    assert patient.first_name == "****"  # length of "John" is 4
    assert patient.age is None


def test_patient_generator_exceptions() -> None:
    from vigilforms_data.generators.patient import PatientGenerationError

    generator = PatientGenerator()

    # Pass an unhashable or invalid value that might trigger errors or conversion issues
    # Passing an unhashable list for gender should be handled by converting to str,
    # but we can test exception wrapper by passing invalid configuration or
    # triggering validation error
    with pytest.raises(PatientGenerationError):
        # Trigger validation/value error during Patient instantiation (e.g.,
        # invalid age type)
        generator.generate(age="invalid_age")


def test_call_time_config_override() -> None:
    generator = PatientGenerator()
    # Call-time config override for id_prefix
    patient = generator.generate(id_prefix="SYS-", patient_id="7777")
    assert patient.patient_id == "SYS-7777"


def test_baby_patient_generation() -> None:
    generator_metric = PatientGenerator(
        config=PatientGenConfig(unit_system="metric", include_height=True)
    )
    # Generate baby in metric with unit "g" or "grams"
    baby_metric = generator_metric.generate(age=2, age_unit="Days", weight_unit="g")
    assert baby_metric.age == 2
    assert baby_metric.age_unit == "Days"
    if baby_metric.weight is not None:
        assert baby_metric.weight >= 2000.0 and baby_metric.weight <= 4500.0

    generator_imperial = PatientGenerator(
        config=PatientGenConfig(unit_system="imperial", include_height=True)
    )
    # Generate baby in imperial with unit "oz"
    baby_imperial = generator_imperial.generate(
        age=3, age_unit="Months", weight_unit="oz"
    )
    assert baby_imperial.age == 3
    assert baby_imperial.age_unit == "Months"
    if baby_imperial.weight is not None:
        assert baby_imperial.weight >= 70.0 and baby_imperial.weight <= 160.0


def test_generator_edge_cases() -> None:
    import random
    import unittest.mock

    from vigilforms_data.generators.patient import (
        PatientGenConfig,
        PatientGenerationError,
        PatientGenerator,
    )

    random.seed(42)

    # 1. generate() raising non-PatientGenerationError wraps in PatientGenerationError
    generator = PatientGenerator()
    with (
        unittest.mock.patch.object(
            generator, "_generate", side_effect=ValueError("Unexpected test error")
        ),
        pytest.raises(
            PatientGenerationError,
            match="Failed to generate patient profile: Unexpected test error",
        ),
    ):
        generator.generate()

    # generate() raising PatientGenerationError is re-raised directly (Line 228)
    with unittest.mock.patch.object(
        generator, "_generate", side_effect=PatientGenerationError("Direct error")
    ):
        with pytest.raises(PatientGenerationError, match="Direct error") as exc_info:
            generator.generate()
        assert (
            not hasattr(exc_info.value, "__cause__") or exc_info.value.__cause__ is None
        )

    # 2. include_patient_id is False
    cfg_no_id = PatientGenConfig(include_patient_id=False)
    gen_no_id = PatientGenerator(config=cfg_no_id)
    pat_no_id = gen_no_id.generate()
    assert pat_no_id.patient_id is None

    # 3. Age generation random branches
    with unittest.mock.patch("random.random", side_effect=[0.01, 0.6, 0.99]):
        age1, unit1 = generator._generate_demographics({})
        assert unit1 == "Months"
        age2, unit2 = generator._generate_demographics({})
        assert unit2 == "Years"

    # 4. Gender mapping: mapped_genders is a string, not list
    cfg_gender_str = PatientGenConfig(gender_map={"Male": "M_str"})
    gen_gender_str = PatientGenerator(config=cfg_gender_str)
    pat_gender_str = gen_gender_str.generate(gender="Male")
    assert pat_gender_str.gender == "M_str"

    # 5. Imperial baby weight generation when weight is None and weight_unit is lb
    cfg_imp = PatientGenConfig(
        unit_system="imperial", include_height=True, height_format="ft_in"
    )
    gen_imp = PatientGenerator(config=cfg_imp)

    # Force should_include_weight to be True by patching random.random to return 0.1
    with unittest.mock.patch("random.random", return_value=0.1):
        baby_lb = gen_imp.generate(age=2, age_unit="Months", weight_unit="lb")
        assert baby_lb.weight_unit == "lb"
        if baby_lb.weight is not None:
            assert 4.5 <= baby_lb.weight <= 10.0

    # 6. Metric baby weight generation when weight_unit is kg (non-g) for a baby
    cfg_metric = PatientGenConfig(
        unit_system="metric", include_height=True, height_format="cm"
    )
    gen_metric = PatientGenerator(config=cfg_metric)
    with unittest.mock.patch("random.random", return_value=0.1):
        baby_kg = gen_metric.generate(age=2, age_unit="Months", weight_unit="kg")
        assert baby_kg.weight_unit == "kg"
        if baby_kg.weight is not None:
            assert 2.0 <= baby_kg.weight <= 4.5

    # 7. Height in "in" for a baby
    cfg_in = PatientGenConfig(include_height=True, height_format="in")
    gen_in = PatientGenerator(config=cfg_in)
    with unittest.mock.patch("random.random", return_value=0.1):
        baby_in = gen_in.generate(age=2, age_unit="Months")
        assert baby_in.height_unit == "in"
        if baby_in.height is not None:
            assert 17.5 <= baby_in.height <= 22.0

    # 8. Height in "ft_in" with various branches
    pat_ft_in_kw = gen_imp.generate(age=30, age_unit="Years", height_ft=5, height_in=7)
    assert pat_ft_in_kw.height_ft == 5
    assert pat_ft_in_kw.height_in == 7.0
    assert pat_ft_in_kw.height == 67.0

    with unittest.mock.patch("random.random", return_value=0.95):
        pat_ft_in_float = gen_imp.generate(age=30, age_unit="Years", height_ft=5)
        assert pat_ft_in_float.height is not None

    for notation in [
        "ft_in_short",
        "ft_in_long",
        "ft_in_comma",
        "symbols_space",
        "symbols_compact",
    ]:
        with unittest.mock.patch("random.choice", return_value=notation):
            pat_not = gen_imp.generate(
                age=30, age_unit="Years", height_ft=5, height_in=6
            )
            if notation == "ft_in_short":
                assert pat_not.height_display == "5 ft 6.0 in"
            elif notation == "ft_in_long":
                assert pat_not.height_display == "5 feet 6.0 inches"
            elif notation == "ft_in_comma":
                assert pat_not.height_display == "5 feet, 6.0 inches"
            elif notation == "symbols_space":
                assert pat_not.height_display == "5' 6.0\""
            elif notation == "symbols_compact":
                assert pat_not.height_display == "5'6.0\""

    # 9. Masking rules: field value is None or target field in death_details
    cfg_mask = PatientGenConfig(
        death_probability=1.0,
        death_causes=["Heart Attack"],
        mask_rules={"cause_of_death": "MASKED", "middle_name": "MASKED"},
    )
    gen_mask = PatientGenerator(config=cfg_mask)
    pat_mask = gen_mask.generate(died=True, middle_name=None)
    assert pat_mask.middle_name is None
    assert pat_mask.death_details is not None
    assert pat_mask.death_details.cause_of_death == "MASKED"

    # 10. Additional specific coverage tests (Lines 376, 436, 445, 489)
    # Line 376: baby random weight unit selection imperial (when weight_unit is None)
    with unittest.mock.patch("random.random", return_value=0.1):
        baby_rand_imp = gen_imp.generate(age=2, age_unit="Months")
        assert baby_rand_imp.weight_unit in ["lb", "lbs", "oz", "ounces"]

    # Line 436: baby height_in in kwargs
    baby_height_kw = gen_imp.generate(age=2, age_unit="Months", height_in=8.0)
    assert baby_height_kw.height_in == 8.0

    # Line 445: height_in random integer case (when random.random() < 0.90)
    with unittest.mock.patch("random.random", return_value=0.5):
        pat_ft_in_int = gen_imp.generate(age=30, age_unit="Years", height_ft=5)
        assert pat_ft_in_int.height is not None

    # Line 489: autopsy mapping string
    pat_autopsy_str = gen_imp.generate(died=True, autopsy_performed="Maybe")
    assert pat_autopsy_str.death_details is not None
    assert pat_autopsy_str.death_details.autopsy_performed == "Maybe"

    # Line 300: Explicit salutation for baby
    baby_explicit_salutation = generator.generate(
        age=0, age_unit="Days", salutation="Baby"
    )
    assert baby_explicit_salutation.salutation == "Baby"

    # Line 430: Adult height in "in"
    with unittest.mock.patch("random.random", return_value=0.1):
        adult_in = gen_in.generate(age=30, age_unit="Years")
        assert adult_in.height_unit == "in"
        if adult_in.height is not None:
            assert 59.0 <= adult_in.height <= 77.0

    # Test custom Faker locale and custom date_format
    cfg_locale_date = PatientGenConfig(
        locale="es_ES", date_format="%d/%m/%Y", death_probability=1.0
    )
    gen_locale_date = PatientGenerator(config=cfg_locale_date)
    pat_locale_date = gen_locale_date.generate(died=True)

    # Assert date format is DD/MM/YYYY
    assert pat_locale_date.death_details is not None
    date_str = pat_locale_date.death_details.date_of_death
    assert date_str is not None
    import datetime

    # This will raise ValueError if date_str is not in %d/%m/%Y format
    parsed_date = datetime.datetime.strptime(date_str, "%d/%m/%Y")
    assert parsed_date is not None

    # Test batch generation from CSV and Excel
    import os
    import tempfile

    import pandas as pd

    with tempfile.TemporaryDirectory() as tmpdir:
        csv_filepath = os.path.join(tmpdir, "test_batch.csv")
        excel_filepath = os.path.join(tmpdir, "test_batch.xlsx")

        # Write CSV — explicit adult age makes weight_unit pool deterministic
        df = pd.DataFrame(
            [
                {
                    "count": 2,
                    "locale": "en_US",
                    "unit_system": "imperial",
                    "age": 30,
                    "age_unit": "Years",
                },
                {
                    "count": 1,
                    "locale": "es_ES",
                    "unit_system": "metric",
                    "age": 30,
                    "age_unit": "Years",
                },
            ]
        )
        df.to_csv(csv_filepath, index=False)

        # Write Excel with multiple sheets
        with pd.ExcelWriter(excel_filepath, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="patient", index=False)

        # Test generate_from_csv
        patients_csv = PatientGenerator.generate_from_csv(csv_filepath)
        assert len(patients_csv) == 3
        assert patients_csv[0].weight_unit is None or patients_csv[0].weight_unit in [
            "lb",
            "lbs",
            "pound",
            "pounds",
        ]
        assert patients_csv[2].weight_unit is None or patients_csv[2].weight_unit in [
            "kg",
            "kgs",
            "kilogram",
            "kilograms",
        ]

        # Test generate_from_excel
        patients_excel = PatientGenerator.generate_from_excel(
            excel_filepath, sheet_name="patient"
        )
        assert len(patients_excel) == 3
        assert patients_excel[0].weight_unit is None or patients_excel[
            0
        ].weight_unit in ["lb", "lbs", "pound", "pounds"]
        assert patients_excel[2].weight_unit is None or patients_excel[
            2
        ].weight_unit in ["kg", "kgs", "kilogram", "kilograms"]
