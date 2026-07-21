from vigilforms_data.generator import CaseGenerator
from vigilforms_data.models import AdverseEventCase


def test_case_generation() -> None:
    generator = CaseGenerator(seed=42)
    case = generator.generate_case()
    
    assert isinstance(case, AdverseEventCase)
    assert case.case_id is not None
    assert len(case.products) > 0
    assert len(case.reactions) > 0
    assert "CASE-" in case.case_id
