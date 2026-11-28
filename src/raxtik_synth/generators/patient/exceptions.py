from raxtik_synth.generators.base import GeneratorError


class PatientDataError(GeneratorError):
    """Base exception for all errors in raxtik-synth."""

    pass


class PatientGenerationError(PatientDataError):
    """Raised when there is an error during patient generation."""

    pass
