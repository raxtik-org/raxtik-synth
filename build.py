from typing import Any

from setuptools import Extension


def build(setup_kwargs: dict[str, Any]) -> None:
    """Build configuration callable for Poetry PEP-517 compilation."""
    try:
        from Cython.Build import cythonize

        use_cython = True
    except ImportError:
        use_cython = False

    if use_cython:
        extensions = [
            Extension(
                "vigilforms_data.fast_module",
                ["src/vigilforms_data/fast_module.pyx"],
            ),
        ]
        setup_kwargs.update(
            {
                "ext_modules": cythonize(extensions, language_level="3"),
                "zip_safe": False,
            }
        )
    else:
        print("Warning: Cython is not installed. Skipping C-extension build.")
