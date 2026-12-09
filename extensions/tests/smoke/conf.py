# Smoke test: the common configuration and all shared extensions must load and
# a minimal project must build.
from ncs_addon_doc.conf import addon_conf

project = 'ncs-addon-doc smoke test'

globals().update(addon_conf(
    __file__,
    project=project,
    addon_name='smoke',
    extensions=[
        'ncs_addon_doc.table_from_rows',
        'ncs_addon_doc.page_filter',
        'ncs_addon_doc.addon_kconfig',
        'ncs_addon_doc.memory_data',
        'ncs_addon_doc.memory_viz',
        'ncs_addon_doc.memory_layout_viz',
        'ncs_addon_doc.stack_viz',
        'ncs_addon_doc.options_from_kconfig',
    ],
    # The NCS theme is not a dependency of the package.
    html_theme='alabaster',
    html_theme_options={},
))

addon_kconfig_base_dir = '.'
