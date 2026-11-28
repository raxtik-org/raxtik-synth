# VigilForms Data Roadmap

This document outlines the development plan and future scope for the `vigilforms-data` case generation library.

---

## 📋 Release Scopes

### 🚀 Phase 1: MVP (Current Release Scope)
* **CLI Support & Usability**:
  - [ ] **Config File Support**: Add support for passing custom configuration files (`--config config.yaml` / `--config config.json`) to control generation and masking rules.
  - [ ] **Export to File**: Add an `--output` flag (e.g. `-o ./data.json`) to write results directly to a file instead of dumping to standard output.
* **Configurable Generators**:
  - [ ] **Drug & Event Pool Configs**: Allow `ProductGenerator` and `ReactionGenerator` to accept list overrides from configs rather than using hardcoded pools.

### 🔌 Phase 2: Next Release (v0.2.0)
* **Database & Terminology Plugins**:
  - [ ] **Data Source Provider Interface**: Build a plugin interface allowing generators to pull lookups from external databases (SQLite, PostgreSQL, SQL Server).
  - [ ] **FAERS Data Provider Plugin**: Create a plugin to sample realistic drug-reaction pairs, outcomes, and demographics from pre-processed FAERS seed databases.
  - [ ] **External ETL Support (`faers-etl`)**: Separate ETL tool/sub-module to ingest and transform raw FDA quarterly ASCII/XML dumps into compact distribution tables.
  - [ ] **Terminology Hooks**: Allow pulling valid codes/terms dynamically (e.g. supporting user-hosted MedDRA, WHO Drug B3/C3 dictionaries, Korea link terms) without package licensing conflicts.
* **Localization**:
  - [ ] **Multilingual Data Generation**: Expand Faker localization across multiple fields (reporter occupations, medical terms, remarks).
* **Performance & Verification**:
  - [ ] **Performance Benchmarking Suite**: Integrate automated execution benchmarking to monitor case generation throughput.
  - [ ] **Cython Optimizations**: Optimize performance bottlenecks inside compiled generator modules.


### 🤖 Phase 3: Future Release (v0.3.0+)
* **AI Feature Enhancements**:
  - [ ] **LLM-Based Clinical Narratives**: Implement an optional LLM wrapper/generator for `NarrativeGenerator` that translates generated case metadata into natural clinical sentences.
* **Format Exports**:
  - [ ] **E2B R2/R3 XML Support**: Native serializers for regulatory XML submissions.
