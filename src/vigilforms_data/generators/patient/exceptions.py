from vigilforms_data.generators.base import GeneratorError


class PatientDataError(GeneratorError):
    """Base exception for all errors in vigilforms-data."""

    pass


class PatientGenerationError(PatientDataError):
    """Raised when there is an error during patient generation."""

    pass
