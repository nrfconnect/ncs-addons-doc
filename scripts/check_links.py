#!/usr/bin/env python3
#
# Copyright (c) 2026 Nordic Semiconductor ASA
#
# SPDX-License-Identifier: LicenseRef-Nordic-5-Clause

"""Check the external links in the built add-on index documentation.

The script collects all external links from the HTML files of a Sphinx build
and checks that they resolve. It is mainly used to verify that the
documentation, release notes, and Git tag links generated from
``docs/addons.yml`` exist.

The public documentation host (nrfconnectdocs.nordicsemi.com) blocks
automated requests, so links to it are checked against the storage origin that
serves the same files. Use ``--origin`` to change it.

Usage::

    python scripts/check_links.py [docs/_build_sphinx/html]
"""

import argparse
import concurrent.futures
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlsplit, urlunsplit

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HTML_DIR = REPO_ROOT / 'docs' / '_build_sphinx' / 'html'
DOCS_HOST = 'nrfconnectdocs.nordicsemi.com'
# Docset folder of this repository on the documentation server. Keep in sync with
# the `addon-name` passed to the documentation actions.
DOC_ADDON_NAME = 'addon-index'
DEFAULT_ORIGIN = 'ncsdoc.z6.web.core.windows.net'

# Hosts that reject automated requests and have no reachable origin.
UNVERIFIABLE_HOSTS = {
    'academy.nordicsemi.com',
    'devzone.nordicsemi.com',
    'docs.nordicsemi.com',
    'www.nordicsemi.com',
}

# Links that do not point to content worth checking.
SKIP_HOSTS = {
    'www.sphinx-doc.org',
    'github.com/readthedocs/sphinx_rtd_theme',
    'readthedocs.org',
    'fonts.googleapis.com',
    'fonts.gstatic.com',
}


class _LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: set[str] = set()

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        href = dict(attrs).get('href') or ''
        if href.startswith(('http://', 'https://')):
            self.links.add(urldefrag(href)[0])


def collect_links(html_dir: Path) -> dict[str, set[str]]:
    links: dict[str, set[str]] = {}
    for page in sorted(html_dir.rglob('*.html')):
        if page.parts[-2:-1] == ('_static',) or page.name in ('genindex.html', 'search.html'):
            continue
        parser = _LinkParser()
        parser.feed(page.read_text(encoding='utf-8'))
        for link in parser.links:
            host = urlsplit(link).netloc
            if host in SKIP_HOSTS or any(link.startswith(f'https://{s}') for s in SKIP_HOSTS):
                continue
            links.setdefault(link, set()).add(page.relative_to(html_dir).as_posix())
    return links


def own_docs_prefix() -> str | None:
    """URL prefix of this docset, which is not published before the first deployment."""
    return f'https://{DOCS_HOST}/addons/{DOC_ADDON_NAME}/'


def _request_url(url: str, origin: str) -> str:
    parts = urlsplit(url)
    if parts.netloc == DOCS_HOST and origin:
        parts = parts._replace(scheme='https', netloc=origin)
    return urlunsplit(parts)


def check(url: str, origin: str, retries: int = 2) -> tuple[str, int | str]:
    target = _request_url(url, origin)
    request = urllib.request.Request(target, headers={'User-Agent': 'ncs-addon-index-link-check'})
    result: int | str = 'unknown'
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return url, response.status
        except urllib.error.HTTPError as exc:
            result = exc.code
            if exc.code not in (429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, TimeoutError) as exc:
            result = str(getattr(exc, 'reason', exc))
        time.sleep(2 * (attempt + 1))
    return url, result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('html_dir', nargs='?', type=Path, default=DEFAULT_HTML_DIR,
                        help='directory with the built HTML files')
    parser.add_argument('--origin', default=DEFAULT_ORIGIN,
                        help=f'host used to check {DOCS_HOST} links (empty to check directly)')
    parser.add_argument('--jobs', type=int, default=16, help='number of parallel requests')
    args = parser.parse_args()

    if not args.html_dir.is_dir():
        print(f'error: {args.html_dir} does not exist, build the documentation first', file=sys.stderr)
        return 2

    links = collect_links(args.html_dir)
    own_prefix = own_docs_prefix()
    unverified = sorted(
        url for url in links
        if urlsplit(url).netloc in UNVERIFIABLE_HOSTS or (own_prefix and url.startswith(own_prefix))
    )
    to_check = sorted(set(links) - set(unverified))
    print(f'Checking {len(to_check)} external links from {args.html_dir}')

    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as executor:
        for url, status in executor.map(lambda u: check(u, args.origin), to_check):
            if not (isinstance(status, int) and status < 400):
                failures.append((url, status))

    for url in unverified:
        print(f'NOT VERIFIED {url}')
    for url, status in failures:
        pages = ', '.join(sorted(links[url]))
        print(f'BROKEN [{status}] {url}\n    in: {pages}')

    print(f'{len(to_check) - len(failures)} OK, {len(failures)} broken, {len(unverified)} not verified')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
