# Copyright (c) 2026 Nordic Semiconductor ASA
#
# SPDX-License-Identifier: LicenseRef-Nordic-5-Clause

"""Render the nRF Connect SDK add-on catalog from a YAML data file.

The catalog file (``addon_catalog_file``, by default ``addons.yml``) describes
each add-on and its releases. The ``addon-catalog`` directive turns it into
reStructuredText and inserts it in place, so generated section titles, labels,
and tables behave exactly like hand-written ones::

   .. addon-catalog:: overview

   .. addon-catalog:: sections

   .. addon-catalog:: compatibility

   .. addon-catalog:: recent
      :limit: 10

   .. addon-catalog:: templates_overview

   .. addon-catalog:: template_sections

The ``sections`` view generates one second-level section per add-on, using
``*`` as the title underline, and a ``addon_<id>`` label for each of them.
The details and the release table of each add-on are placed in a collapsed
block, which requires the ``sphinx_togglebutton`` extension.

The catalog is also exported to ``addons.json`` in the HTML output directory.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml
from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.errors import ExtensionError
from sphinx.util.docutils import SphinxDirective

__version__ = '1.0.0'

SECTION_CHAR = '*'
EMPTY = '—'

RELEASE_TYPES = ('release', 'preview')
STATUSES = ('Supported', 'Experimental', 'Maintenance')
CATALOG_TIERS = ('standard', 'template')

BADGES = {
    'latest': 'Latest',
    'preview': 'Preview',
    'development': 'Development',
    'supported': 'Supported',
    'experimental': 'Experimental',
    'maintenance': 'Maintenance',
}

# Statuses that are highlighted next to the add-on name in the overview table.
HIGHLIGHTED_STATUSES = ('experimental', 'maintenance')

ADDON_REQUIRED_STANDARD = ('id', 'name', 'repo', 'docs', 'summary', 'description', 'status', 'releases')
ADDON_REQUIRED_TEMPLATE = ('id', 'name', 'repo', 'summary', 'description', 'status', 'releases')
ADDON_OPTIONAL = ('docs', 'docs_index', 'release_notes', 'setup', 'maturity', 'note', 'technologies',
                  'socs', 'requires', 'links', 'catalog_tier', 'documentation_url')
RELEASE_REQUIRED = ('version', 'tag', 'date', 'ncs')
RELEASE_OPTIONAL = ('type', 'docs', 'release_notes', 'notes')

_VERSION_RE = re.compile(r'(\d+)\.(\d+)\.(\d+)(?:-(.+))?')


def version_key(version: str) -> tuple:
    """Sort key for ``X.Y.Z[-suffix]`` versions, placing pre-releases before releases."""
    match = _VERSION_RE.fullmatch(version)
    if not match:
        return ((0, 0, 0), 0, version)
    numbers = tuple(int(part) for part in match.groups()[:3])
    suffix = match.group(4)
    return (numbers, 0 if suffix else 1, suffix or '')


def _order_key(version: str) -> tuple:
    """Like :func:`version_key`, but pre-releases of the same version compare as equal."""
    return version_key(version)[:2]


@dataclass
class Release:
    version: str
    tag: str
    date: dt.date
    ncs: str
    type: str = 'release'
    docs: str | None = None
    release_notes: str | None = None
    notes: str = ''

    @property
    def is_preview(self) -> bool:
        return self.type == 'preview'


@dataclass
class Addon:
    id: str
    name: str
    repo: str
    docs: str
    summary: str
    description: str
    status: str
    releases: list[Release]
    docs_index: str = 'index.html'
    release_notes: str | None = None
    setup: str | None = None
    maturity: str | None = None
    note: str = ''
    technologies: list[str] = field(default_factory=list)
    socs: list[str] = field(default_factory=list)
    requires: list[str] = field(default_factory=list)
    links: list[dict[str, str]] = field(default_factory=list)
    catalog_tier: str = 'standard'
    documentation_url: str | None = None

    @property
    def is_template(self) -> bool:
        return self.catalog_tier == 'template'

    @property
    def label(self) -> str:
        return f'addon_{self.id}'

    @property
    def repo_slug(self) -> str:
        return self.repo.removeprefix('https://github.com/')

    @property
    def latest(self) -> Release | None:
        """The release with the highest version that is not a preview."""
        return next((r for r in self.releases if not r.is_preview), None)

    @property
    def latest_docs_folder(self) -> str:
        latest = self.latest
        return latest.docs if latest and latest.docs else 'latest'

    def page_url(self, folder: str, page: str | None = None) -> str:
        return f'{self.docs}/{folder}/{page or self.docs_index}'

    def documentation_index_url(self) -> str | None:
        if self.documentation_url:
            return self.documentation_url
        if self.docs:
            return self.page_url('latest')
        return None

    def release_docs_url(self, release: Release) -> str | None:
        return self.page_url(release.docs) if release.docs else None

    def release_notes_url(self, release: Release) -> str | None:
        page = release.release_notes or self.release_notes
        return self.page_url(release.docs, page) if release.docs and page else None

    def tag_url(self, ref: str) -> str:
        return f'{self.repo}/tree/{ref}'


class CatalogError(ExtensionError):
    pass


def _check_keys(data: dict, required: tuple, optional: tuple, where: str) -> None:
    if not isinstance(data, dict):
        raise CatalogError(f'{where}: expected a mapping, got {type(data).__name__}')
    missing = [key for key in required if data.get(key) in (None, '', [])]
    if missing:
        raise CatalogError(f'{where}: missing required field(s): {", ".join(missing)}')
    unknown = sorted(set(data) - set(required) - set(optional))
    if unknown:
        raise CatalogError(f'{where}: unknown field(s): {", ".join(unknown)}')


def _parse_date(value: Any, where: str) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError as exc:
        raise CatalogError(f'{where}: invalid date {value!r}, use YYYY-MM-DD') from exc


def _parse_release(data: dict, where: str) -> Release:
    _check_keys(data, RELEASE_REQUIRED, RELEASE_OPTIONAL, where)
    version = str(data['version']).removeprefix('v')
    release_type = data.get('type', 'release')
    if release_type not in RELEASE_TYPES:
        raise CatalogError(f'{where}: type must be one of {", ".join(RELEASE_TYPES)}')
    docs = data.get('docs', version)
    return Release(
        version=version,
        tag=str(data['tag']),
        date=_parse_date(data['date'], where),
        ncs=str(data['ncs']).removeprefix('v'),
        type=release_type,
        docs=str(docs) if docs is not False else None,
        release_notes=data.get('release_notes'),
        notes=str(data.get('notes', '')),
    )


def _parse_addon(data: dict, index: int) -> Addon:
    where = f'add-on #{index + 1} ({data.get("id", "?") if isinstance(data, dict) else "?"})'
    catalog_tier = str(data.get('catalog_tier', 'standard'))
    if catalog_tier not in CATALOG_TIERS:
        raise CatalogError(f'{where}: catalog_tier must be one of {", ".join(CATALOG_TIERS)}')
    required = ADDON_REQUIRED_TEMPLATE if catalog_tier == 'template' else ADDON_REQUIRED_STANDARD
    _check_keys(data, required, ADDON_OPTIONAL, where)
    if data['status'] not in STATUSES:
        raise CatalogError(f'{where}: status must be one of {", ".join(STATUSES)}')
    documentation_url = data.get('documentation_url')
    if documentation_url:
        documentation_url = str(documentation_url).rstrip('/')
    docs = data.get('docs')
    if catalog_tier == 'template' and not documentation_url and not docs:
        raise CatalogError(f'{where}: template add-ons need documentation_url or docs')
    if docs:
        docs = str(docs).rstrip('/')
    releases = [
        _parse_release(release, f'{where}, release #{i + 1}')
        for i, release in enumerate(data['releases'])
    ]
    for higher, lower in zip(releases, releases[1:]):
        if _order_key(higher.version) < _order_key(lower.version):
            raise CatalogError(
                f'{where}: list releases from the highest to the lowest version '
                f'({higher.version} is listed before {lower.version})'
            )
    for link in data.get('links', []):
        if 'title' not in link or ('page' in link) == ('url' in link):
            raise CatalogError(f'{where}: each link needs a title and either a page or a url')
    return Addon(
        id=str(data['id']),
        name=str(data['name']),
        repo=str(data['repo']).rstrip('/'),
        docs=docs or '',
        summary=str(data['summary']).strip(),
        description=str(data['description']).strip(),
        status=str(data['status']),
        releases=releases,
        docs_index=data.get('docs_index', 'index.html'),
        release_notes=data.get('release_notes'),
        setup=data.get('setup'),
        maturity=data.get('maturity'),
        note=str(data.get('note', '')).strip(),
        technologies=[str(t) for t in data.get('technologies', [])],
        socs=[str(s) for s in data.get('socs', [])],
        requires=[str(r) for r in data.get('requires', [])],
        links=list(data.get('links', [])),
        catalog_tier=catalog_tier,
        documentation_url=documentation_url,
    )


def load_catalog(path: Path) -> list[Addon]:
    try:
        raw = yaml.safe_load(path.read_text(encoding='utf-8'))
    except (OSError, ValueError, yaml.YAMLError) as exc:
        # PyYAML raises ValueError for invalid dates, such as 2026-13-01.
        raise CatalogError(f'Cannot read add-on catalog {path}: {exc}') from exc
    if not isinstance(raw, dict) or not isinstance(raw.get('addons'), list):
        raise CatalogError(f'{path}: expected a top-level "addons" list')

    addons = [_parse_addon(data, i) for i, data in enumerate(raw['addons'])]

    ids = [addon.id for addon in addons]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise CatalogError(f'{path}: duplicate add-on id(s): {", ".join(duplicates)}')
    for addon in addons:
        unknown = [r for r in addon.requires if r not in ids]
        if unknown:
            raise CatalogError(f'{path}: {addon.id} requires unknown add-on(s): {", ".join(unknown)}')
    return addons


_CACHE: dict[Path, tuple[float, list[Addon]]] = {}


def get_catalog(app: Sphinx) -> tuple[Path, list[Addon]]:
    path = Path(app.srcdir) / app.config.addon_catalog_file
    mtime = path.stat().st_mtime if path.exists() else 0.0
    cached = _CACHE.get(path)
    if cached is None or cached[0] != mtime:
        _CACHE[path] = (mtime, load_catalog(path))
    return path, _CACHE[path][1]


# -- reStructuredText generation ----------------------------------------------

def _link(text: str, url: str) -> str:
    return f'`{text} <{url}>`__'


def _badge(kind: str) -> str:
    return f':addon-badge:`{kind}`'


def _ref(addon: Addon, text: str | None = None) -> str:
    return f':ref:`{text or addon.name} <{addon.label}>`'


def _indent(text: str, prefix: str = '   ') -> list[str]:
    return [prefix + line if line else '' for line in text.splitlines()]


def _list_table(rows: list[list[str]], *, header: list[str] | None = None,
                css_class: str | None = None, stub_columns: int = 0) -> list[str]:
    lines = ['.. list-table::', '   :widths: auto']
    if header:
        lines.append('   :header-rows: 1')
    if stub_columns:
        lines.append(f'   :stub-columns: {stub_columns}')
    if css_class:
        lines.append(f'   :class: {css_class}')
    lines.append('')
    for row in ([header] if header else []) + rows:
        for column, cell in enumerate(row):
            cell_lines = str(cell).splitlines() or [EMPTY]
            lines.append(('   * - ' if column == 0 else '     - ') + cell_lines[0])
            lines.extend(('       ' + line) if line else '' for line in cell_lines[1:])
    lines.append('')
    return lines


def _ncs_link(base: str, version: str) -> str:
    if re.fullmatch(r'\d+\.\d+\.\d+', version):
        url = f'{base}/{version}/nrf/releases_and_maturity/releases/release-notes-{version}.html'
    else:
        url = f'{base}/{version}/nrf/index.html'
    return _link(f'v{version}', url)


def _highlighted_status_badge(addon: Addon) -> str:
    kind = addon.status.lower()
    return f' {_badge(kind)}' if kind in HIGHLIGHTED_STATUSES else ''


class _Renderer:
    def __init__(self, addons: list[Addon], ncs_docs_url: str):
        self.addons = addons
        self.by_id = {addon.id: addon for addon in addons}
        self.ncs = ncs_docs_url.rstrip('/')

    def _standard_addons(self) -> list[Addon]:
        return [addon for addon in self.addons if not addon.is_template]

    def _template_addons(self) -> list[Addon]:
        return [addon for addon in self.addons if addon.is_template]

    def used_by(self, addon: Addon) -> list[Addon]:
        return [other for other in self.addons if addon.id in other.requires]

    def overview(self, _options: dict) -> list[str]:
        rows = []
        for addon in self._standard_addons():
            latest = addon.latest
            if latest:
                docs_url = addon.release_docs_url(latest)
                version = _link(f'v{latest.version}', docs_url) if docs_url else f'v{latest.version}'
                ncs = _ncs_link(self.ncs, latest.ncs)
            else:
                version = ncs = EMPTY
            rows.append([_ref(addon) + _highlighted_status_badge(addon), addon.summary, version, ncs])
        return _list_table(
            rows,
            header=['Add-on', 'Description', 'Latest release', 'nRF Connect SDK'],
            css_class='addon-overview',
        )

    def templates_overview(self, _options: dict) -> list[str]:
        rows = []
        for addon in self._template_addons():
            docs_url = addon.documentation_index_url()
            docs = _link('Documentation', docs_url) if docs_url else EMPTY
            rows.append([_ref(addon) + _highlighted_status_badge(addon), addon.summary, docs])
        return _list_table(
            rows,
            header=['Add-on', 'Description', 'Documentation'],
            css_class='addon-templates-overview',
        )

    def _template_info_rows(self, addon: Addon) -> list[list[str]]:
        rows = []
        latest = addon.latest
        if latest:
            rows.append([
                'Verified with nRF Connect SDK',
                _ncs_link(self.ncs, latest.ncs),
            ])
        docs_url = addon.documentation_index_url()
        if docs_url:
            rows.append(['Documentation', _link('Latest documentation', docs_url)])
        rows.append(['Source code', _link(addon.repo_slug, addon.repo)])
        status = _badge(addon.status.lower())
        if addon.maturity and addon.docs:
            maturity_url = addon.page_url('latest', addon.maturity)
            status += ' | ' + _link('Software maturity levels', maturity_url)
        rows.append(['Status', status])
        if addon.technologies:
            rows.append(['Technologies', ', '.join(addon.technologies)])
        if addon.socs:
            rows.append(['Supported SoCs', ', '.join(addon.socs)])
        if addon.requires:
            rows.append(['Builds on', ', '.join(_ref(self.by_id[r]) for r in addon.requires)])
        if addon.links:
            links = []
            for link in addon.links:
                url = link.get('url') or (
                    addon.page_url('latest', link['page']) if addon.docs else None
                )
                if url:
                    links.append(_link(link['title'], url))
            if links:
                rows.append(['More information', ' | '.join(links)])
        return rows

    def _info_rows(self, addon: Addon) -> list[list[str]]:
        rows = []
        latest = addon.latest
        if latest:
            rows.append([
                'Latest release',
                f'**v{latest.version}**, released on {latest.date.isoformat()}, '
                f'compatible with the nRF Connect SDK {_ncs_link(self.ncs, latest.ncs)}',
            ])

        docs = []
        if latest and latest.docs:
            docs.append(_link(f'Latest release (v{latest.version})', addon.release_docs_url(latest)))
        docs.append(_link('Development version (main branch)', addon.page_url('latest')))
        rows.append(['Documentation', ' | '.join(docs)])

        if addon.setup:
            rows.append([
                'Getting started',
                _link('Requirements and setup', addon.page_url(addon.latest_docs_folder, addon.setup)),
            ])
        rows.append(['Source code', _link(addon.repo_slug, addon.repo)])

        status = _badge(addon.status.lower())
        if addon.maturity:
            maturity_url = addon.page_url(addon.latest_docs_folder, addon.maturity)
            status += ' | ' + _link('Software maturity levels', maturity_url)
        rows.append(['Status', status])

        if addon.technologies:
            rows.append(['Technologies', ', '.join(addon.technologies)])
        if addon.socs:
            rows.append(['Supported SoCs', ', '.join(addon.socs)])
        if addon.requires:
            rows.append(['Builds on', ', '.join(_ref(self.by_id[r]) for r in addon.requires)])
        used_by = self.used_by(addon)
        if used_by:
            rows.append(['Used by', ', '.join(_ref(other) for other in used_by)])
        if addon.links:
            links = []
            for link in addon.links:
                url = link.get('url') or addon.page_url(addon.latest_docs_folder, link['page'])
                links.append(_link(link['title'], url))
            rows.append(['More information', ' | '.join(links)])
        return rows

    def _release_rows(self, addon: Addon) -> tuple[list[str], list[list[str]]]:
        with_notes = any(release.notes for release in addon.releases)
        header = ['Version', 'Release date', 'nRF Connect SDK', 'Documentation']
        if with_notes:
            header.append('Notes')

        development = [
            f'{_link("main", addon.tag_url("main"))} {_badge("development")}',
            EMPTY,
            EMPTY,
            _link('Documentation', addon.page_url('latest')),
        ]
        rows = [development + ([EMPTY] if with_notes else [])]

        latest = addon.latest
        for release in addon.releases:
            badges = ''
            if release is latest:
                badges = f' {_badge("latest")}'
            elif release.is_preview:
                badges = f' {_badge("preview")}'
            docs_url = addon.release_docs_url(release)
            notes_url = addon.release_notes_url(release)
            if docs_url:
                docs = _link('Documentation', docs_url)
                if notes_url:
                    docs += ' | ' + _link('Release notes', notes_url)
            else:
                docs = '*Not published*'
            row = [
                _link(f'v{release.version}', addon.tag_url(release.tag)) + badges,
                release.date.isoformat(),
                _ncs_link(self.ncs, release.ncs),
                docs,
            ]
            if with_notes:
                row.append(release.notes or EMPTY)
            rows.append(row)
        return header, rows

    def template_sections(self, _options: dict) -> list[str]:
        lines = []
        for addon in self._template_addons():
            lines += [f'.. _{addon.label}:', '', addon.name, SECTION_CHAR * len(addon.name), '']
            lines += addon.description.splitlines() + ['']
            if addon.note:
                lines += ['.. note::'] + _indent(addon.note) + ['']
            info = _list_table(self._template_info_rows(addon), css_class='addon-info', stub_columns=1)
            lines += info
        return lines

    def sections(self, _options: dict) -> list[str]:
        lines = []
        for addon in self._standard_addons():
            lines += [f'.. _{addon.label}:', '', addon.name, SECTION_CHAR * len(addon.name), '']
            lines += addon.description.splitlines() + ['']
            if addon.note:
                lines += ['.. note::'] + _indent(addon.note) + ['']
            info = _list_table(self._info_rows(addon), css_class='addon-info', stub_columns=1)
            header, rows = self._release_rows(addon)
            releases = _list_table(rows, header=header, css_class='addon-releases')
            lines += ['.. toggle::', '']
            lines += _indent('\n'.join(info)) + ['']
            lines += ['   .. rubric:: Releases', '']
            lines += _indent('\n'.join(releases)) + ['']
        return lines

    def _compatible_release_cell(self, addon: Addon, releases: list[Release]) -> str:
        if not releases:
            return EMPTY
        versions = []
        for release in sorted(releases, key=lambda r: version_key(r.version)):
            docs_url = addon.release_docs_url(release)
            text = _link(f'v{release.version}', docs_url) if docs_url else f'v{release.version}'
            if release.is_preview:
                text += f' {_badge("preview")}'
            versions.append(text)
        return ', '.join(versions)

    def _compatibility_detail_table(self, ncs: str,
                                    by_ncs: dict[str, list[tuple[Addon, Release]]]) -> list[str]:
        inner = [
            '.. list-table::',
            '   :widths: 42 58',
            '   :class: addon-compatibility-detail',
            '',
            '   * - Add-on',
            '     - Compatible release',
        ]
        for addon in self._standard_addons():
            matched = [r for a, r in by_ncs[ncs] if a is addon]
            inner.append(f'   * - {_ref(addon)}')
            inner.append(f'     - {self._compatible_release_cell(addon, matched)}')
        inner.append('')
        return inner

    def compatibility(self, _options: dict) -> list[str]:
        by_ncs: dict[str, list[tuple[Addon, Release]]] = {}
        for addon in self._standard_addons():
            for release in addon.releases:
                by_ncs.setdefault(release.ncs, []).append((addon, release))

        lines = [
            '.. list-table::',
            '   :header-rows: 1',
            '   :widths: 18 82',
            '   :class: addon-compatibility',
            '',
            '   * - nRF Connect SDK',
            '     - Compatible add-on releases',
        ]
        for ncs in sorted(by_ncs, key=version_key, reverse=True):
            lines.append(f'   * - {_ncs_link(self.ncs, ncs)}')
            lines.append('     -')
            for inner_line in self._compatibility_detail_table(ncs, by_ncs):
                lines.append(f'       {inner_line}' if inner_line else '')
            lines.append('')
        return lines

    def recent(self, options: dict) -> list[str]:
        limit = options.get('limit', 10)
        releases = [
            (addon, release)
            for addon in self._standard_addons()
            for release in addon.releases
        ]
        releases.sort(key=lambda item: (item[1].date, version_key(item[1].version)), reverse=True)
        rows = []
        for addon, release in releases[:limit]:
            docs_url = addon.release_docs_url(release)
            version = _link(f'v{release.version}', docs_url) if docs_url else f'v{release.version}'
            if release.is_preview:
                version += f' {_badge("preview")}'
            rows.append([release.date.isoformat(), _ref(addon), version,
                         _ncs_link(self.ncs, release.ncs)])
        return _list_table(
            rows,
            header=['Release date', 'Add-on', 'Version', 'nRF Connect SDK'],
            css_class='addon-recent',
        )


VIEWS = ('overview', 'sections', 'compatibility', 'recent', 'templates_overview', 'template_sections')


class AddonCatalogDirective(SphinxDirective):
    """Insert a generated view of the add-on catalog."""

    required_arguments = 1
    option_spec = {'limit': directives.positive_int}

    def run(self) -> list[nodes.Node]:
        view = self.arguments[0]
        if view not in VIEWS:
            raise self.error(f'Unknown add-on catalog view "{view}". Use one of: {", ".join(VIEWS)}')

        path, addons = get_catalog(self.env.app)
        self.env.note_dependency(str(path))

        renderer = _Renderer(addons, self.config.addon_catalog_ncs_docs_url)
        lines = getattr(renderer, view)(self.options)
        self.state_machine.insert_input(lines, str(path))
        return []


def addon_badge_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    kind = text.strip().lower()
    label = BADGES.get(kind, text.strip())
    node = nodes.inline(rawtext, label, classes=['addon-badge', f'addon-badge-{kind}'])
    return [node], []


def _validate_catalog(app: Sphinx) -> None:
    get_catalog(app)


def _export_json(app: Sphinx, exception: Exception | None) -> None:
    if exception or app.builder.format != 'html':
        return
    _, addons = get_catalog(app)
    data = {'addons': []}
    for addon in addons:
        item = asdict(addon)
        item['latest'] = addon.latest.version if addon.latest else None
        for release, raw in zip(addon.releases, item['releases']):
            raw['date'] = release.date.isoformat()
            raw['docs_url'] = addon.release_docs_url(release)
            raw['release_notes_url'] = addon.release_notes_url(release)
        item['development_docs_url'] = addon.page_url('latest') if addon.docs else None
        item['documentation_index_url'] = addon.documentation_index_url()
        data['addons'].append(item)
    out = Path(app.outdir) / 'addons.json'
    out.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_config_value('addon_catalog_file', 'addons.yml', 'env')
    app.add_config_value('addon_catalog_ncs_docs_url',
                         'https://nrfconnectdocs.nordicsemi.com/ncs', 'env')
    app.add_directive('addon-catalog', AddonCatalogDirective)
    app.add_role('addon-badge', addon_badge_role)
    app.connect('builder-inited', _validate_catalog)
    app.connect('build-finished', _export_json)
    return {
        'version': __version__,
        'parallel_read_safe': True,
        'parallel_write_safe': True,
    }
