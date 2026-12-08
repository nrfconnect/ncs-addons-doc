.. _addon_overview:

Add-on overview
###############

.. contents::
   :local:
   :depth: 2

Add-ons extend the |NCS| with optional stacks, libraries, samples, and reference applications in separate Git repositories.
This page lists every add-on Nordic develops and maintains, and explains how add-ons relate to |NCS| releases.

When you know which add-on you need, use the :ref:`addon_catalog` table, then follow :ref:`working_with_addons`.

About add-ons
*************

An add-on is a supplementary software package that extends |NCS| without being part of the main SDK release tree.
It is delivered as a `west <West_>`_ manifest repository.
:file:`west.yml` pins the |NCS| revision and any imported add-ons or modules.

* Each add-on has its own repository, release notes, and hosted documentation.
* Releases are listed in the :ref:`addon_catalog` and in the nRF Connect for VS Code add-on index.
* Add-ons use the same toolchain, CMake/Kconfig workflow, and Zephyr boards as core |NCS|. 
  They add product-specific sources on top.

Add-ons are not a replacement for |NCS|.
If your boards and workflows are already covered in core |NCS| documentation, the default ``nrf`` west workspace is enough.

Each add-on follows its own release cycle.
Each release is verified with one specific |NCS| version (see :ref:`ncs_compatibility` and the add-on compatibility table).
Some add-ons build on other add-ons.
The top-level :file:`west.yml` lists those add-ons under ``import``.
``west update`` checks out the pinned revisions.
For example, :ref:`Matter and Zigbee add-on <addon_ncs-matter-zigbee>` imports :ref:`Zigbee R23 add-on <addon_ncs-zigbee>`.

Rationale
=========

|NCS| ships on a fixed cadence with broad scope.
Add-ons let Nordic Semiconductor ship focused or optional software on a different schedule, without putting every stack in the default download or tying it to one |NCS| release.

Add-ons are a good fit when support is optional or licensed separately, when a protocol or vertical must evolve on its own timeline, or when documentation is needed before full core integration.

Release model
=============

An add-on version does not imply a new |NCS| major or minor version.
Each add-on documents supported |NCS| revisions in release notes and compatibility tables.

.. note::
  
  Before you change versions in production, refer to those tables.
  Do not assume the latest |NCS| tag works with any add-on tag.

.. _ncs_addons_coverage:

What add-ons cover
==================

Categories below describe scope, not a product list.
Use :ref:`addon_catalog` to pick a specific add-on.

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - Category
     - Description
   * - Protocol or stack
     - Wireless or network stack, libraries, and samples on a pinned |NCS| version.
       Typical when core |NCS| does not ship that protocol for your SoC or release line.
   * - Reusable capability
     - Libraries and samples meant to integrate into your own application (for example on-device ML middleware).
       Other add-ons may list the same repository under ``import`` in :file:`west.yml`.
   * - Solution or vertical
     - Reference application that combines several stacks and product logic.
       Use to evaluate or fork a domain design; it does not replace core |NCS| getting started.
   * - Application template
     - End-to-end reference or host application delivered as a west manifest add-on (also listed in the nRF Connect for VS Code add-on index).
       Hosted documentation may publish only the latest revision; see :ref:`addon_catalog_templates`.
   * - Third-party ecosystem
     - Partner-owned stack with its own license acceptance, accounts, or tools.
       Read *Requirements and setup* before you install.
   * - Program or silicon
     - Family- or program-specific deliverable published outside the main |NCS| tree.
       Listed in the catalog when public; otherwise your Nordic program contact provides access.

Documentation for each add-on
******************************

Standard add-ons in :ref:`addon_catalog` publish versioned documentation on the documentation portal (one folder per release).
:ref:`addon_catalog_templates` lists application templates and other add-ons whose hosted docs track only the latest revision.

Typical contents for a versioned add-on:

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

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - If you need
     - Where to go
   * - Help with an add-on (usage, defects, product support)
     - `DevZone`_
   * - Courses on |NCS| and wireless technologies
     - `Nordic Developer Academy`_
   * - A fix for this catalog (missing add-on, wrong link, compatibility data)
     - `ncs-addons-doc repository`_
   * - To publish a new add-on in the index
     - `ncs-app-index repository <ncs-app-index_>`_

Related material
****************

* :ref:`addon_catalog` — Add-on list, releases, and setup links.
* :ref:`working_with_addons` — Workspace setup (|nRFVSC| and west).
* :ref:`ncs_compatibility` — Add-on and |NCS| version matrix.