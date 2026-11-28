from pathlib import Path
from typing import Any

from pydantic import BaseModel

from vigilforms_data.generators import CaseGenerator
from vigilforms_data.generators.base import BaseGenerator, BaseLookupSource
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
    generator.exclude_section("reporters")

    case = generator.generate_case()
    assert case.reporters is None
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


def test_drug_config_overrides() -> None:
    from vigilforms_data.generators import DrugGenConfig, ProductGenerator

    custom_pool = [("CustomDrug", "50mg", "Oral", "CustomIndication")]
    config = DrugGenConfig(suspect_pool=custom_pool)
    prod_gen = ProductGenerator(config=config)

    products = prod_gen.generate()
    assert len(products) > 0
    suspects = [p for p in products if p.is_suspect]
    for p in suspects:
        assert p.product_name == "CustomDrug"
        assert p.dosage == "50mg"
        assert p.route == "Oral"
        assert p.indication == "CustomIndication"
        assert p.action_taken is not None


def test_event_config_overrides() -> None:
    from vigilforms_data.generators import EventGenConfig, ReactionGenerator

    custom_pool = [("PT", "Outcome", "Verbatim", "LLT", "LLT_C", "PT_C")]
    config = EventGenConfig(
        reactions_pool=custom_pool,
        include_meddra_codes=True,
        include_reported_reaction=True,
    )
    rx_gen = ReactionGenerator(config=config)

    reactions = rx_gen.generate()
    assert len(reactions) > 0
    for r in reactions:
        assert r.reaction_term == "PT"
        assert r.reported_reaction == "Verbatim"
        assert r.llt_code == "LLT_C"
        assert r.llt_name == "LLT"
        assert r.pt_code == "PT_C"
        assert r.pt_name == "PT"


def test_custom_sqlite_lookup_source(tmp_path: Path) -> None:
    import sqlite3

    from vigilforms_data.generators import (
        DrugGenConfig,
        ProductGenerator,
    )

    # 1. Create a mock database
    db_path = tmp_path / "meddra.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE terms (name TEXT, dosage TEXT, route TEXT, ind TEXT)")
    cursor.executemany(
        "INSERT INTO terms VALUES (?, ?, ?, ?)",
        [
            ("Aspirin-DB", "75mg", "Oral", "Prophylaxis"),
            ("Ibuprofen-DB", "200mg", "Oral", "Pain"),
        ],
    )
    conn.commit()
    conn.close()

    # 2. Implement the lazy source
    class SQLiteLookupSource(BaseLookupSource):
        def __init__(self, path: str) -> None:
            self.path = path

        def get_random(self) -> Any:
            conn = sqlite3.connect(self.path)
            c = conn.cursor()
            c.execute("SELECT * FROM terms ORDER BY RANDOM() LIMIT 1")
            row = c.fetchone()
            conn.close()
            return row

        def get_sample(self, k: int) -> list[Any]:
            conn = sqlite3.connect(self.path)
            c = conn.cursor()
            c.execute("SELECT * FROM terms ORDER BY RANDOM() LIMIT ?", (k,))
            rows = c.fetchall()
            conn.close()
            return rows

    # 3. Inject the lazy source
    db_source = SQLiteLookupSource(str(db_path))
    config = DrugGenConfig(suspect_pool=db_source)
    prod_gen = ProductGenerator(config=config)

    products = prod_gen.generate()
    assert len(products) > 0
    for p in products:
        if p.is_suspect:
            assert "-DB" in p.product_name


def test_narrative_config_overrides() -> None:
    from vigilforms_data.generators import NarrativeGenConfig, NarrativeGenerator
    from vigilforms_data.models import Patient, Product, Reaction

    custom_templates = ["Patient: {age} {gender}. Suspect: {suspect_drugs}."]
    config = NarrativeGenConfig(templates=custom_templates)
    narrative_gen = NarrativeGenerator(config=config)

    patient = Patient(
        patient_id="123",
        first_name="John",
        last_name="Doe",
        full_name="John Doe",
        age=45,
        gender="Male",
        weight=80.0,
        weight_unit="kg",
    )
    products = [
        Product(product_name="DrugA", is_suspect=True),
        Product(product_name="DrugB", is_suspect=False),
    ]
    reactions = [
        Reaction(reaction_term="Rash", onset_date="2026-01-01", outcome="Recovered")
    ]

    narrative = narrative_gen.generate(
        patient=patient, products=products, reactions=reactions
    )

    assert narrative.narrative_summary == "Patient: 45 male. Suspect: DrugA."


def test_case_country_resolution_and_formatting() -> None:
    from vigilforms_data.generators import (
        CaseGenerator,
        PatientGenConfig,
        PatientGenerator,
    )

    # Test with default name format
    generator = CaseGenerator(
        reporter_country_format="name", event_country_format="iso3"
    )
    # Force patient locale to en_IN
    pat_gen = PatientGenerator(config=PatientGenConfig(locale="en_IN"))
    generator.register_section("patient", pat_gen)

    case = generator.generate_case()

    assert case.event_country == "IND"
    assert case.reporters is not None
    assert len(case.reporters) > 0
    assert case.reporters[0].reporter_country == "India"
