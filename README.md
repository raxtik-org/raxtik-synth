# Raxtik Synth

[![CI](https://github.com/raxtik-org/raxtik-synth/actions/workflows/ci.yml/badge.svg)](https://github.com/raxtik-org/raxtik-synth/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-GitHub_Pages-blue.svg)](https://raxtik-org.github.io/raxtik-synth/)
[![codecov](https://codecov.io/gh/raxtik-org/raxtik-synth/branch/main/graph/badge.svg)](https://codecov.io/gh/raxtik-org/raxtik-synth)
[![PyPI version](https://img.shields.io/pypi/v/raxtik-synth.svg)](https://pypi.org/project/raxtik-synth/)
[![Python Versions](https://img.shields.io/pypi/pyversions/raxtik-synth.svg)](https://pypi.org/project/raxtik-synth/)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

`raxtik-synth` is an open-source Python library for generating synthetic, privacy-compliant pharmacovigilance data for regulatory forms (such as CIOMS I, MedWatch 3500A, and custom safety forms).

It generates complete, realistic patient records, suspect/concomitant products, clinical reactions, reporter details, clinical outcomes, and unstructured case narratives.

---

## 🎯 Use Cases

* **Testing and QA:** Generate synthetic edge-case forms to check the layout boundaries and overflow handling of regulatory document renderers (such as `raxtik-forms`).
* **AI & Document Extraction:** Train and benchmark OCR, Document Layout Analysis, and LLM-based structured data extraction models without dealing with sensitive PHI (Protected Health Information).
* **Clinical Data Simulations:** Simulate safety datasets for pipeline development and reporting validations.

---

## 🛠️ Project Structure

```text
raxtik-synth/
├── pyproject.toml         # Package definition and dependencies
├── README.md              # Project documentation
├── src/
│   └── raxtik_synth/
│       ├── __init__.py
│       ├── cli.py         # Command-line interface to generate datasets
│       ├── generators/    # Generators module
│       └── models/        # Models module
└── tests/                 # Unit and integration test suites
```

---

## 📦 Installation

### Installing with uv

```bash
uv pip install -e .
```

### Installing with pip

To install the package directly:

```bash
pip install .
```

For development/editable mode:

```bash
pip install -e .
```

---

## 🚀 Basic Usage

```python
from raxtik_synth.generators import CaseGenerator

# Generate a single adverse event case payload
generator = CaseGenerator()
case = generator.generate_case()

print(case.model_dump_json(indent=2))
```

---

## 🧬 Clinical & Regulatory Data Model (BFC / E2B Compliant)

`raxtik-synth` aligns with the **BFC (Backward and Forward Compatibility) Element Mapping v2.02** specification covering **CIOMS I**, **FDA Form 3500A (MedWatch)**, and **ICH E2B (R2/R3)**:

* **Patient (`Patient`)**: Demographics, explicit **CIOMS Box 2 Initials** (`initials`), death details, and pre-existing conditions (`medical_history`).
* **Products (`Product`)**: Suspect and concomitant medications, indications, dosage regimens, routes, lot numbers, and therapy dates.
* **Reactions (`Reaction` & `SeriousnessCriteria`)**: MedDRA Preferred Terms (PT), Lower Level Terms (LLT), onset dates, dechallenge/rechallenge outcomes, and ICH seriousness criteria.
* **Laboratory Investigations (`LabTest`)**: CIOMS Box 12 / E2B Section F.r test results, reference ranges (`normal_low`, `normal_high`), units, and clinical comments.
* **Clinical Context**:
  * **`ParentInfo`** (Section D.10): For parent-child / in-utero exposure reports.
  * **`StudyInfo`** (Section C.5): Clinical study protocols, phases, and sponsor numbers.
  * **`DeviceDetails`** (Section G.k): Medical devices and drug-device combination products.
  * **`CausalityAssessment`** (Section G.k.9.i.2.r): Drug-event causality determinations (e.g. WHO-UMC).
* **Clinical Narrative (`CaseNarrative`)**: Unstructured case narrative text and structured medical history items (`MedicalHistoryItem` for CIOMS Box 13).

---

## ⚡ Integration with `raxtik-etl` (FDA FAERS Data)

`raxtik-synth` can be seeded with real empirical data from **`raxtik-etl`** analytical packages:

```python
# Optional integration with compiled raxtik-etl packages
try:
    from raxtik_etl import FAERS

    # Zero-copy query over 865,000+ FDA records in < 50ms
    # with FAERS("2004Q1", package_dir="path/to/packages") as faers:
    #     df = faers.query("SELECT * FROM cases LIMIT 100")
except ImportError:
    pass
```

Interactive demonstrations and benchmarks are available in [`notebooks/raxtik_faers_integration_demo.ipynb`](notebooks/raxtik_faers_integration_demo.ipynb).


---

## 👥 Contributors

Contributions are welcome! Please see [contributor.md](contributor.md) for the list of people who have contributed to this project.
