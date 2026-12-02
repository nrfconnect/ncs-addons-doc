.. _working_with_addons:

Working with add-ons
####################

.. contents::
   :local:
   :depth: 2

Install an add-on by pointing west at the add-on manifest repository (``west init -m`` or ``west config manifest.path``), then running ``west update``.
Use |nRFVSC| or the command-line steps in :ref:`ncs_addons_setup_steps`.
The placeholders below come from the add-on *Requirements and setup* page linked on :ref:`addon_overview`.

Prerequisites
*************

#. Toolchain — Host prerequisites and |NCS| toolchain for the |NCS| revision that matches your add-on release.
   Install per `Installing the nRF Connect SDK`_, using that |NCS| version (from :ref:`ncs_compatibility` or the add-on compatibility table).
#. Manifest parameters — Select them from the add-on *Requirements and setup* page or :file:`west.yml` at the chosen tag:

   * ``repository_URL``
   * ``release_tag`` (or ``main`` for the development manifest)
   * ``add-on-folder`` — directory name and ``west config manifest.path`` value (for example ``ncs-zigbee``)

   Complete any extra requirements on that page (hardware, ``pip install``, licenses, ``west patch apply``, and similar) after ``west update``.

.. _ncs_addons_setup_steps:

Installing an add-on
********************

With ``manifest.path`` set to ``nrf``, west uses the |NCS| manifest.
Set ``manifest.path`` to the add-on folder (or ``west init -m`` from the add-on repo) so ``west.yml`` in that folder is the manifest (``self``): pinned |NCS| ``revision``, ``import`` projects, and add-on sources.

.. note::
   Switching the manifest to an add-on runs ``west update`` for all projects to the revisions in that manifest, including |NCS|.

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

      Run from a toolchain shell (``nrfutil sdk-manager toolchain launch``; see **Prerequisites**).

      #. Launch the toolchain for the compatible |NCS| version:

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

      #. Choose how to point west at the add-on.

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

               Use **Manifest parameters** from **Prerequisites**.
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

               If the add-on documents ``west init --manifest-url`` / ``--manifest-rev`` or ``west init --local``, treat that as the same pattern as ``west init -m`` or ``west init -l`` on the add-on page.

            .. group-tab:: Existing |NCS| workspace

               .. parsed-literal::
                  :class: highlight

                  cd *workspace-folder*
                  git clone --branch *release_tag* *repository_URL* *add-on-folder*
                  west config manifest.path *add-on-folder*

               Use *add-on-folder* from the add-on setup guide (for example ``hid`` for the :ref:`HID add-on <addon_ncs-hid>`).
               If unset, use the repository name.

      #. Update the workspace:

         .. code-block:: console

            west update

         For less history at the same pinned revisions (when the add-on documents it):

         .. code-block:: console

            west update --narrow --fetch-opt=--depth=1

      #. If :file:`west.yml` imports another add-on, keep ``manifest.path`` on the top-level add-on manifest unless the add-on documentation says otherwise.
      
      Some add-ons require ``west patch apply`` or ``west zephyr-export`` after ``west update``—follow the add-on *Requirements and setup* page.

.. _addons_existing_workspace:

Switching back to core |NCS|
============================

In a shared workspace, switch back when you need the ``nrf`` manifest (core development, another add-on, or tooling that assumes ``nrf``):

.. code-block:: console

   west config manifest.path nrf
   west update
   west config manifest.path

The last command should print ``nrf``.

Verify and continue
*******************

``west update`` exits without errors; ``west config manifest.path`` prints the add-on folder name.
If a build fails, verify ``release_tag``, the |NCS| ``revision`` in the add-on :file:`west.yml`, and the launched toolchain version match the add-on compatibility table before changing ``manifest.path``.

.. _addons_building:

Building and running samples
============================

Build and flash like any |NCS| application (|nRFVSC| or ``west build`` / ``west flash``; use sysbuild when required).
See `Building an application`_ and `Programming an application`_.

Samples and board targets are described in each add-on's documentation.

Related material
****************

* :ref:`addon_overview` — Catalog, :ref:`addons_choosing_version`, and per-add-on setup links.
* :ref:`ncs_addons_coverage` — Types of add-on capabilities.
* :ref:`ncs_compatibility` — |NCS| and add-on version matrix.