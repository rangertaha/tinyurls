from importlib.metadata import version as _version

project = "tinyurls"
author = "Rangertaha"
copyright = "2018, Rangertaha"
release = _version("tinyurls")
version = ".".join(release.split(".")[:2])

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

myst_heading_anchors = 3

autodoc_member_order = "bysource"
autodoc_typehints = "description"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "tornado": ("https://www.tornadoweb.org/en/stable", None),
    "sqlalchemy": ("https://docs.sqlalchemy.org/en/21", None),
}

html_theme = "furo"
html_title = f"tinyurls {release}"
