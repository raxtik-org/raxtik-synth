# FAERS Data-Driven Generation Guide

This guide explains how `vigilforms-data` connects with **`raxtik-etl`** to synthesize realistic pharmacovigilance cases grounded in real-world clinical safety data (FDA FAERS).

---

## 🌟 Overview

Synthetic data generated purely with random permutations lacks real-world clinical relationships (e.g., true drug-event co-occurrences, realistic dosing regimens, patient age distributions, and dechallenge/rechallenge patterns).

By pairing `vigilforms-data` with precompiled analytical packages from `raxtik-etl`, you can:
- Query hundreds of thousands of authoritative FDA cases in **< 50 milliseconds**.
- Sample real suspect drugs (`role_code = 'PS'`) with authentic verbatim doses and routes.
- Retrieve true correlated MedDRA Preferred Terms and regulatory seriousness outcomes.
- Synthesize missing regulatory fields required for complete **CIOMS I**, **MedWatch 3500A**, and **ICH E2B (R3)** forms.

---

## 🚀 Quick Recipe: Empirical Patient Profile to CIOMS Case

```python
import os
import json
from raxtik_etl import FAERS
from vigilforms_data.generators import PatientGenerator
from vigilforms_data.models import (
    AdverseEventCase,
    Product,
    Reaction,
    SeriousnessCriteria,
    LabTest,
    CausalityAssessment,
    CaseNarrative,
    MedicalHistoryItem,
)

# 1. Zero-copy query over 865,000+ FDA records in < 50ms
with FAERS("2004Q1") as faers:
    query = """
    SELECT
        c.case_id,
        c.standard_age_years AS age,
        c.standard_sex_label AS gender,
        c.event_date,
        d.reported_drug_name AS suspect_drug,
        d.route,
        d.reported_dose_verbatim AS dose,
        r.reported_reaction_term AS reaction,
        o.outcome_code,
        co.outcome_label,
        sem.is_serious
    FROM cases c
    JOIN drug d ON c.primary_id = d.primary_id AND d.role_code = 'PS'
    JOIN reac r ON c.primary_id = r.primary_id
    LEFT JOIN outc o ON c.primary_id = o.primary_id
    LEFT JOIN _code_outcomes co ON o.outcome_code = co.outcome_code
    LEFT JOIN _code_outcome_semantics sem ON o.outcome_code = sem.outcome_code
    WHERE c.standard_age_years IS NOT NULL
      AND d.reported_drug_name IS NOT NULL
      AND d.reported_dose_verbatim IS NOT NULL
    LIMIT 10;
    """
    df = faers.query(query)

raw_case = df.to_dicts()[0]

# 2. Synthesize Patient with CIOMS Box 2 Initials
patient_gen = PatientGenerator()
patient = patient_gen.generate(age=int(raw_case["age"]), gender=raw_case["gender"])

# 3. Assemble complete AdverseEventCase
case = AdverseEventCase(
    case_id=f"RAXTIK-{raw_case['case_id']}",
    patient=patient,
    products=[
        Product(
            product_name=raw_case["suspect_drug"].title(),
            dosage=raw_case["dose"],
            route=raw_case["route"] or "Oral",
            is_suspect=True,
            start_date="2004-01-10",
        )
    ],
    reactions=[
        Reaction(
            reaction_term=raw_case["reaction"].title(),
            reported_reaction=raw_case["reaction"],
            outcome=raw_case["outcome_label"] or "Recovered",
        )
    ],
    seriousness=SeriousnessCriteria(
        hospitalization=raw_case["outcome_code"] == "HO",
        other_serious=bool(raw_case["is_serious"]),
    ),
    event_country="United States",
)

print(json.dumps(case.model_dump(exclude_none=True), indent=2))
```

---

## ⚡ Interactive Walkthrough & Benchmarks

For complete step-by-step performance benchmarks (DuckDB connection latency, multi-table joins, case synthesis, and JSON serialization), explore:

* [`notebooks/raxtik_faers_integration_demo.ipynb`](https://github.com/VigilForms/vigilforms-data/blob/dev/notebooks/raxtik_faers_integration_demo.ipynb)
