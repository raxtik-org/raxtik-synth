import random
from typing import Any

from faker import Faker

from vigilforms_data.generators.base import BaseGenerator
from vigilforms_data.models.admin import Manufacturer, Reporter

fake = Faker()


class ReporterGenerator(BaseGenerator):
    """Generates safety event reporter contact details."""

    def generate(self, **kwargs: Any) -> Reporter:
        occupation = random.choice(["Physician", "Pharmacist", "Nurse", "Consumer"])
        is_hp = occupation != "Consumer"

        return Reporter(
            name=f"{fake.prefix()} {fake.last_name()}",
            address=fake.address().replace("\n", ", "),
            phone=fake.phone_number(),
            email=fake.email(),
            occupation=occupation,
            is_health_professional=is_hp,
            disclose_identity=random.random() < 0.90,
        )


class ManufacturerGenerator(BaseGenerator):
    """Generates drug safety department case tracking details."""

    def generate(self, **kwargs: Any) -> Manufacturer:
        company = random.choice(
            ["GlobalPharma Corp", "Biomed Solutions", "HealthPharma Inc"]
        )
        ctrl_num = f"{fake.random_int(10, 99)}US{fake.random_int(100000, 999999)}"

        date_received = fake.date_this_year().isoformat()
        date_report = fake.date_this_year().isoformat()

        return Manufacturer(
            manufacturer_name=company,
            address=fake.address().replace("\n", ", "),
            mfr_control_number=ctrl_num,
            date_received=date_received,
            date_of_report=date_report,
            report_source=random.choice(
                ["Study", "Spontaneous", "Regulatory Authority"]
            ),
            report_type=random.choice(["Initial", "Followup"]),
            remarks="Medically Confirmed Case.",
        )
