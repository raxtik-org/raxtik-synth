import random
from typing import Any

from faker import Faker

from vigilforms_data.generators.base import BaseGenerator
from vigilforms_data.models.event import Reaction, SeriousnessCriteria

fake = Faker()


class ReactionGenerator(BaseGenerator):
    """Generates a list of adverse drug reactions."""

    def generate(self, **kwargs: Any) -> list[Reaction]:
        reactions_pool = [
            ("Stevens-Johnson syndrome", "Not recovered"),
            ("Acute kidney injury", "Recovering"),
            ("Anaphylaxis", "Fatal"),
            ("Hepatotoxicity", "Recovered with sequelae"),
            ("Severe cutaneous adverse reaction", "Recovered"),
            ("Dizziness", "Recovered"),
            ("Granulocytopenia", "Recovering"),
        ]

        num_reactions = random.randint(1, 3)
        selected = random.sample(reactions_pool, k=num_reactions)

        reactions = []
        for term, outcome in selected:
            reactions.append(
                Reaction(
                    reaction_term=term,
                    onset_date=fake.date_this_year().isoformat(),
                    outcome=outcome,
                    abated_after_stopping=random.choice(["Yes", "No", "N/A"]),
                    reappeared_after_restart=random.choice(["Yes", "No", "N/A"]),
                )
            )
        return reactions


class SeriousnessGenerator(BaseGenerator):
    """Generates seriousness criteria checkboxes based on patient/reaction details."""

    def generate(self, **kwargs: Any) -> SeriousnessCriteria:
        # Check if the reactions list has "Fatal" outcome or if patient has died
        patient = kwargs.get("patient")
        reactions = kwargs.get("reactions") or []

        has_death = False
        if (
            patient
            and getattr(patient, "death_details", None) is not None
            or any(getattr(r, "outcome", "").lower() == "fatal" for r in reactions)
        ):
            has_death = True

        return SeriousnessCriteria(
            death=has_death,
            life_threatening=has_death or random.random() < 0.15,
            hospitalization=has_death or random.random() < 0.40,
            disability=random.random() < 0.05,
            congenital_anomaly=random.random() < 0.02,
            required_intervention=random.random() < 0.10,
            other_serious=random.random() < 0.20,
        )
