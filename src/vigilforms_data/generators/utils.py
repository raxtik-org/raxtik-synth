import contextlib
import json
from typing import Any

import pandas as pd


def parse_config_row(row_dict: dict[str, Any]) -> dict[str, Any]:
    """Parse a single row from a DataFrame into a config-compatible dict.

    Handles conversion of string values to appropriate Python types:
    - JSON arrays/objects are parsed into lists/dicts
    - "true"/"false" strings are converted to booleans
    - NaN/None values are skipped
    """
    cleaned: dict[str, Any] = {}
    for k, v in row_dict.items():
        if pd.isna(v) or v is None:
            continue
        # Convert values if they are strings
        if isinstance(v, str):
            v_stripped = v.strip()
            # Check if it looks like a JSON array or object
            if (v_stripped.startswith("{") and v_stripped.endswith("}")) or (
                v_stripped.startswith("[") and v_stripped.endswith("]")
            ):
                with contextlib.suppress(Exception):
                    v = json.loads(
                        v_stripped.replace("'", '"')
                    )  # support single quotes as well
            elif v_stripped.lower() == "true":
                v = True
            elif v_stripped.lower() == "false":
                v = False
        cleaned[k] = v
    return cleaned


def get_country_by_locale(locale: Any) -> Any:
    """Extract and look up country information from a Faker locale string."""
    import pycountry

    if not locale or not isinstance(locale, str):
        return pycountry.countries.get(alpha_2="US")

    parts = locale.split("_")
    country_code = parts[-1].upper()
    country = pycountry.countries.get(alpha_2=country_code)
    if country:
        return country

    return pycountry.countries.get(alpha_2="US")


def format_country(country: Any, format_str: str) -> str:
    """Format country object based on the requested format ('name', 'iso2', 'iso3')."""
    if not country:
        return ""
    if format_str == "iso2":
        return str(country.alpha_2)
    if format_str == "iso3":
        return str(country.alpha_3)
    return str(country.name)
