import random
from typing import Any

from vigilforms_data.generators.base import BaseGenerator, fake
from vigilforms_data.models.drug import Product


class ProductGenerator(BaseGenerator):
    """Generates synthetic product medications (suspect and concomitant drugs)."""

    def generate(self, **kwargs: Any) -> list[Product]:
        # Define a pool of suspect and concomitant drugs
        suspect_pool = [
            ("Aspirin", "100mg QD", "Oral", "Prophylaxis"),
            ("Ibuprofen", "400mg TID", "Oral", "Pain relief"),
            ("Amoxicillin", "500mg TID", "Oral", "Infection"),
            ("Warfarin", "5mg QD", "Oral", "Anticoagulation"),
            ("Contrast Media", "100ml", "Intravenous", "Imaging contrast"),
        ]

        concomitant_pool = [
            ("Metformin", "1000mg BID", "Oral", "Type 2 Diabetes"),
            ("Lisinopril", "10mg QD", "Oral", "Hypertension"),
            ("Atorvastatin", "20mg QD", "Oral", "Hypercholesterolemia"),
            ("Omeprazole", "20mg QD", "Oral", "GERD"),
            ("Levothyroxine", "75mcg QD", "Oral", "Hypothyroidism"),
        ]

        products = []

        # 1. Generate suspect drug(s)
        num_suspects = random.randint(1, 2)
        selected_suspects = random.sample(suspect_pool, k=num_suspects)

        for name, dosage, route, indication in selected_suspects:
            start_date = fake.date_this_year()
            # Stop date is either start_date + N days, or still ongoing (None)
            stop_date = (
                fake.date_between(start_date=start_date).isoformat()
                if random.random() < 0.70
                else None
            )

            products.append(
                Product(
                    product_name=name,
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
                    is_suspect=True,
                )
            )

        # 2. Generate concomitant drug(s)
        num_concomitants = random.randint(0, 3)
        selected_concomitants = random.sample(concomitant_pool, k=num_concomitants)

        for name, dosage, route, indication in selected_concomitants:
            products.append(
                Product(
                    product_name=name,
                    dosage=dosage,
                    route=route,
                    indication=indication,
                    is_suspect=False,
                )
            )

        return products
