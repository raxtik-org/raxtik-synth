import random
from typing import Any

from faker import Faker

from vigilforms_data.generators.base import BaseGenerator
from vigilforms_data.models.narrative import CaseNarrative, MedicalHistoryItem

fake = Faker()


class NarrativeGenerator(BaseGenerator):
    """Generates clinical case narratives and pre-existing medical histories."""

    def generate(self, **kwargs: Any) -> CaseNarrative:
        patient = kwargs.get("patient")
        products = kwargs.get("products") or []
        reactions = kwargs.get("reactions") or []

        # 1. Generate medical history items
        history_pool = [
            ("Hypertension", "Current Condition"),
            ("Type 2 Diabetes", "Current Condition"),
            ("Seasonal Allergies", "Current Condition"),
            ("Abdominal Pain", "Historical Condition"),
            ("Migraine", "Historical Condition"),
        ]

        history_items = []
        num_history = random.randint(1, 2)
        selected_history = random.sample(history_pool, k=num_history)

        for desc, condition_type in selected_history:
            if condition_type == "Current Condition":
                start_date = fake.date_this_decade().isoformat()
                end_date = "Ongoing"
            else:
                start_date = fake.date_this_decade().isoformat()
                end_date = fake.date_this_year().isoformat()

            history_items.append(
                MedicalHistoryItem(
                    from_date=start_date,
                    to_date=end_date,
                    condition_type=condition_type,
                    description=desc,
                )
            )

        # 2. Compile narrative summary
        age = getattr(patient, "age", 35) if patient else 35
        gender = getattr(patient, "gender", "unknown").lower() if patient else "unknown"
        weight = getattr(patient, "weight", 70.0) if patient else 70.0

        suspect_drugs = [
            p.product_name for p in products if getattr(p, "is_suspect", True)
        ]
        suspect_str = (
            ", ".join(suspect_drugs) if suspect_drugs else "suspect medication"
        )

        reaction_terms = [r.reaction_term for r in reactions]
        reaction_str = ", ".join(reaction_terms) if reaction_terms else "adverse event"

        history_str = ", ".join(h.description for h in history_items)

        narrative_summary = (
            f"This is a report of a {age}-year-old {gender} patient "
            f"weighing {weight} kg with a relevant medical history of {history_str}. "
            f"The patient experienced {reaction_str} following administration of "
            f"the suspect drug {suspect_str}."
        )

        return CaseNarrative(
            narrative_summary=narrative_summary,
            medical_history=history_items,
        )
