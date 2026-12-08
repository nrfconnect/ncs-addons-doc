.. _addon_catalog:

Add-on catalog
##############

.. contents::
   :local:
   :depth: 1

The following table lists add-ons developed and maintained by Nordic Semiconductor, with the latest release of each.
Select an add-on name to open its section, release list, and documentation links.

.. addon-catalog:: overview

.. _addon_catalog_templates:

Application templates
*********************

The following entries appear in the |nRFVSC| add-on index.
Their documentation does not use the standard per-release drop-down on the documentation portal. 
Only the latest hosted revision is published.
For some entries, documentation is also available from the GitHub repository.

.. addon-catalog:: templates_overview

Select an add-on name in the table to jump to its section at the end of this page.

Supported SoCs in the standard add-on table reflect the latest add-on state.
For board targets in a specific release, see that release's documentation.

.. _addons_choosing_version:

Choosing an add-on version
**************************

Each section below starts with a short description of the add-on.
Click :guilabel:`Show details and releases` for status and all versions.

.. _addons_versions:

Add-on versions
===============

Latest release
  Highest version number, marked with :addon-badge:`latest`.
  Use for new development.

Earlier releases
  Use when you must stay on an older |NCS| version or maintain a shipping product on that tag.

Preview releases
  Marked with :addon-badge:`preview`.
  Evaluation only, not for production.

Development version
  ``main`` branch, marked with :addon-badge:`development`.
  Unreleased changes; interfaces can change without notice.

.. _addons_status:

Add-on status
=============

The **Status** row shows one of:

:addon-badge:`supported`
  Suitable for product development.
  Individual features may have a different `software maturity level <Software maturity levels_>`_.
  When documented per feature, **Status** links to that maturity page.

:addon-badge:`experimental`
  Development and evaluation only, not recommended for production.

:addon-badge:`maintenance`
  Critical fixes and security updates only.
  Do not use for new designs.

After you select an add-on and version, follow :ref:`working_with_addons` and the add-on *Requirements and setup* page.

.. addon-catalog:: sections

The following sections describe each application template listed in :ref:`addon_catalog_templates`.

.. addon-catalog:: template_sections

Related material
****************

* :ref:`addon_overview` — How add-ons relate to |NCS|.
* :ref:`ncs_compatibility` — Add-on and |NCS| version matrix for standard add-ons.