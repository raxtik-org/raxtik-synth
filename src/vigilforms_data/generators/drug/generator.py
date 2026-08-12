import random
from typing import Any

from vigilforms_data.generators.base import (
    BaseGenerator,
    BaseLookupSource,
    InMemoryLookupSource,
    fake,
)
from vigilforms_data.generators.drug.config import DrugGenConfig
from vigilforms_data.models.drug import Product


class ProductGenerator(BaseGenerator):
    """Generates synthetic product medications (suspect and concomitant drugs)."""

    default_config = DrugGenConfig()

    def __init__(self, config: DrugGenConfig | None = None) -> None:
        self.config = config or self.default_config

        # Suspect pool source
        if isinstance(self.config.suspect_pool, BaseLookupSource):
            self.suspect_source = self.config.suspect_pool
        else:
            self.suspect_source = InMemoryLookupSource(self.config.suspect_pool)

        # Concomitant pool source
        if isinstance(self.config.concomitant_pool, BaseLookupSource):
            self.concomitant_source = self.config.concomitant_pool
        else:
            self.concomitant_source = InMemoryLookupSource(self.config.concomitant_pool)

    def generate(self, **kwargs: Any) -> list[Product]:
        products = []

        # 1. Generate suspect drug(s)
        num_suspects = random.randint(1, 2)
        selected_suspects = self.suspect_source.get_sample(num_suspects)

        for item in selected_suspects:
            if len(item) == 6:
                name, generic_name, formulation, dosage, route, indication = item
            else:
                name, dosage, route, indication = item
                generic_name = None
                formulation = None

            start_date = fake.date_this_year()
            # Stop date is either start_date + N days, or still ongoing (None)
            stop_date = (
                fake.date_between(start_date=start_date).isoformat()
                if random.random() < 0.70
                else None
            )

            action_taken = random.choice(
                ["Drug withdrawn", "Dose reduced", "Dose not changed", "Unknown"]
            )

            products.append(
                Product(
                    product_name=name,
                    generic_name=generic_name,
                    formulation=formulation,
                    dosage=dosage,
                    route=route,
                    indication=indication,
                    start_date=start_date.isoformat(),
                    stop_date=stop_date,
                    lot_number=f"LOT{fake.random_int(min=10000, max=99999)}",
                    expiration_date=fake.date_this_decade().isoformat(),
                    ndc=(
                        f"{fake.random_int(10000, 99999):05d}-"
                        f"{fake.random_int(100, 999):03d}-"
                        f"{fake.random_int(10, 99):02d}"
                    ),
                    action_taken=action_taken,
                    is_suspect=True,
                )
            )

        # 2. Generate concomitant drug(s)
        num_concomitants = random.randint(0, 3)
        selected_concomitants = self.concomitant_source.get_sample(num_concomitants)

        for item in selected_concomitants:
            if len(item) == 6:
                name, generic_name, formulation, dosage, route, indication = item
            else:
                name, dosage, route, indication = item
                generic_name = None
                formulation = None

            products.append(
                Product(
                    product_name=name,
                    generic_name=generic_name,
                    formulation=formulation,
                    dosage=dosage,
                    route=route,
                    indication=indication,
                    is_suspect=False,
                )
            )

        return products
