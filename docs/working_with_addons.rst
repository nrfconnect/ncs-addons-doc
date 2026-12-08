.. _working_with_addons:

Working with add-ons
####################

.. contents::
   :local:
   :depth: 2

This page documents the shared west workspace setup for every add-on: choosing a release, installing the workspace with |nRFVSC| or west, and building a first sample.
Each add-on *Requirements and setup* page (linked from :ref:`addon_catalog`) covers what this page does not: licenses, hardware, partner tools, and any non-standard west flow.

.. _working_with_addons_choose_an_add_on:

Choosing an add-on
******************

On :ref:`addon_catalog`, select an add-on you want to work with, and note the following information:

.. list-table::
   :header-rows: 1
   :widths: 22 18 60

   * - Item
     - Location
     - Description
   * - Add-on and ``release_tag``
     - :ref:`addon_catalog`
     - Specific release tag or ``main`` for the development version.
   * - ``repository_URL`` and ``add-on-folder``
     - :ref:`addon_catalog`
     - ``repository_URL`` is the HTTPS URL for ``west init -m``.
       ``add-on-folder`` is the clone directory and ``west config manifest.path`` value (often the repository name, for example ``ncs-zigbee``).
   * - |NCS| revision (toolchain)
     - :ref:`ncs_compatibility`

       :ref:`addon_catalog`
     - |NCS| release the add-on release was verified against; sets the sdk-manager toolchain version for command-line work.

Installing the toolchain
*************************

Install host prerequisites and the |NCS| toolchain using `Installing the nRF Connect SDK`_, for the |NCS| revision paired with your add-on release (:ref:`ncs_compatibility` and :ref:`addon_catalog`).

.. _ncs_addons_setup_steps:

Installing an add-on
********************

After toolchain installation, fetch the west workspace with |nRFVSC| or the command line.

.. note::

   Some add-ons might require accounts, license review, or restricted tooling before you fetch the workspace.
   Open :guilabel:`Getting started` → *Requirements and setup* on the catalog entry and complete those items before ``west init`` or ``west update``.

.. tabs::

   .. group-tab:: nRF Connect for VS Code

      #. Open the nRF Connect extension in Visual Studio Code (:guilabel:`Activity Bar`).
      #. In :guilabel:`Welcome View`, click :guilabel:`Create a new application`.
      #. Click :guilabel:`Browse nRF Connect SDK Add-on Index`.
      #. Select the add-on.
      #. Select the add-on version.

      The extension sets ``manifest.path`` to the add-on and runs ``west update`` for the pinned |NCS| revision.
      See `nRF Connect for VS Code`_.

   .. group-tab:: Command line

      #. Launch the toolchain for the |NCS| revision from :ref:`working_with_addons_choose_an_add_on`:

         .. tabs::

            .. group-tab:: Windows

               .. parsed-literal::
                  :class: highlight

                  nrfutil sdk-manager toolchain launch --ncs-version *version* --terminal

            .. group-tab:: Linux

               .. parsed-literal::
                  :class: highlight

                  nrfutil sdk-manager toolchain launch --ncs-version *version* --shell

            .. group-tab:: macOS

               .. parsed-literal::
                  :class: highlight

                  nrfutil sdk-manager toolchain launch --ncs-version *version* --shell

         Replace *version* with the compatible |NCS| version (for example ``v3.4.0``).

      #. Point west at the add-on manifest.

         .. list-table::
            :header-rows: 1
            :widths: 22 39 39

            * - Criteria
              - New workspace
              - Existing |NCS| workspace
            * - Use when
              - No west workspace yet, or a dedicated folder for this add-on.
              - You already have a west workspace (often :file:`ncs` with ``manifest.path`` ``nrf``).
            * - Manifest
              - ``west init`` from the add-on repository (remote or local).
              - ``git clone`` the add-on, then ``west config manifest.path <add-on-folder>``.

      #. Initialize or switch the manifest:

         .. tabs::

            .. group-tab:: New workspace

               From the parent of the workspace directory:

               .. parsed-literal::
                  :class: highlight

                  west init -m *repository_URL* --mr *release_tag* *workspace-folder*
                  cd *workspace-folder*

               You can omit *workspace-folder* if you run the command inside an empty directory.

               Use the ``repository_URL``, ``release_tag``, and ``add-on-folder`` values from :ref:`working_with_addons_choose_an_add_on`.
               For development tip of tree, use ``main`` instead of a release tag.

               Example (:ref:`Matter add-on <addon_ncs-matter>` v1.0.1):

               .. code-block:: console

                  west init -m https://github.com/nrfconnect/ncs-matter --mr v1.0.1 my-workspace
                  cd my-workspace

               Some add-ons use a local manifest instead of ``west init -m``:

               .. parsed-literal::
                  :class: highlight

                  git clone --branch *release_tag* *repository_URL* *add-on-folder*
                  west init -l *add-on-folder*

            .. group-tab:: Existing |NCS| workspace

               .. parsed-literal::
                  :class: highlight

                  cd *workspace-folder*
                  git clone --branch *release_tag* *repository_URL* *add-on-folder*
                  west config manifest.path *add-on-folder*

               Use the *add-on-folder* value from :ref:`working_with_addons_choose_an_add_on` (for example ``hid`` for the :ref:`HID add-on <addon_ncs-hid>`).
               If not specified, use the repository name.

      #. Update the workspace:

         .. code-block:: console

            west update

         For less history at the same pinned revisions (when the add-on documents it):

         .. code-block:: console

            west update --narrow --fetch-opt=--depth=1

      #. If :file:`west.yml` imports another add-on, keep ``manifest.path`` on the top-level add-on manifest unless the add-on documentation says otherwise.

Add-on-specific setup
*********************

On :guilabel:`Getting started` → *Requirements and setup*, finish any remaining steps (environment variables, ``pip install``, ``west patch apply``, ``west zephyr-export``, hardware checks, partner tools, provisioning).
Then continue with :ref:`working_with_addons_verify_and_continue`.

.. _addons_existing_workspace:

Switching back to core |NCS|
============================

In a shared workspace, switch back when you need the ``nrf`` manifest (core development, another add-on, or tooling that assumes ``nrf``):

.. code-block:: console

   west config manifest.path nrf
   west update
   west config manifest.path

The last command should print ``nrf``.

.. _working_with_addons_verify_and_continue:

Verify and continue
*******************

#. Run ``west update`` and confirm it completes without errors.
#. Check that ``west config manifest.path`` prints the *add-on-folder* value from :ref:`working_with_addons_choose_an_add_on`.
#. Build and flash a sample for a board target on the add-on *Requirements and setup* page (see :ref:`addons_building`).

If a build fails, check that ``release_tag``, the |NCS| ``revision`` in :file:`west.yml`, and the launched toolchain match the add-on compatibility table before changing ``manifest.path``.

.. _addons_building:

Building and running samples
============================

Build and flash like any |NCS| application (|nRFVSC| or ``west build`` / ``west flash``; use sysbuild when required).
See `Building an application`_ and `Programming an application`_.

Available samples and board targets are described in each add-on's documentation.

Related material
****************

* :ref:`addon_catalog` — Add-on list, :ref:`addons_choosing_version`, and per-add-on setup links.
* :ref:`ncs_addons_coverage` — Types of add-on capabilities.
* :ref:`ncs_compatibility` — |NCS| and add-on version matrix.