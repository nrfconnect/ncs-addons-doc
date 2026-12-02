.. _addon_overview:

Add-on overview
###############

.. contents::
   :local:
   :depth: 2

Add-ons extend the |NCS| with optional stacks, libraries, samples, and reference applications in separate Git repositories.
This page lists every add-on Nordic develops and maintains, explains how add-ons relate to |NCS| releases, and helps you pick a version.

When you know which add-on you need, use the catalog table below, then follow :ref:`working_with_addons` and that add-on's *Requirements and setup* page.

About add-ons
*************

An add-on is a supplementary software package that extends |NCS| without being part of the main SDK release tree.
It is delivered as a `west <West_>`_ **manifest repository**: :file:`west.yml` pins the |NCS| revision and any imported add-ons or modules.

* Each add-on has its own repository, release notes, and hosted documentation.
* Releases are listed in this catalog and in the nRF Connect for VS Code add-on index.
* Add-ons use the same toolchain, CMake/Kconfig workflow, and Zephyr boards as core |NCS|; they add product-specific sources on top.

Add-ons are not a replacement for |NCS|.
If your boards and workflows are already covered in core |NCS| documentation, the default ``nrf`` west workspace is enough.

Each add-on follows its own release cycle.
Each release is verified with one specific |NCS| version (see :ref:`ncs_compatibility` and the add-on compatibility table).
Some add-ons import others; for example, the :ref:`Matter and Zigbee add-on <addon_ncs-matter-zigbee>` uses the :ref:`Zigbee R23 add-on <addon_ncs-zigbee>` via its manifest.

Rationale
=========

|NCS| ships on a fixed cadence with broad scope.
Add-ons let Nordic ship focused or optional software on a different schedule, without putting every stack in the default download or tying it to one |NCS| release.

Add-ons are a good fit when support is optional or licensed separately, when a protocol or vertical must evolve on its own timeline, or when documentation is needed before full core integration.

Release model
=============

An add-on version does not imply a new |NCS| major or minor release.
Each add-on documents supported |NCS| revisions in release notes and compatibility tables.
Before you change versions in production, use those tables—do not assume the latest |NCS| tag works with any add-on tag.

.. _ncs_addons_coverage:

What add-ons cover
==================

Types of capabilities (not a product list):

.. list-table::
   :header-rows: 1
   :widths: 26 38 36

   * - Type
     - What you get
     - How to choose
   * - Protocol or stack
     - Stack, libraries, and samples on a pinned |NCS| version
     - This catalog and add-on docs when core |NCS| does not cover your device
   * - Reusable capability
     - Libraries and samples for many applications (for example Edge AI middleware)
     - Add-on samples; may be imported by a solution add-on manifest
   * - Solution or vertical
     - End-to-end reference combining protocols and domain logic
     - Add-on compatibility table; not a substitute for core getting started
   * - Third-party ecosystem
     - Partner stacks with extra licensing or tooling
     - Add-on *Requirements and setup* before install
   * - Program or silicon
     - Family-specific SDK before full core integration
     - This catalog or your Nordic program contact

Add-on catalog
**************

The following table lists all add-ons with their latest releases.
Select an add-on name to see details and all releases.

.. addon-catalog:: overview

Supported SoCs in the table reflect the latest add-on state.
For board targets in a specific release, see that release's documentation.

Documentation for each add-on
******************************

Each add-on publishes versioned documentation, linked from its catalog section.
Typical contents:

* *Requirements and setup* — Hardware, licenses, tools, and steps after :ref:`working_with_addons`.
* Release notes and compatibility — History and add-on ↔ |NCS| mapping.
* Samples, libraries, and configuration — Board targets, Kconfig, and devicetree.

Generic |NCS| topics (toolchain install, build and flash, device guides) remain in the `Installing the nRF Connect SDK`_ and related |NCS| guides.

.. _addons_documentation:

Finding hosted documentation
============================

Add-on documentation is published at:

.. parsed-literal::
   :class: highlight

   https\://nrfconnectdocs.nordicsemi.com/addons/*addon*/*version*/

Use the release number (for example ``1.0.1``) or ``latest`` for the development branch on ``main``.
Match the doc version to the add-on version you installed; use the :guilabel:`Versions` menu in the doc header to switch.

.. _addons_support:

Getting help
============

Questions and support: `DevZone`_.
Training: `Nordic Developer Academy`_.
Problems with this catalog (missing add-on, wrong link): `ncs-addons-doc repository`_.

Contributing add-ons to the index: `ncs-app-index repository <ncs-app-index_>`_.

.. _addons_choosing_version:

Choosing an add-on version
**************************

Each catalog section starts with a short description.
Click :guilabel:`Show details and releases` for status and all versions.

.. _addons_versions:

Add-on versions
===============

The list of releases of each add-on contains the following versions:

Latest release
  The release with the highest version number, marked with :addon-badge:`latest`.
  Use it for new development.

Earlier releases
  Use an earlier release if you need to stay on an older |NCS| version, or to maintain a product that is based on that release.

Preview releases
  Releases marked with :addon-badge:`preview` give early access to upcoming features and new devices.
  Use them only for evaluation, not for production.

Development version
  The ``main`` branch of the add-on repository, marked with :addon-badge:`development`.
  It contains the latest changes that are not yet released, and it can change at any time.

.. _addons_status:

Add-on status
=============

The **Status** row of each add-on shows one of the following values:

:addon-badge:`supported`
  The add-on is suitable for product development.
  Individual features of the add-on can still have a different `software maturity level <Software maturity levels_>`_.
  Where the add-on documents the maturity of its features, the **Status** row links to that page.

:addon-badge:`experimental`
  The add-on is available for development and evaluation, but it is not recommended for production.
  Its interfaces and behavior can change between releases.

:addon-badge:`maintenance`
  The add-on only receives critical bug fixes and security updates.
  Do not use it for new designs.

Related material
****************

* :ref:`working_with_addons` — Workspace setup (|nRFVSC| and west, shared for all add-ons).
* :ref:`ncs_compatibility` — Add-on releases paired with |NCS| versions.

.. addon-catalog:: sections