# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.2-dev]

202x-xx-xx • [full history](https://github.com/raxtik-org/raxtik-synth/compare/v0.1.1...HEAD)

### Added

### Changed

### Fixed

## [0.1.1] - 2026-11-29

2026-11-29 • [full history](https://github.com/raxtik-org/raxtik-synth/compare/v0.1.0...v0.1.1)

### Added
- Official Trove classifiers for Python 3.14 and Python 3.15 support.
- Author profile links in package metadata for PyPI discovery and SEO.

### Fixed
- Robustly mocked `sys.modules["raxtik_etl"]` with proper module specifications in unit tests to guarantee clean execution in isolated environments where optional `raxtik-etl` is absent.
- Configured MyPy `ignore_missing_imports` overrides for `raxtik_etl` optional dependency.
- Pinned typos checker action and whitelisted FAERS outcome codes (`OT`, `ND`).

## [0.1.0] - 2026-11-28

2026-11-28 • [full history](https://github.com/raxtik-org/raxtik-synth/commits/v0.1.0)

### Added
- Initial project structure.
- Basic Pydantic models for Patient, Product, Reaction, and AdverseEventCase.
- Full ICH E2B (R2/R3) and BFC v2.02 clinical data models (LabTest, CausalityAssessment, DeathDetails, SeriousnessCriteria).
- Configurable generator subsystems for Patient, Drug, Event, Reporter, and Narrative with dynamic Faker resolution.
- FAERS data source provider (`FAERSSource`) integrating with `raxtik-etl` for empirical case sampling and clinical orchestration.
- CLI entrypoint (`raxtik-synth`) for dataset generation.
- Quality assurance tools configuration (Ruff, MyPy, Black, Pytest, Makefile, .gitignore).
- CI/CD workflow for automated test runs on push/PR.
