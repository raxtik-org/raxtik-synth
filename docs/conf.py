"""Sphinx configuration file for vigilforms-data documentation."""

import sys
from pathlib import Path

# Add project src directory to sys.path so autodoc can find vigilforms_data
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

import vigilforms_data  # noqa: E402

# Project information
project = "vigilforms-data"
copyright = "2026, Raxtik Team"
author = "Prateek Dagar"
release = vigilforms_data.__version__
version = vigilforms_data.__version__

# General configuration
extensions = [
    "myst_parser",
    "sphinxcontrib.mermaid",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_copybutton",
    "sphinx_autodoc_typehints",
]

# Napoleon settings
napoleon_use_ivar = True

# Source file suffixes
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

# MyST Markdown Parser options
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "fieldlist",
    "tasklist",
    "attrs_inline",
    "attrs_block",
    "smartquotes",
]
myst_heading_anchors = 3

# Templates & patterns
templates_path = (
    ["_templates"] if (Path(__file__).parent / "_templates").is_dir() else []
)
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
suppress_warnings = [
    "misc.highlighting_failure",
    "toc.not_included",
    "intersphinx.external",
]

# HTML output theme
html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"] if (Path(__file__).parent / "_static").is_dir() else []

html_theme_options = {
    "logo_only": False,
    "prev_next_buttons_location": "bottom",
    "style_external_links": True,
    "navigation_depth": 4,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "includehidden": True,
    "titles_only": False,
}

# Intersphinx mapping (disabled to allow offline/hermetic CI builds)
intersphinx_mapping = {}

# Autodoc settings
autodoc_member_order = "bysource"
autodoc_typehints = "description"
autodoc_default_options = {
    "exclude-members": "model_config, model_fields, model_computed_fields, model_post_init",
}
napoleon_google_docstring = True
napoleon_numpy_docstring = True

# Nitpicky ignore patterns: strictly for external third-party libraries & stdlib types
# (All internal vigilforms_data classes are fully documented and resolved)
nitpick_ignore_regex = [
    (r"py:class", r"pathlib\..*"),
    (r"py:class", r"abc\..*"),
    (r"py:class", r"collections\.abc\..*"),
    (r"py:class", r"enum\..*"),
    (r"py:class", r"typing\..*"),
    (r"py:data", r"typing\..*"),
    (r"py:class", r"pydantic\..*"),
    (r"py:class", r"annotated_types\..*"),
    (r"py:class", r"pandas\..*"),
    (r"py:class", r"ge=.*"),
    (r"py:class", r"le=.*"),
]
