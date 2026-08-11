import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from setuptools import setup

from build import build

# Define basic package metadata
setup_kwargs = {
    "name": "vigilforms-data",
    "version": "0.1.0",
    "packages": ["vigilforms_data"],
    "package_dir": {"": "src"},
    "install_requires": [
        "click>=8.1.7",
        "pydantic>=2.0.0",
        "faker>=26.0.0",
        "pandas>=2.0.0",
        "pyyaml>=6.0.1",
        "openpyxl>=3.1.5",
        "pycountry>=24.6.1",
    ],
    "entry_points": {
        "console_scripts": [
            "vigilforms-data = vigilforms_data.cli:main",
        ],
    },
}

# Add Cython extensions dynamically via the build script
build(setup_kwargs)

setup(**setup_kwargs)
