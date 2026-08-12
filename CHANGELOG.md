# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-21

### Added
- Initial project structure mirroring `vigilforms`.
- Basic Pydantic models for Patient, Product, Reaction, and AdverseEventCase.
- Initial clinical CaseGenerator with Faker integration.
- CLI entrypoint (`vigilforms-data`) for dataset generation.
- Quality assurance tools configuration (Ruff, MyPy, Black, Pytest, Makefile, .gitignore).
- CI/CD workflow for automated test runs on push/PR.
