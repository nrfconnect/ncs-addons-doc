# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import re
import sys
from pathlib import Path

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'nRF Connect SDK Add-ons'
copyright = '2026, Nordic Semiconductor'
author = 'Nordic Semiconductor'
version = 'latest'
release = 'latest'

# Paths

DOC_BASE = Path(__file__).resolve().parent

# Published location of this docset. Keep in sync with `addon-name` in the .github/workflows/doc_*.yml callers.
ADDON_INDEX_URL = 'https://nrfconnectdocs.nordicsemi.com/addons/addon-index/latest/index.html'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

sys.path.insert(0, str(DOC_BASE / '_extensions'))

extensions = [
    'sphinx_tabs.tabs',
    'sphinx_togglebutton',
    'sphinx_copybutton',
    'addon_catalog',
]

root_doc = 'index'

templates_path = ['_templates']
exclude_patterns = ['_build_sphinx', 'publish', 'venv', '.venv', 'Thumbs.db', '.DS_Store']

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_ncs_theme'

html_theme_options = {
    'docsets': {},
    'ncs_url': 'https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/',
    'ncs_label': 'nRF Connect SDK Docs',
    'addons_url': ADDON_INDEX_URL,
    'bare_metal_url': '',
    'logo_url': 'https://docs.nordicsemi.com',
    'display_version': False,
}

html_static_path = ['_static']
html_css_files = ['css/addon_index.css']
html_show_sphinx = False

# Copied into the HTML output for the hosted documentation version switcher.
html_extra_path = ['versions.json']

# -- Options for sphinx_togglebutton -----------------------------------------

# The hints apply to all toggles. The only toggles in this docset are the
# details and release tables of the add-ons.
togglebutton_hint = 'Show details and releases'
togglebutton_hint_hide = 'Hide details and releases'

# -- Options for addon_catalog -----------------------------------------------

addon_catalog_file = 'addons.yml'
addon_catalog_ncs_docs_url = 'https://nrfconnectdocs.nordicsemi.com/ncs'

# Include following files at the end of each .rst file.
# Substitutions such as |ncs_version| are not expanded in external link URIs by
# Sphinx, so apply them when loading links.txt.
def _read_rst_substitutions(path: Path) -> dict[str, str]:
    substitutions: dict[str, str] = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        match = re.match(r'\.\. \|([^|]+)\| replace:: (.*)', line)
        if match:
            substitutions[match.group(1)] = match.group(2)
    return substitutions


def _apply_substitutions(text: str, substitutions: dict[str, str]) -> str:
    for name, value in substitutions.items():
        text = text.replace(f'|{name}|', value)
    return text


_shortcuts_path = DOC_BASE / 'shortcuts.txt'
_substitutions = _read_rst_substitutions(_shortcuts_path)
_rst_epilog_links = _apply_substitutions(
    (DOC_BASE / 'links.txt').read_text(encoding='utf-8'),
    _substitutions,
)

rst_epilog = f"""{_rst_epilog_links}
.. include:: /shortcuts.txt
"""
