from vigilforms_data.generators.patient import PatientGenConfig, PatientGenerator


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
