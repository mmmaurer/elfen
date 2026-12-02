Installation
============

Package installation
--------------------

The default installation contains every feature area for the spaCy backbone
and does not install PyTorch. To install the current release of the package,
you can use ``pip``:

.. code-block:: bash

    python -m pip install elfen

Heavy or optional dependencies are available as extras:

.. list-table::
   :header-rows: 1

   * - Extra
     - Command
     - Adds
   * - ``stanza``
     - ``pip install "elfen[stanza]"``
     - The stanza backbone (installs PyTorch).
   * - ``transformers``
     - ``pip install "elfen[transformers]"``
     - spaCy transformer pipelines such as ``en_core_web_trf`` (installs PyTorch).
   * - ``pyarrow``
     - ``pip install "elfen[pyarrow]"``
     - Arrow interoperability (for example ``fastexcel.to_arrow()``).
   * - ``all``
     - ``pip install "elfen[all]"``
     - All of the above; broadest coverage.

The default configuration, ``CONFIG_ALL``, uses the spaCy backbone and does
not require any optional extra. If you select ``backbone="stanza"`` without
installing the ``stanza`` extra, ELFEN raises an ``ImportError`` with the
installation command.

You can also install the package from source:

.. code-block:: bash

    python -m pip install git+https://github.com/mmmaurer/elfen.git

To install an editable version of the package, you can use the following command:

.. code-block:: bash

    python -m pip install -e git+https://github.com/mmmaurer/elfen.git

Per-Python-version constraints
------------------------------

The repository contains tested constraint sets for every supported Python
minor version (3.10 to 3.14) in the ``constraints/`` directory. Use them when
you need a reproducible environment or when you want to prevent the resolver
from picking a newer, untested transitive dependency:

.. code-block:: bash

    curl -O https://raw.githubusercontent.com/mmmaurer/elfen/main/constraints/py311.txt
    python -m pip install "elfen[all]" -c py311.txt

Replace ``py311.txt`` with the file matching your Python version. The
constraints are generated from the same extras and are checked in CI, so each
file is known to resolve for its Python version.

The package metadata also raises the lower bounds for ``numpy``, ``scipy``,
``spacy``, ``spacy-transformers``, and ``pyarrow`` on Python 3.13 and 3.14,
where the oldest releases do not provide wheels. The constraint files reflect
the full tested resolution for each Python version.

Additional resources and models
-----------------------------------

To use the package, you will need to install additional resources.

Backbone models
~~~~~~~~~~~~~~~~
 
 Since the NLP backbones are built on top of `spaCy`_ and `stanza`_, you will need to install the respective models for the languages you want to use. You can find the installation instructions for `spacy here <https://spacy.io/usage/models>`_ and for `stanza here <https://stanfordnlp.github.io/stanza/models.html>`_.
 
 .. _spaCy: https://spacy.io
 .. _stanza: https://stanfordnlp.github.io/stanza/
 
 For the default small English spacy model, you can install it using the following command:
 
 .. code-block:: bash
 
     python -m spacy download en_core_web_sm

Third-party resources
~~~~~~~~~~~~~~~~~~~~~

If you want to use the wordnet-based semantic features, you will need to download the respective open multilingual wordnet database. Consult the `wn package documentation`_ for more information.

.. _wn package documentation: https://wn.readthedocs.io/en/latest/

To install the open multilingual wordnet database, you can use the following command:

.. code-block:: bash

    python -m wn download omw:1.4

Note that for some languages, you will need to install another wordnet collection. For example, for German, you can use the following command:

.. code-block:: bash

    python -m wn download odenet:1.4

For more information on the available wordnet collections, consult the `wn package documentation`_.

The NRC emotion and sentiment lexicons need to be downloaded manually due to licensing restrictions. Without these lexicons, only a subset of features will be available.
Please see  this guide to download and install them: https://github.com/mmmaurer/elfen/blob/main/download_nrc.md

Default norms and lexicons
~~~~~~~~~~~~~~~~~~~~~~~~~~

The package uses some established norms and lexicons for some features (psycholinguistic norms, etc.). These will be downloaded automatically when you first use the respective features via the ``extractor`` functionality [#f1]_ . Please note that the usage of these norms and lexicons is subject to their respective licenses. 

.. important::

    We only provide download functionality, and the user is responsible for complying with the respective licenses.

.. [#f1] For more information on the extractor functionality, see the :ref:`elfen.extractor` documentation or the :ref:`quickstart` and  :ref:`tutorials` sections.

NRC emotion and sentiment lexicons
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
The NRC emotion and sentiment lexicons need to be downloaded manually due to licensing restrictions. Without these lexicons, only a subset of features will be available.
Please see  this guide to download and install them: https://github.com/mmmaurer/elfen/blob/main/download_nrc.md