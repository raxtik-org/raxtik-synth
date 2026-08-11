import unittest.mock
from pathlib import Path

import pandas as pd
import pytest

from vigilforms_data.generators.patient import PatientGenConfig, PatientGenConfigError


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


def test_config_errors(tmp_path: Path) -> None:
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

    # Excel success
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

    # XML list mapping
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

    # General exceptions triggered by passing wrong type
    with pytest.raises(
        PatientGenConfigError, match="Failed to load configuration from"
    ):
        PatientGenConfig.from_json(123)  # type: ignore[arg-type]  # noqa: arg-type

    with pytest.raises(
        PatientGenConfigError, match="Failed to load configuration from"
    ):
        PatientGenConfig.from_yaml(123)  # type: ignore[arg-type]  # noqa: arg-type

    with pytest.raises(PatientGenConfigError, match="Failed to load CSV data from"):
        PatientGenConfig.from_csv(123, "col")  # type: ignore[arg-type]  # noqa: arg-type

    with pytest.raises(PatientGenConfigError, match="Failed to load Excel data from"):
        PatientGenConfig.from_excel(123, "sheet", "col")  # type: ignore[arg-type]  # noqa: arg-type

    with pytest.raises(PatientGenConfigError, match="Failed to parse XML from"):
        PatientGenConfig.from_xml(123)  # type: ignore[arg-type]  # noqa: arg-type

    # XML validation general exception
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
