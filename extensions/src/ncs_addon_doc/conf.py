"""Common Sphinx configuration of the nRF Connect SDK add-on documentation.

Use it in ``docs/conf.py`` of an add-on::

    from ncs_addon_doc.conf import addon_conf

    project = 'My add-on for nRF Connect SDK'
    globals().update(addon_conf(
        __file__,
        project=project,
        addon_name='ncs-my-addon',
        extensions=['ncs_addon_doc.page_filter'],
    ))

Anything that the add-on needs on top of the common configuration is set in
``conf.py`` after the call, which also overrides the common values.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable, Mapping

__version__ = "0.1.0"

#: Landing page of the nRF Connect SDK add-ons, opened by the header button.
ADDON_INDEX_URL = "https://nrfconnectdocs.nordicsemi.com/addons/addon-index/latest/index.html"

#: Extensions that every add-on uses.
COMMON_EXTENSIONS = (
    "sphinx_tabs.tabs",
    "sphinx_togglebutton",
    "sphinx_copybutton",
    # The :substitutions: option of code-block and the :substitution-code: role.
    "sphinx_substitution_extensions",
)

#: Extensions of an add-on that documents its C API with Doxygen.
BREATHE_EXTENSIONS = (
    "breathe",
    "sphinxcontrib.mscgen",
)

_SUBSTITUTION_RE = re.compile(r"\.\. \|([^|]+)\| replace:: (.*)")


def read_substitutions(
    doc_dir: Path,
    extra: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return the ``replace`` substitutions of :file:`shortcuts.txt`.

    ``extra`` is merged on top, for substitutions that come from another source.
    """
    substitutions: dict[str, str] = {}
    shortcuts = Path(doc_dir) / "shortcuts.txt"
    if shortcuts.is_file():
        for line in shortcuts.read_text(encoding="utf-8").splitlines():
            match = _SUBSTITUTION_RE.match(line)
            if match:
                substitutions[match.group(1)] = match.group(2)
    substitutions.update(extra or {})
    return substitutions


def apply_substitutions(text: str, substitutions: Mapping[str, str]) -> str:
    """Expand ``|name|`` references.

    Sphinx does not expand substitutions in external link URIs, so they are
    applied to :file:`links.txt` before it is added to every document.
    """
    for name, value in substitutions.items():
        text = text.replace(f"|{name}|", value)
    return text


def rst_prolog(doc_dir: Path) -> str:
    """Return the reStructuredText that is added at the start of each document.

    :file:`shortcuts.txt` goes here and not to the epilog, so that its
    substitutions are already defined when directives such as ``code-block``
    with the ``:substitutions:`` option are processed.
    """
    if (Path(doc_dir) / "shortcuts.txt").is_file():
        return ".. include:: /shortcuts.txt\n"
    return ""


def rst_epilog(doc_dir: Path, substitutions: Mapping[str, str]) -> str:
    """Return the reStructuredText that is added at the end of each document."""
    links = Path(doc_dir) / "links.txt"
    if links.is_file():
        return apply_substitutions(links.read_text(encoding="utf-8"), substitutions)
    return ""


def addon_conf(
    conf_file: str | Path,
    *,
    project: str,
    addon_name: str,
    extensions: Iterable[str] = (),
    breathe: bool = False,
    substitutions: Mapping[str, str] | None = None,
    theme_options: Mapping[str, Any] | None = None,
    **overrides: Any,
) -> dict[str, Any]:
    """Return the common configuration of an add-on documentation.

    Args:
        conf_file: ``__file__`` of the add-on ``conf.py``. Its directory is the
            documentation source directory.
        project: Documentation title.
        addon_name: Add-on identifier, the same as the ``addon-name`` of the
            documentation workflows. It is also the Breathe project name.
        extensions: Extensions of the add-on, added after the common ones.
        breathe: Enable Breathe and the Doxygen XML output of the add-on.
        substitutions: Substitutions for :file:`links.txt`, instead of the ones
            read from :file:`shortcuts.txt` (see :func:`read_substitutions`).
        theme_options: Added to ``html_theme_options``.
        overrides: Any other Sphinx configuration value.
    """
    doc_dir = Path(conf_file).resolve().parent
    if substitutions is None:
        substitutions = read_substitutions(doc_dir)

    all_extensions = list(extensions)
    if breathe:
        all_extensions += BREATHE_EXTENSIONS
    all_extensions += COMMON_EXTENSIONS

    config: dict[str, Any] = {
        "project": project,
        "copyright": "2026, Nordic Semiconductor",
        "author": "Nordic Semiconductor",
        "extensions": all_extensions,
        "root_doc": "index",
        "templates_path": ["_templates"],
        "exclude_patterns": [
            "_build_sphinx",
            "_build_doxygen",
            "publish",
            "venv",
            ".venv",
            "Thumbs.db",
            ".DS_Store",
        ],
        "html_theme": "sphinx_ncs_theme",
        "html_theme_options": {
            "docsets": {},
            "ncs_url": "https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/",
            "ncs_label": "nRF Connect SDK Docs",
            "addons_url": ADDON_INDEX_URL,
            "bare_metal_url": "",
            "logo_url": "https://docs.nordicsemi.com",
            **(theme_options or {}),
        },
        "html_show_sphinx": False,
        # Copied into the HTML output for the hosted documentation version switcher.
        "html_extra_path": ["versions.json"],
        "rst_prolog": rst_prolog(doc_dir),
        "rst_epilog": rst_epilog(doc_dir, substitutions),
    }

    if breathe:
        config.update(
            {
                "breathe_projects": {addon_name: "_build_doxygen/xml"},
                "breathe_default_project": addon_name,
                "breathe_default_members": ("members",),
            }
        )

    config.update(overrides)
    return config
