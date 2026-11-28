from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from vigilforms_data.generators.case import CaseGenerator
from vigilforms_data.models.case import AdverseEventCase
from vigilforms_data.sources.base import BaseCaseSource
from vigilforms_data.sources.faers import FAERSSource


class DummySource(BaseCaseSource):
    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        from vigilforms_data.generators.case import CaseGenerator

        # Returns a valid case
        return CaseGenerator().generate_case()


def test_synthetic_source_default() -> None:
    gen = CaseGenerator()
    assert gen.source_type == "synthetic"
    case = gen.generate_case()
    assert isinstance(case, AdverseEventCase)
    assert case.case_id.startswith("CASE-")
    assert case.patient is not None
    assert case.reporters is not None
    assert len(case.reporters) >= 1


def test_custom_source_instance() -> None:
    dummy = DummySource()
    gen = CaseGenerator(source=dummy)
    assert gen.source_type is dummy
    case = gen.generate_case()
    assert isinstance(case, AdverseEventCase)


def test_unsupported_source_raises() -> None:
    with (
        pytest.raises(ValueError, match="Unsupported case source"),
        patch(
            "vigilforms_data.sources.faers.FAERSSource.__init__",
            side_effect=ValueError("not found"),
        ),
    ):
        CaseGenerator(source="nonexistent_source_xyz")


def test_faers_source_mocked() -> None:
    sample_records = [
        {
            "primary_id": 10001,
            "case_id": 20001,
            "age": 58.0,
            "gender": "Female",
            "event_date": "2004-03-12",
            "init_fda_dt": "2004-03-15",
            "reporter_country": "United States",
            "suspect_drug": "Lipitor",
            "route": "Oral",
            "dose": "20 mg daily",
            "adverse_reaction": "Rhabdomyolysis",
            "outcome_code": "HO",
            "outcome_label": "Hospitalization - Initial or Prolonged",
            "is_serious": 1,
            "ich_seriousness_category": "Hospitalization",
            "rpsr_cod": "HP",
        }
    ]

    mock_df = MagicMock()
    mock_df.to_dicts.return_value = sample_records

    mock_client_instance = MagicMock()
    mock_client_instance.query.return_value = mock_df
    mock_client_instance.__enter__.return_value = mock_client_instance
    mock_client_instance.__exit__.return_value = None

    with patch("raxtik_etl.FAERS", return_value=mock_client_instance):
        source = FAERSSource(period="2004Q1", enrich_pii=True)
        case = source.generate_case()

        assert isinstance(case, AdverseEventCase)
        assert case.case_id == "FAERS-20001"
        assert case.patient is not None
        assert case.patient.age == 58
        assert case.patient.gender in ("Female", "F")
        assert case.products is not None
        assert case.products[0].product_name == "Lipitor"
        assert case.products[0].dosage == "20 mg daily"
        assert case.reactions is not None
        assert case.reactions[0].reaction_term == "Rhabdomyolysis"
        assert case.seriousness is not None
        assert case.seriousness.hospitalization is True
        assert case.event_country == "United States"
        assert case.reporters is not None
        assert len(case.reporters) >= 1
        assert case.tests is not None
        assert len(case.tests) >= 1
        assert case.causality is not None
        assert len(case.causality) >= 1
        assert case.narrative is not None
        assert "Lipitor" in case.narrative.narrative_summary


def test_case_generator_with_faers_source() -> None:
    sample_records = [
        {
            "primary_id": 10002,
            "case_id": 20002,
            "age": 72.0,
            "gender": "Male",
            "event_date": "2004-01-20",
            "suspect_drug": "Warfarin",
            "route": "Oral",
            "dose": "5 mg",
            "adverse_reaction": "Haemorrhage",
            "outcome_code": "LT",
            "outcome_label": "Life-Threatening",
            "is_serious": 1,
            "reporter_country": "Canada",
        }
    ]

    mock_df = MagicMock()
    mock_df.to_dicts.return_value = sample_records

    mock_client_instance = MagicMock()
    mock_client_instance.query.return_value = mock_df
    mock_client_instance.__enter__.return_value = mock_client_instance
    mock_client_instance.__exit__.return_value = None

    with patch("raxtik_etl.FAERS", return_value=mock_client_instance):
        gen = CaseGenerator(source="faers", period="2004Q1", enrich_pii=False)
        case = gen.generate_case()

        assert case.case_id == "FAERS-20002"
        assert case.patient is not None
        assert case.patient.age == 72
        assert case.patient.gender in ("Male", "M")
        assert case.patient.first_name == "[REDACTED]"
        assert case.products is not None
        assert case.products[0].product_name == "Warfarin"
        assert case.reactions is not None
        assert case.reactions[0].reaction_term == "Haemorrhage"
        assert case.seriousness is not None
        assert case.seriousness.life_threatening is True
