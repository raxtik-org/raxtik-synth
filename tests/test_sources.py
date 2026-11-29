import sys
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from raxtik_synth.generators.case import CaseGenerator
from raxtik_synth.models.case import AdverseEventCase
from raxtik_synth.models.drug import Product
from raxtik_synth.models.event import Reaction, SeriousnessCriteria
from raxtik_synth.sources.base import (
    BaseCaseSource,
    CaseSourceType,
    register_case_source,
)
from raxtik_synth.sources.faers import ETLLookupSource, FAERSSource


@contextmanager
def mock_faers_client(mock_client_instance: Any) -> Generator[Any, None, None]:
    mock_raxtik_etl = MagicMock()
    mock_raxtik_etl.FAERS.return_value = mock_client_instance
    with patch.dict(sys.modules, {"raxtik_etl": mock_raxtik_etl}):
        yield mock_client_instance


class DummySource(BaseCaseSource):
    def get_case_demographics(self) -> dict[str, Any]:
        return {"case_id": "DUMMY-1", "age": 40, "gender": "Female"}

    def get_products(self) -> list[Product]:
        return [
            Product(
                product_name="Aspirin",
                dosage="100mg",
                route="Oral",
                is_suspect=True,
            )
        ]

    def get_reactions_and_seriousness(
        self,
    ) -> tuple[list[Reaction], SeriousnessCriteria]:
        return [
            Reaction(
                reaction_term="Nausea",
                reported_reaction="Nausea",
                outcome="Recovered",
            )
        ], SeriousnessCriteria(other_serious=False)

    def generate_case(self, **kwargs: Any) -> AdverseEventCase:
        from raxtik_synth.generators.case import CaseGenerator

        return CaseGenerator().generate_case()


def test_synthetic_source_default() -> None:
    gen = CaseGenerator()
    assert gen.source_type == CaseSourceType.SYNTHETIC
    case = gen.generate_case()
    assert isinstance(case, AdverseEventCase)
    assert case.case_id.startswith("CASE-")
    assert case.patient is not None
    assert case.reporters is not None
    assert len(case.reporters) >= 1


def test_synthetic_source_enum() -> None:
    gen = CaseGenerator(source=CaseSourceType.SYNTHETIC)
    assert gen.source_type == CaseSourceType.SYNTHETIC
    case = gen.generate_case()
    assert isinstance(case, AdverseEventCase)


def test_custom_source_instance() -> None:
    dummy = DummySource()
    gen = CaseGenerator(source=dummy)
    assert gen.source_type is dummy
    case = gen.generate_case()
    assert isinstance(case, AdverseEventCase)


def test_unsupported_source_raises() -> None:
    with pytest.raises(ValueError, match="Unsupported case source"):
        CaseGenerator(source="nonexistent_source_xyz")


def test_custom_registered_source() -> None:
    register_case_source("mock_custom", DummySource)
    gen = CaseGenerator(source="mock_custom")
    assert isinstance(gen._source_instance, DummySource)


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

    with mock_faers_client(mock_client_instance):
        source = FAERSSource(period="2004Q1", tier="silver", enrich_pii=True)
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
        assert case.tests is None
        assert case.causality is None
        assert case.narrative is not None
        # Verify narrative contains clinical details generated via NarrativeGenerator
        assert case.narrative.narrative_summary is not None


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

    with mock_faers_client(mock_client_instance):
        gen = CaseGenerator(
            source=CaseSourceType.FAERS, period="2004Q1", enrich_pii=False
        )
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


def test_etl_lookup_source() -> None:
    mock_df = MagicMock()
    mock_df.__getitem__.return_value.to_list.return_value = [
        "Aspirin",
        "Lipitor",
        "Metformin",
    ]

    mock_client_instance = MagicMock()
    mock_client_instance.query.return_value = mock_df
    mock_client_instance.__enter__.return_value = mock_client_instance
    mock_client_instance.__exit__.return_value = None

    with mock_faers_client(mock_client_instance):
        lookup = ETLLookupSource(table_name="drug", column_name="reported_drug_name")
        random_item = lookup.get_random()
        assert random_item in ["Aspirin", "Lipitor", "Metformin"]

        sample = lookup.get_sample(2)
        assert len(sample) == 2
        for item in sample:
            assert item in ["Aspirin", "Lipitor", "Metformin"]


def test_faers_source_preserves_none_fields() -> None:
    """Verify that absent/null fields in FAERS records remain None instead of injecting fake defaults."""
    records_with_nulls = [
        {
            "primary_id": 99999,
            "case_id": 88888,
            "age": None,
            "gender": None,
            "event_date": None,
            "init_fda_dt": None,
            "reporter_country": None,
            "suspect_drug": "Omeprazole",
            "route": None,
            "dose": None,
            "adverse_reaction": None,
            "outcome_code": None,
            "outcome_label": None,
            "is_serious": 0,
        }
    ]

    mock_df = MagicMock()
    mock_df.to_dicts.return_value = records_with_nulls

    mock_client_instance = MagicMock()
    mock_client_instance.query.return_value = mock_df
    mock_client_instance.__enter__.return_value = mock_client_instance
    mock_client_instance.__exit__.return_value = None

    with mock_faers_client(mock_client_instance):
        source = FAERSSource(period="2004Q1")
        demo = source.get_case_demographics()
        assert demo["age"] is None
        assert demo["gender"] is None
        assert demo["event_date"] is None
        assert demo["country"] is None

        products = source.get_products()
        assert products[0].product_name == "Omeprazole"
        assert products[0].dosage is None
        assert products[0].route is None
        assert products[0].start_date is None

        reactions, seriousness = source.get_reactions_and_seriousness()
        assert reactions[0].reaction_term == ""
        assert reactions[0].reported_reaction is None
        assert reactions[0].onset_date is None
        assert reactions[0].outcome is None
        assert seriousness.other_serious is False


def test_seriousness_criteria_from_outcome_codes() -> None:
    """Verify SeriousnessCriteria.from_outcome_codes mapping of standard FDA/ICH codes."""
    assert SeriousnessCriteria.from_outcome_codes("DE").death is True
    assert SeriousnessCriteria.from_outcome_codes("LT").life_threatening is True
    assert SeriousnessCriteria.from_outcome_codes("HO").hospitalization is True
    assert SeriousnessCriteria.from_outcome_codes("DS").disability is True
    assert SeriousnessCriteria.from_outcome_codes("CA").congenital_anomaly is True
    assert SeriousnessCriteria.from_outcome_codes("RI").required_intervention is True
    assert SeriousnessCriteria.from_outcome_codes("OT").other_serious is True

    # Multi-code mapping
    multi = SeriousnessCriteria.from_outcome_codes(["HO", "DE"])
    assert multi.hospitalization is True
    assert multi.death is True
    assert multi.life_threatening is False

    # None and empty
    assert SeriousnessCriteria.from_outcome_codes(None).death is False
    assert SeriousnessCriteria.from_outcome_codes("").other_serious is False
