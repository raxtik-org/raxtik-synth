import random
from typing import Any

from faker import Faker

from vigilforms_data.generators.base import BaseGenerator, fake
from vigilforms_data.generators.reporter.config import ReporterGenConfig
from vigilforms_data.generators.utils import format_country, get_country_by_locale
from vigilforms_data.models.reporter import Manufacturer, Reporter


class ReporterGenerator(BaseGenerator):
    """Generates safety event reporter contact details."""

    default_config = ReporterGenConfig()

    def __init__(self, config: ReporterGenConfig | None = None) -> None:
        self.config = config or self.default_config
        self.fake = Faker(self.config.locale) if self.config.locale else fake

    def generate(self, **kwargs: Any) -> list[Reporter]:
        """Generate a list of primary and optional secondary reporters."""
        # Determine number of reporters
        if random.random() < self.config.multi_reporter_probability:
            count = random.randint(self.config.min_reporters, self.config.max_reporters)
        else:
            count = 1

        reporters: list[Reporter] = []
        for i in range(count):
            is_primary = i == 0
            reporters.append(self._generate_single(is_primary=is_primary, **kwargs))
        return reporters

    def _generate_single(self, is_primary: bool = True, **kwargs: Any) -> Reporter:
        """Generate a single reporter record."""
        if is_primary:
            # Primary reporter is typically an HCP or Specialist
            occupation = random.choice(
                ["Physician", "Specialist", "Hospital Doctor", "Pharmacist"]
            )
        else:
            # Secondary/Follow-up reporters can be other HCPs, consumers, or nurses
            occupation = random.choice(
                ["Pharmacist", "Nurse", "Consumer", "Legal Representative"]
            )

        is_hp = occupation != "Consumer" and occupation != "Legal Representative"

        locale_str = self.config.locale or (
            self.fake.locales[0] if hasattr(self.fake, "locales") else "en_US"
        )
        country_obj = get_country_by_locale(locale_str)
        reporter_country = format_country(country_obj, self.config.country_format)

        return Reporter(
            name=f"{self.fake.prefix()} {self.fake.last_name()}",
            address=self.fake.address().replace("\n", ", "),
            phone=self.fake.phone_number(),
            email=self.fake.email(),
            occupation=occupation,
            is_health_professional=is_hp,
            is_primary=is_primary,
            disclose_identity=random.random() < 0.90,
            reporter_country=reporter_country,
        )


class ManufacturerGenerator(BaseGenerator):
    """Generates drug safety department case tracking details."""

    def generate(self, **kwargs: Any) -> Manufacturer:
        company = random.choice(
            ["Global Pharma Corp", "Biomed Solutions", "HealthPharma Inc"]
        )
        ctrl_num = f"{fake.random_int(10, 99)}US{fake.random_int(100000, 999999)}"

        date_received_dt = fake.date_this_year()
        date_received = date_received_dt.isoformat()
        date_report = fake.date_between(start_date=date_received_dt).isoformat()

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
