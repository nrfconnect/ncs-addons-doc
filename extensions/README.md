# ncs-addon-doc: shared Sphinx extensions

Sphinx extensions that are shared by the documentation of the nRF Connect SDK add-ons.
They are distributed as the Python package `ncs-addon-doc` (import name `ncs_addon_doc`), so an add-on repository does not keep its own copy.

| Extension | Provides |
| --- | --- |
| `ncs_addon_doc.conf` | Not an extension: the common `conf.py` configuration (`addon_conf()`). |
| `ncs_addon_doc.page_filter` | `page-filter` and `version-filter` directives. |
| `ncs_addon_doc.table_from_rows` | `table-from-rows` and `table-from-sample-yaml` directives. |
| `ncs_addon_doc.options_from_kconfig` | `options-from-kconfig` directive. |
| `ncs_addon_doc.addon_kconfig` | `kconfig` domain with the options found in the Kconfig files of the add-on. |
| `ncs_addon_doc.memory_data` | `memory-table`, `ram-table`, and `stack-table` directives. |
| `ncs_addon_doc.memory_viz` | `memory-board` and `ram-board` directives. |
| `ncs_addon_doc.memory_layout_viz` | `memory-layout-board` and `memory-layout-table` directives. |
| `ncs_addon_doc.stack_viz` | `stack-board` directive. |

## Using the extensions in an add-on

1. Add the package to the documentation requirements, for example `docs/requirements-doc.txt`:

   ```
   ncs-addon-doc @ git+https://github.com/nrfconnect/ncs-addons-doc@main#subdirectory=extensions
   ```

2. Enable the extensions in `docs/conf.py` by their full name, preferably through `addon_conf()` (see below):

   ```python
   extensions = [
       'ncs_addon_doc.page_filter',
       'ncs_addon_doc.memory_data',
   ]
   ```

The documentation workflows need no change, because `pip install -r docs/requirements-doc.txt` also installs the extensions.
A local build works the same way.
To try a local checkout of the extensions, run `pip install -e <path to ncs-addons-doc>/extensions`.

## Common configuration

`ncs_addon_doc.conf.addon_conf()` returns the Sphinx configuration that is the same for all add-ons, so `docs/conf.py` only contains what is specific to the add-on:

```python
from ncs_addon_doc.conf import addon_conf

project = 'My add-on for nRF Connect SDK'

globals().update(addon_conf(
    __file__,
    project=project,
    addon_name='ncs-my-addon',    # the same as `addon-name` in the workflows
    breathe=True,                 # Doxygen and Breathe, omit if not used
    extensions=['ncs_addon_doc.page_filter'],
))

# Anything add-on specific follows, and can override the common values.
```

It provides:

* the copyright and author, the NCS theme with its header links (the add-on index is the **nRF Connect SDK Add-ons** button), `versions.json` for the version switcher, and the exclude patterns,
* the extensions `sphinx_tabs.tabs`, `sphinx_togglebutton`, `sphinx_copybutton`, and `sphinx_substitution_extensions`, and with `breathe=True` also `breathe` and `sphinxcontrib.mscgen` with the Breathe project of the add-on,
* `rst_prolog` with an include of `shortcuts.txt`, so that its substitutions are defined before the document content and also work in code blocks with the `:substitutions:` option:

  ```rst
  .. code-block:: console
     :substitutions:

     nrfutil sdk-manager toolchain launch --ncs-version v|ncs_version| --shell
  ```

* `rst_epilog` with the content of `links.txt`, in which the `|substitutions|` of `shortcuts.txt` are expanded, because Sphinx does not expand them in external link URIs.

Other arguments:

| Argument | Description |
| --- | --- |
| `theme_options` | Added to `html_theme_options`. |
| `substitutions` | Substitutions for `links.txt` instead of the ones read from `shortcuts.txt`. Use `read_substitutions(doc_dir, extra)` to add substitutions from another source, for example the west manifest. |
| other keyword arguments | Any Sphinx configuration value, which overrides the common one. |

The NCS theme (`sphinx-ncs-theme`) and Breathe are not dependencies of the package, so the add-on keeps them in its requirements.

## Configuration values

| Value | Extension | Default | Description |
| --- | --- | --- | --- |
| `page_filter_versions_file` | `page_filter` | `versions.json` | Version list, relative to the documentation source directory. |
| `memory_data_dir` | `memory_data` and the memory and stack viewers | `data/memory` | Board YAML files, relative to the documentation source directory. |
| `memory_data_internal_columns` | `memory_data` | Matter columns | Internal NVM table columns, as a list of `(partition id, header label, mode)`. The mode is `True` for "used / free", `False` for the size, and `'measured'` for "used / free" only when the sample reports usage. |
| `memory_data_external_column_order` | `memory_data` | `['slot1']` | Order of the external NVM columns. |
| `memory_data_external_used_free_ids` | `memory_data` | `['slot1']` | External partitions whose column header gets "(used / free)". |
| `memory_viz_partition_colors` | `memory_viz` | `{}` | `{partition id: (used color, free color)}`, merged into the default colors. |
| `memory_viz_split_usage_ids` | `memory_viz` | Matter set | Partitions drawn with used and free parts. |
| `memory_viz_always_visible_bar_ids` | `memory_viz` | Matter set | Partitions drawn in the bar even when they are narrow or `legend_only`. |
| `memory_viz_internal_legend_order` | `memory_viz` | Matter order | Internal NVM legend order. |
| `memory_viz_external_legend_order` | `memory_viz` | Matter order | External NVM legend order. |
| `table_from_rows_base_dir` | `table_from_rows` | none | Repository root used to resolve sample paths. |
| `table_from_sample_yaml_board_reference` | `table_from_rows` | none | Include file with the board rows for `table-from-sample-yaml`. |
| `options_from_kconfig_base_dir` | `options_from_kconfig` | none | Kconfig source tree root. |
| `addon_kconfig_base_dir` | `addon_kconfig` | none | Directory searched for Kconfig files. |
| `addon_kconfig_extra_dirs` | `addon_kconfig` | `[]` | More directories to search. |
| `kconfig_external_base_url` | `addon_kconfig` | none | Base URL for links to options that are not defined in the add-on. |

## Versioning

An add-on takes the version of the extensions from the ref in its requirements file.
Use `@main` while an add-on is developed, and pin a tag or a commit SHA on release branches (`v*-branch`) and for released documentation, so a later change of the extensions cannot break documentation that was already released.
Change the extensions in a backward compatible way, or add a new option, so that the add-ons that use `@main` keep building.

## Checking a change

```console
pip install ./extensions
sphinx-build -W --keep-going -b html extensions/tests/smoke build/smoke
```

The same smoke build runs in CI (`Extensions Check`).
Build the documentation of at least one add-on with the changed extensions before merging a change to the behavior of an extension.
