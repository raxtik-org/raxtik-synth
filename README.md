# VigilForms Data

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python Versions](https://img.shields.io/pypi/pyversions/vigilforms.svg)](https://pypi.org/project/vigilforms/)

`vigilforms-data` is an open-source Python library for generating synthetic, privacy-compliant pharmacovigilance data for regulatory forms (such as CIOMS I, MedWatch 3500A, and custom safety forms).

It generates complete, realistic patient records, suspect/concomitant products, clinical reactions, reporter details, clinical outcomes, and unstructured case narratives.

---

## 🎯 Use Cases

* **Testing and QA:** Generate synthetic edge-case forms to check the layout boundaries and overflow handling of the `vigilforms` generator.
* **AI & Document Extraction:** Train and benchmark OCR, Document Layout Analysis, and LLM-based structured data extraction models (`vigilforms-parser`) without dealing with sensitive PHI (Protected Health Information).
* **Clinical Data Simulations:** Simulate safety datasets for pipeline development and reporting validations.

---

## 🛠️ Project Structure

```text
vigilforms-data/
├── pyproject.toml         # Package definition and dependencies
├── README.md              # Project documentation
├── src/
│   └── vigilforms_data/
│       ├── __init__.py
│       ├── cli.py         # Command-line interface to generate datasets
│       ├── generators/    # Generators module
│       └── models/        # Models module
└── tests/                 # Unit and integration test suites
```

---

## 📦 Installation

This package compiles high-performance Cython extensions (`.so` or `.pyd`) upon installation.

### Prerequisites

You must have a C compiler installed on your system:
* **macOS:** Install Xcode Command Line Tools (`xcode-select --install`).
* **Linux:** Install `build-essential` or GCC.
* **Windows:** Install Visual C++ Build Tools.

### Installing with Poetry

To install dependencies and compile the extensions locally:

```bash
poetry install
```

To build a wheel package for distribution:

```bash
poetry build
```

### Installing with pip

Alternatively, you can install the package directly via `pip`:

* **Standard Installation:**
  ```bash
  pip install .
  ```

* **Development / Editable Mode:**
  ```bash
  pip install -e .
  ```

---

## 🚀 Basic Usage

```python
from vigilforms_data.generators import CaseGenerator

# Generate a single adverse event case payload
generator = CaseGenerator()
case = generator.generate_case()

print(case.model_dump_json(indent=2))
```

---

## 🧬 Clinical & Regulatory Data Model (BFC / E2B Compliant)

`vigilforms-data` aligns with the **BFC (Backward and Forward Compatibility) Element Mapping v2.02** specification covering **CIOMS I**, **FDA Form 3500A (MedWatch)**, and **ICH E2B (R2/R3)**:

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

`vigilforms-data` can be seeded with real empirical data from **`raxtik-etl`** analytical packages:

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
