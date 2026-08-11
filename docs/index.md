# VigilForms Data Documentation

Welcome to the `vigilforms-data` documentation site.

`vigilforms-data` is a utility package designed to generate realistic, synthetic adverse event reporting datasets for use in testing layout generators and training NLP/OCR classification models.

## 📦 Installation

### Using Poetry

To install dependencies and compile the extensions:

```bash
poetry install
```

### Using pip

To install the package directly:

```bash
pip install .
```

*Note: Both installation methods require a C compiler (GCC, Clang, or MSVC) installed on your system to build the Cython extensions.*

## 📊 Batch Configuration Support

`vigilforms-data` supports generating records in batch using configuration files in **JSON**, **XML**, **YAML**, **CSV**, or **Excel** formats.

### Config Files & Samples

You can download or reference sample configuration files:
*   [Sample CSV Configuration](samples/sample_batch_config.csv) - Defines configurations as rows with a `count` column.
*   [Sample Excel Workbook](samples/sample_config.xlsx) - Multi-sheet configuration workbook (e.g., `patient` sheet for patient configurations).
*   [Sample XML Configuration](samples/sample_config.xml) - Single configuration file.

### Programmatic Usage

```python
from vigilforms_data.generators import PatientGenerator

# Generate from a CSV batch file
patients_from_csv = PatientGenerator.generate_from_csv(
    "docs/samples/sample_batch_config.csv"
)

# Generate from an Excel sheet by name
patients_from_excel = PatientGenerator.generate_from_excel(
    "docs/samples/sample_config.xlsx", sheet_name="patient"
)
```
