from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("raxtik-synth")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "unknown"

__all__ = ["__version__"]
