import random
from typing import Any

from vigilforms_data.generators.base import (
    BaseGenerator,
    BaseLookupSource,
    InMemoryLookupSource,
    fake,
)
from vigilforms_data.generators.event.config import EventGenConfig
from vigilforms_data.models.event import Reaction, SeriousnessCriteria


class ReactionGenerator(BaseGenerator):
    """Generates a list of adverse drug reactions."""

    default_config = EventGenConfig()

    def __init__(self, config: EventGenConfig | None = None) -> None:
        self.config = config or self.default_config
        self.reactions_source: BaseLookupSource
        if isinstance(self.config.reactions_pool, BaseLookupSource):
            self.reactions_source = self.config.reactions_pool
        else:
            self.reactions_source = InMemoryLookupSource(self.config.reactions_pool)

    def generate(self, **kwargs: Any) -> list[Reaction]:
        num_reactions = random.randint(1, 3)
        selected = self.reactions_source.get_sample(num_reactions)

        reactions: list[Reaction] = []
        for pt_name, outcome, verbatim, llt_name, llt_code, pt_code in selected:
            onset_dt = fake.date_this_year()
            onset_date = onset_dt.isoformat()

            end_date = None
            duration = None
            if (
                outcome in ["Recovered", "Recovering", "Recovered with sequelae"]
                and random.random() < 0.70
            ):
                end_dt = fake.date_between(start_date=onset_dt)
                end_date = end_dt.isoformat()
                days = (end_dt - onset_dt).days
                duration = f"{days} Days"

            reported_reaction = (
                verbatim if self.config.include_reported_reaction else None
            )

            meddra_fields: dict[str, Any] = {}
            if self.config.include_meddra_codes:
                meddra_fields = {
                    "llt_code": llt_code,
                    "llt_name": llt_name,
                    "pt_code": pt_code,
                    "pt_name": pt_name,
                }

            reactions.append(
                Reaction(
                    reaction_term=pt_name,
                    onset_date=onset_date,
                    end_date=end_date,
                    duration=duration,
                    outcome=outcome,
                    abated_after_stopping=random.choice(
                        self.config.dechallenge_options
                    ),
                    reappeared_after_restart=random.choice(
                        self.config.rechallenge_options
                    ),
                    reported_reaction=reported_reaction,
                    **meddra_fields,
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
