from pathlib import Path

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


def test_height_and_weight_units_metric() -> None:
    config = PatientGenConfig(
        unit_system="metric", include_height=True, height_format="cm"
    )
    generator = PatientGenerator(config=config)
    patient = generator.generate(height=175.5, weight=70.0)

    assert patient.weight == 70.0
    assert patient.weight_unit in ["kg", "kgs", "kilogram", "kilograms"]
    assert patient.height == 175.5
    assert patient.height_unit == "cm"
    assert patient.height_display == "175.5 cm"


def test_height_and_weight_units_imperial() -> None:
    # 1. Height in inches
    config_in = PatientGenConfig(
        unit_system="imperial", include_height=True, height_format="in"
    )
    generator_in = PatientGenerator(config=config_in)
    patient_in = generator_in.generate(height=70.0, weight=150.0)

    assert patient_in.weight == 150.0
    assert patient_in.weight_unit in ["lb", "lbs", "pound", "pounds"]
    assert patient_in.height == 70.0
    assert patient_in.height_unit == "in"
    assert patient_in.height_display == "70.0 in"

    # 2. Height in feet and inches
    config_ft = PatientGenConfig(
        unit_system="imperial", include_height=True, height_format="ft_in"
    )
    generator_ft = PatientGenerator(config=config_ft)
    patient_ft = generator_ft.generate(height_ft=5, height_in=10.5, weight=150.0)

    assert patient_ft.weight == 150.0
    assert patient_ft.weight_unit in ["lb", "lbs", "pound", "pounds"]
    assert patient_ft.height_ft == 5
    assert patient_ft.height_in == 10.5
    assert patient_ft.height == 70.5  # 5 * 12 + 10.5
    assert patient_ft.height_unit == "ft_in"
    assert patient_ft.height_display in [
        "5 ft 10.5 in",
        "5 feet 10.5 inches",
        "5 feet, 10.5 inches",
        "5' 10.5\"",
        "5'10.5\"",
    ]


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


def test_config_file_loaders(tmp_path: Path) -> None:
    # 1. Test JSON Loader
    json_path = tmp_path / "config.json"
    json_path.write_text('{"id_prefix": "JSON-", "include_height": true}')
    config_json = PatientGenConfig.from_json(str(json_path))
    assert config_json.id_prefix == "JSON-"
    assert config_json.include_height is True

    # 2. Test YAML Loader
    yaml_path = tmp_path / "config.yaml"
    yaml_path.write_text("id_prefix: 'YAML-'\ninclude_height: true\n")
    config_yaml = PatientGenConfig.from_yaml(str(yaml_path))
    assert config_yaml.id_prefix == "YAML-"
    assert config_yaml.include_height is True

    # 3. Test CSV Loader
    csv_path = tmp_path / "causes.csv"
    csv_path.write_text("adverse_events\nCardiac shock\nHepatotoxicity\n")
    causes = PatientGenConfig.from_csv(str(csv_path), "adverse_events")
    assert causes == ["Cardiac shock", "Hepatotoxicity"]

    # 4. Test XML Loader
    xml_path = tmp_path / "config.xml"
    xml_path.write_text(
        """
    <config>
        <id_prefix>XML-</id_prefix>
        <include_height>true</include_height>
        <death_causes>
            <item>Sepsis</item>
            <item>Stroke</item>
        </death_causes>
        <gender_probability>
            <Male>10.0</Male>
            <Female>80.0</Female>
            <Other>10.0</Other>
        </gender_probability>
    </config>
    """
    )
    config_xml = PatientGenConfig.from_xml(str(xml_path))
    assert config_xml.id_prefix == "XML-"
    assert config_xml.include_height is True
    assert config_xml.death_causes == ["Sepsis", "Stroke"]
    assert config_xml.gender_probability == {
        "Male": 10.0,
        "Female": 80.0,
        "Other": 10.0,
    }


def test_config_file_loaders_exceptions(tmp_path: Path) -> None:
    from vigilforms_data.generators.patient import PatientGenConfigError

    # Non-existent file
    with pytest.raises(PatientGenConfigError):
        PatientGenConfig.from_json("nonexistent.json")

    # Invalid format file
    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{invalid")
    with pytest.raises(PatientGenConfigError):
        PatientGenConfig.from_json(str(bad_json))

    # Schema validation error (e.g. invalid type for include_height)
    invalid_schema = tmp_path / "invalid_schema.json"
    invalid_schema.write_text('{"include_height": "not-a-boolean"}')
    with pytest.raises(PatientGenConfigError) as exc_info:
        PatientGenConfig.from_json(str(invalid_schema))
    assert "schema validation failed" in str(exc_info.value)
    assert "include_height" in str(exc_info.value)

    # Missing column in CSV
    csv_path = tmp_path / "missing.csv"
    csv_path.write_text("other_column\nval\n")
    with pytest.raises(PatientGenConfigError):
        PatientGenConfig.from_csv(str(csv_path), "missing_column")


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


def test_config_errors(tmp_path: Path) -> None:
    import unittest.mock

    import pandas as pd
    from vigilforms_data.generators.patient import (
        PatientGenConfig,
        PatientGenConfigError,
    )

    # 1. JSON errors
    invalid_json = tmp_path / "invalid.json"
    invalid_json.write_text("{invalid")
    with pytest.raises(PatientGenConfigError, match="Invalid JSON format"):
        PatientGenConfig.from_json(str(invalid_json))

    validation_err_json = tmp_path / "validation.json"
    validation_err_json.write_text('{"death_probability": "not_a_float"}')
    with pytest.raises(
        PatientGenConfigError, match="Configuration schema validation failed"
    ):
        PatientGenConfig.from_json(str(validation_err_json))

    # Not found
    with pytest.raises(PatientGenConfigError, match="Configuration file not found"):
        PatientGenConfig.from_json("nonexistent.json")

    # 2. YAML errors
    invalid_yaml = tmp_path / "invalid.yaml"
    invalid_yaml.write_text(":\n  - invalid")
    with pytest.raises(PatientGenConfigError, match="Invalid YAML format"):
        PatientGenConfig.from_yaml(str(invalid_yaml))

    validation_err_yaml = tmp_path / "validation.yaml"
    validation_err_yaml.write_text("death_probability: not_a_float")
    with pytest.raises(
        PatientGenConfigError, match="Configuration schema validation failed"
    ):
        PatientGenConfig.from_yaml(str(validation_err_yaml))

    with pytest.raises(PatientGenConfigError, match="Configuration file not found"):
        PatientGenConfig.from_yaml("nonexistent.yaml")

    # 3. CSV / Excel errors
    with pytest.raises(PatientGenConfigError, match="CSV file not found"):
        PatientGenConfig.from_csv("nonexistent.csv", "col")

    with pytest.raises(PatientGenConfigError, match="Excel file not found"):
        PatientGenConfig.from_excel("nonexistent.xlsx", "sheet", "col")

    # Excel column error
    excel_file = tmp_path / "test.xlsx"
    excel_file.touch()
    with unittest.mock.patch("pandas.read_excel") as mock_read_excel:
        mock_read_excel.return_value = pd.DataFrame({"other_col": [1, 2]})
        with pytest.raises(
            PatientGenConfigError, match="Column 'my_col' not found in sheet"
        ):
            PatientGenConfig.from_excel(str(excel_file), "sheet", "my_col")

    # Excel success (Line 149)
    with unittest.mock.patch("pandas.read_excel") as mock_read_excel:
        mock_read_excel.return_value = pd.DataFrame({"my_col": ["a", "b"]})
        res = PatientGenConfig.from_excel(str(excel_file), "sheet", "my_col")
        assert res == ["a", "b"]

    # 4. XML errors
    with pytest.raises(PatientGenConfigError, match="XML file not found"):
        PatientGenConfig.from_xml("nonexistent.xml")

    invalid_xml = tmp_path / "invalid.xml"
    invalid_xml.write_text("<root><child></root>")
    with pytest.raises(PatientGenConfigError, match="Invalid XML format"):
        PatientGenConfig.from_xml(str(invalid_xml))

    # XML schema validation error (element mapping invalid float)
    bad_val_xml = tmp_path / "bad.xml"
    bad_val_xml.write_text(
        "<root><gender_probability><Male>not_a_float</Male></gender_probability></root>"
    )
    with pytest.raises(
        PatientGenConfigError, match="Configuration schema validation failed for XML"
    ):
        PatientGenConfig.from_xml(str(bad_val_xml))

    # XML other validation error
    bad_prob_xml = tmp_path / "bad_prob.xml"
    bad_prob_xml.write_text(
        "<root><death_probability>not_a_float</death_probability></root>"
    )
    with pytest.raises(
        PatientGenConfigError, match="Configuration schema validation failed for XML"
    ):
        PatientGenConfig.from_xml(str(bad_prob_xml))

    # XML structure with other fields
    ok_xml = tmp_path / "ok.xml"
    ok_xml.write_text(
        "<root><include_patient_id>false</include_patient_id><gender_probability><Male>0.5</Male></gender_probability></root>"
    )
    config_xml = PatientGenConfig.from_xml(str(ok_xml))
    assert config_xml.include_patient_id is False

    # XML list mapping / subchild children (Line 180) and
    # non-gender_probability subchild (Line 190) and val.isdigit() (Line 201)
    complex_xml = tmp_path / "complex.xml"
    complex_xml.write_text(
        "<root>"
        "  <gender_map>"
        "    <Male><item>M</item><item>Male</item></Male>"
        "    <Female>F</Female>"
        "  </gender_map>"
        "  <id_prefix>abc</id_prefix>"
        "  <death_probability>1</death_probability>"
        "</root>"
    )
    config_complex = PatientGenConfig.from_xml(str(complex_xml))
    assert config_complex.gender_map["Male"] == ["M", "Male"]
    assert config_complex.gender_map["Female"] == "F"
    assert config_complex.id_prefix == "abc"
    assert config_complex.death_probability == 1.0

    # General exceptions (except Exception as e) triggered by passing
    # wrong type (int) as filepath
    with pytest.raises(
        PatientGenConfigError, match="Failed to load configuration from"
    ):
        PatientGenConfig.from_json(123)  # type: ignore

    with pytest.raises(
        PatientGenConfigError, match="Failed to load configuration from"
    ):
        PatientGenConfig.from_yaml(123)  # type: ignore

    with pytest.raises(PatientGenConfigError, match="Failed to load CSV data from"):
        PatientGenConfig.from_csv(123, "col")  # type: ignore

    with pytest.raises(PatientGenConfigError, match="Failed to load Excel data from"):
        PatientGenConfig.from_excel(123, "sheet", "col")  # type: ignore

    with pytest.raises(PatientGenConfigError, match="Failed to parse XML from"):
        PatientGenConfig.from_xml(123)  # type: ignore

    # XML validation general exception (Line 211-212)
    with (
        unittest.mock.patch.object(
            PatientGenConfig,
            "model_validate",
            side_effect=RuntimeError("Validation crash"),
        ),
        pytest.raises(
            PatientGenConfigError, match="Failed to validate configuration from XML"
        ),
    ):
        PatientGenConfig.from_xml(str(ok_xml))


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

        # Write CSV
        df = pd.DataFrame(
            [
                {"count": 2, "locale": "en_US", "unit_system": "imperial"},
                {"count": 1, "locale": "es_ES", "unit_system": "metric"},
            ]
        )
        df.to_csv(csv_filepath, index=False)

        # Write Excel with multiple sheets
        with pd.ExcelWriter(excel_filepath, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="patient", index=False)

        # Test generate_from_csv
        patients_csv = PatientGenerator.generate_from_csv(csv_filepath)
        assert len(patients_csv) == 3
        assert patients_csv[0].weight_unit in ["lb", "lbs", "pound", "pounds"]
        assert patients_csv[2].weight_unit in ["kg", "kgs", "kilogram", "kilograms"]

        # Test generate_from_excel
        patients_excel = PatientGenerator.generate_from_excel(
            excel_filepath, sheet_name="patient"
        )
        assert len(patients_excel) == 3
        assert patients_excel[0].weight_unit in ["lb", "lbs", "pound", "pounds"]
        assert patients_excel[2].weight_unit in ["kg", "kgs", "kilogram", "kilograms"]
