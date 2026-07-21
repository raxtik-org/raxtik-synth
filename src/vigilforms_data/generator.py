import random
from typing import Optional
from faker import Faker
from vigilforms_data.models import AdverseEventCase, Patient, Product, Reaction

fake = Faker()


class CaseGenerator:
    """Generates synthetic adverse event case data."""

    def __init__(self, seed: Optional[int] = None) -> None:
        if seed is not None:
            random.seed(seed)
            Faker.seed(seed)

    def generate_patient(self) -> Patient:
        return Patient(
            patient_id=f"PAT-{fake.random_int(min=1000, max=9999)}",
            age=fake.random_int(min=1, max=90),
            age_unit="Years",
            gender=random.choice(["Male", "Female"]),
            weight=round(random.uniform(45.0, 110.0), 1),
        )

    def generate_products(self) -> list[Product]:
        drugs = [
            ("Aspirin", "100mg QD", "Oral", "Prophylaxis", True),
            ("Ibuprofen", "400mg TID", "Oral", "Pain relief", True),
            ("Amoxicillin", "500mg TID", "Oral", "Infection", True),
            ("Metformin", "1000mg BID", "Oral", "Type 2 Diabetes", False),
            ("Lisinopril", "10mg QD", "Oral", "Hypertension", False),
            ("Atorvastatin", "20mg QD", "Oral", "Hypercholesterolemia", False),
        ]
        
        # Pick 1 suspect drug and optionally 0-2 concomitant drugs
        suspect_pool = [d for d in drugs if d[4]]
        concomitant_pool = [d for d in drugs if not d[4]]
        
        selected_suspect = random.choice(suspect_pool)
        selected_concomitants = random.sample(concomitant_pool, k=random.randint(0, 2))
        
        products = []
        for name, dosage, route, indication, is_suspect in [selected_suspect] + selected_concomitants:
            products.append(
                Product(
                    product_name=name,
                    dosage=dosage,
                    route=route,
                    indication=indication,
                    is_suspect=is_suspect,
                )
            )
        return products

    def generate_reactions(self) -> list[Reaction]:
        reactions_pool = [
            ("Anaphylaxis", "Fatal"),
            ("Acute kidney injury", "Recovering"),
            ("Stevens-Johnson syndrome", "Not recovered"),
            ("Hepatotoxicity", "Recovered with sequelae"),
            ("Urticaria", "Recovered"),
            ("Dizziness", "Recovered"),
        ]
        
        selected_reactions = random.sample(reactions_pool, k=random.randint(1, 2))
        reactions = []
        for term, outcome in selected_reactions:
            reactions.append(
                Reaction(
                    reaction_term=term,
                    onset_date=fake.date_this_year().isoformat(),
                    outcome=outcome,
                )
            )
        return reactions

    def generate_case(self) -> AdverseEventCase:
        patient = self.generate_patient()
        products = self.generate_products()
        reactions = self.generate_reactions()
        
        suspect_drug = next(p.product_name for p in products if p.is_suspect)
        reaction_terms = ", ".join(r.reaction_term for r in reactions)
        
        narrative = (
            f"This is a case of a {patient.age}-year-old {patient.gender.lower()} patient "
            f"who experienced {reaction_terms} after starting therapy with {suspect_drug}. "
            f"The patient weighted {patient.weight} kg at the time of the event."
        )

        return AdverseEventCase(
            case_id=f"CASE-{fake.random_int(min=100000, max=999999)}",
            patient=patient,
            products=products,
            reactions=reactions,
            narrative=narrative,
        )
