.. _ncs_compatibility:

nRF Connect SDK compatibility
#############################

Each add-on release is verified with one specific |NCS| version.
When you install an add-on release, its west manifest fetches this |NCS| version for you.
Using an add-on release with a different |NCS| version is not tested and might not work.

The following table lists the add-on releases that are compatible with each |NCS| version.
Use it to find the add-ons that you can combine with the |NCS| version you are working with.

For each |NCS| release, the nested table lists every standard add-on in the same order as in the :ref:`addon_catalog`.
An em dash (—) means that add-on has no verified release for that |NCS| version.
Application templates in :ref:`addon_catalog_templates` are not listed here.

.. addon-catalog:: compatibility

Releases marked as :addon-badge:`preview` are intended for early evaluation of upcoming features.
Do not use them for production.
