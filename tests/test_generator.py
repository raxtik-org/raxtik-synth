from typing import Any

from pydantic import BaseModel

from vigilforms_data.generators import BaseGenerator, CaseGenerator
from vigilforms_data.models import AdverseEventCase


def test_case_generation() -> None:
    generator = CaseGenerator(seed=42)
    case = generator.generate_case()

    assert isinstance(case, AdverseEventCase)
    assert case.case_id is not None
    assert case.patient is not None
    assert case.products is not None
    assert len(case.products) > 0
    assert case.reactions is not None
    assert len(case.reactions) > 0
    assert "CASE-" in case.case_id


def test_exclude_section() -> None:
    generator = CaseGenerator(seed=42)
    generator.exclude_section("reporter")

    case = generator.generate_case()
    assert case.reporter is None
    assert case.patient is not None  # Other sections remain untouched


def test_register_custom_section() -> None:
    # 1. Define custom model
    class VaccineDetails(BaseModel):
        vaccine_name: str
        batch: str

    # 2. Define custom generator
    class CustomVaccineGenerator(BaseGenerator):
        def generate(self, **kwargs: Any) -> VaccineDetails:
            return VaccineDetails(vaccine_name="Vax-A", batch="B999")

    generator = CaseGenerator(seed=42)
    generator.register_section("vaccine_info", CustomVaccineGenerator())

    case = generator.generate_case()

    # Check that extra section was dynamically added and populated
    assert hasattr(case, "vaccine_info")
    assert case.vaccine_info.vaccine_name == "Vax-A"
    assert case.vaccine_info.batch == "B999"
