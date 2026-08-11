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
│       ├── generator.py   # Main generation engine
│       └── models.py      # Pydantic schemas representing the data structure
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

## 🚀 Basic Usage (Concept)

```python
from vigilforms_data.generator import CaseGenerator

# Generate a single CIOMS I compatible case payload
generator = CaseGenerator()
case = generator.generate_case(form_type="cioms_i")

print(case.model_dump_json(indent=2))
```

---

## 👥 Contributors

Contributions are welcome! Please see [contributor.md](contributor.md) for the list of people who have contributed to this project.
