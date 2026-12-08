# nRF Connect SDK add-on index

This repository contains the landing documentation for the nRF Connect SDK add-ons developed by Nordic Semiconductor.
It lists every add-on with its releases, links to the documentation of each release, and the compatible nRF Connect SDK versions.
It also contains common information that applies to all add-ons, such as installation instructions.

The documentation is published at <https://nrfconnectdocs.nordicsemi.com/addons/addon-index/latest/index.html>.
The **nRF Connect SDK Add-ons** button in the header of the nRF Connect SDK documentation theme is meant to point to this location.

## Repository structure

| Path | Description |
| --- | --- |
| `docs/addons.yml` | Add-on catalog: the single source of all add-on and release information. |
| `docs/index.rst` | Landing page with a short introduction and the recent releases. |
| `docs/addon_catalog.rst` | Standard add-on table, version guidance, sections, and application templates with latest-only docs. |
| `docs/addon_overview.rst` | How add-ons relate to |NCS| (release model, documentation, support). |
| `docs/working_with_addons.rst` | Common information about add-ons and how to install them. |
| `docs/compatibility.rst` | The nRF Connect SDK compatibility matrix. |
| `docs/_extensions/addon_catalog.py` | Sphinx extension that renders the catalog (`addon-catalog` directive). |
| `docs/_static/css/addon_index.css` | Styles for the generated tables and badges. |
| `scripts/check_links.py` | Checks that all external links in the built documentation resolve. |
| `.github/doc-addon.env` | Name of the docset folder on the documentation server (`DOC_ADDON_NAME`). |

The Sphinx setup and the documentation workflows follow the same structure as the other add-on repositories, for example [ncs-matter](https://github.com/nrfconnect/ncs-matter).

## Building the documentation

Install the requirements and build the HTML documentation:

```console
python -m venv .venv
.venv/bin/pip install -r docs/requirements-doc.txt     # Windows: .venv\Scripts\pip install ...
cd docs
make html                                              # Windows: make.bat html
```

The output is generated in `docs/_build_sphinx/html`.
To preview it, serve the directory with `python -m http.server` from that directory and open <http://localhost:8000>.

The CI builds the documentation with warnings treated as errors (`make html SPHINXOPTS="-W --keep-going"`).

## Updating the add-on information

All add-on information comes from `docs/addons.yml`.
The supported fields are described in the comment at the top of the file.
The build fails with a descriptive error if a required field is missing, a field name or status is misspelled, or the releases are not listed from the highest to the lowest version.

### Adding a release

Add an entry to the `releases` list of the add-on, keeping the list ordered from the highest to the lowest version.
A new release usually goes at the top, but a maintenance release of an older release line, for example 1.4.1 after 2.0.0, goes below the higher versions:

```yaml
      - version: 1.1.0
        tag: v1.1.0
        date: 2026-12-01
        ncs: 3.5.0
```

* `ncs` is the nRF Connect SDK version from the `west.yml` file of the add-on at the release tag.
* Use `type: preview` for preview releases.
* Use `docs: false` if the documentation of the release is not published.
* Use `release_notes: <page>` if the release notes page of this release differs from the add-on default.

The latest release (the highest version that is not a preview), the overview table, the recent releases table, and the compatibility matrix are updated automatically for **standard** add-ons.
Use `catalog_tier: template` for application templates whose hosted documentation publishes only the latest revision; they appear under **Application templates** on the catalog page and are omitted from the compatibility matrix and recent releases.

### Adding an add-on

Add a new entry to the `addons` list.
The order of the entries is the order on the add-on overview page.
Set `status` to the level stated by the add-on documentation (`Supported`, `Experimental`, or `Maintenance`), and use `maturity` to link to its software maturity page if it has one.
Each add-on gets a reference label `addon_<id>`, which you can use in reStructuredText, for example ``:ref:`addon_ncs-matter` ``.

### Checking the links

After a build, check that all generated links resolve:

```console
python scripts/check_links.py
```

Links to `nrfconnectdocs.nordicsemi.com` are checked against the storage origin of the documentation server, because the public host blocks automated requests.
Links to other Nordic Semiconductor websites that block automated requests are listed as not verified.
The link check also runs in CI for pull requests and once a week.

## Machine-readable catalog

Each build also writes the catalog to `addons.json` in the HTML output, with resolved documentation and release notes URLs.
Other tools and docsets can use it, for example to list related add-ons.
