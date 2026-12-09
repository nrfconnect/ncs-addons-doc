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
| `docs/addon_overview.rst` | Overview table, how to choose a version, and one section per add-on. |
| `docs/working_with_addons.rst` | Common information about add-ons and how to install them. |
| `docs/compatibility.rst` | The nRF Connect SDK compatibility matrix. |
| `docs/_extensions/addon_catalog.py` | Sphinx extension that renders the catalog (`addon-catalog` directive). |
| `docs/_static/css/addon_index.css` | Styles for the generated tables and badges. |
| `scripts/check_links.py` | Checks that all external links in the built documentation resolve. |
| `.github/actions/doc-*` | Composite actions for the documentation CI, shared by all add-on repositories (see [Shared documentation CI](#shared-documentation-ci)). |

The documentation workflows of this repository are thin callers of the shared actions described below.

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

The latest release (the highest version that is not a preview), the overview table, the recent releases table, and the compatibility matrix are updated automatically.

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

## Shared documentation CI

This repository provides the documentation CI for all nRF Connect SDK add-ons as [composite actions](https://docs.github.com/en/actions/sharing-automations/creating-actions/creating-a-composite-action).
Add-on repositories keep only a small workflow for each of them.
The workflows own the triggers (events, branches, paths, concurrency), the permissions, and the job (`runs-on`, checkout); the actions own the steps.

| Action | Purpose |
| --- | --- |
| `.github/actions/doc-build` | Builds the Sphinx documentation, derives the version (`latest`, `x.y.z`, `preview*`, or `PR-<n>`), and stores the archive and the PR preview comment as the `docs` artifact. |
| `.github/actions/doc-publish` | Runs after the build in the context of the default branch, uploads the archive to the documentation server, and creates or updates the PR preview comment. |
| `.github/actions/doc-remove` | Removes the PR preview from the documentation server when the pull request is closed. |

### Add-on configuration

Each action takes the required input `addon-name`, for example `addon-name: ncs-matter`, which must be the same for all three.
It is used for archive names, storage paths (`addons/<addon-name>/`), and the PR preview URLs.
The documentation is expected in `docs/` with a Sphinx `Makefile` and `docs/requirements-doc.txt`, and the HTML output in `docs/_build_sphinx/html`.

Composite actions cannot read the `secrets` and `vars` contexts, so the workflow passes the publishing configuration as inputs.
The secrets `NCS_DOC_SAS_PRS` and `NCS_DOC_SAS_MAIN` and the variables `NCS_DOC_PR_STORAGE_URL`, `NCS_DOC_STORAGE_URL`, and `NCS_DOC_PR_HOSTING_URL` are provided by the organization or the add-on repository.

### Inputs

`doc-build`:

| Input | Default | Description |
| --- | --- | --- |
| `addon-name` | required | Add-on identifier. |
| `docs-dir` | `docs` | Directory with the Sphinx `Makefile`. |
| `requirements-file` | `docs/requirements-doc.txt` | pip requirements of the documentation build. |
| `python-version` | `3.12` | Python version. |
| `sphinx-options` | empty | Passed as `SPHINXOPTS`, for example `-W --keep-going`. |
| `apt-packages` | empty | Space-separated apt packages to install, for example `graphviz plantuml`. |
| `doxygen` | `false` | Set to `true` to install Doxygen (needed for Breathe). |
| `doxygen-version` | `1.12.0` | Doxygen version to install. |
| `preview-extra-links` | empty | Extra PR preview links, one per line: `<changed file>\|<html page>\|<label>`. Pages built from changed `docs/**.rst` and `samples/**.rst` files are linked automatically. |
| `pr-hosting-url` | empty | PR preview hosting URL (`vars.NCS_DOC_PR_HOSTING_URL`). A default is used if empty. |

`doc-publish`: `addon-name`, `pr-storage-url`, `storage-url`, `sas-prs`, `sas-main` (all required), and `build-workflow` (default `doc_build.yml`), the file name of the build workflow whose artifact is published.

`doc-remove`: `addon-name`, `pr-storage-url`, and `sas-prs` (all required).

### Using the actions in an add-on repository

Add the three workflows, with the same `addon-name` in each.

`.github/workflows/doc_build.yml`:

```yaml
name: Documentation Build

permissions:
  contents: read

on:
  pull_request:
    types: [opened, synchronize, reopened]
    branches: [main]
    paths:
      - '.github/workflows/doc_build.yml'
      - 'docs/**'
  push:
    branches: [main]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - name: Checkout
        uses: actions/checkout@v6
        with:
          ref: ${{ github.event.pull_request.head.sha || github.sha }}
          fetch-depth: 0

      - name: Build documentation
        uses: nrfconnect/ncs-addons-doc/.github/actions/doc-build@main
        with:
          addon-name: ncs-matter
          doxygen: true
          apt-packages: graphviz plantuml
          pr-hosting-url: ${{ vars.NCS_DOC_PR_HOSTING_URL }}
```

`.github/workflows/doc_publish.yml`:

```yaml
name: Documentation Publish

permissions:
  contents: read
  actions: read
  pull-requests: write

on:
  workflow_run:
    workflows: ["Documentation Build"]   # name of the build workflow above
    types: [completed]

jobs:
  publish:
    runs-on: ubuntu-24.04
    if: ${{ github.event.workflow_run.conclusion == 'success' }}
    steps:
      - name: Publish documentation
        uses: nrfconnect/ncs-addons-doc/.github/actions/doc-publish@main
        with:
          addon-name: ncs-matter
          pr-storage-url: ${{ vars.NCS_DOC_PR_STORAGE_URL }}
          storage-url: ${{ vars.NCS_DOC_STORAGE_URL }}
          sas-prs: ${{ secrets.NCS_DOC_SAS_PRS }}
          sas-main: ${{ secrets.NCS_DOC_SAS_MAIN }}
```

`.github/workflows/doc_remove.yml`:

```yaml
name: Documentation Remove

permissions:
  contents: read

on:
  pull_request_target:
    types: [closed]
    branches: [main]

jobs:
  remove:
    runs-on: ubuntu-24.04
    steps:
      - name: Remove documentation preview
        uses: nrfconnect/ncs-addons-doc/.github/actions/doc-remove@main
        with:
          addon-name: ncs-matter
          pr-storage-url: ${{ vars.NCS_DOC_PR_STORAGE_URL }}
          sas-prs: ${{ secrets.NCS_DOC_SAS_PRS }}
```

The `@main` reference follows the latest version of the shared actions.
Pin it to a tag or a commit SHA if an add-on needs a stable CI.

Changes to the shared actions affect all add-ons, so test them from a branch first: point a workflow at `@<branch>` in one add-on repository, or use the workflows of this repository, which run the local copy (`uses: ./.github/actions/...`).
