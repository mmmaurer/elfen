"""Tests that optional backbones are not imported eagerly.

The default installation must remain usable without the ``stanza``,
``spacy-transformers`` or ``pyarrow`` extras.  A subprocess is used so
that this test is not affected by imports performed by other tests.
"""

import subprocess
import sys

import polars as pl
import pytest

from elfen.preprocess import preprocess_data


def test_import_elfen_does_not_import_optional_dependencies():
    code = (
        "import sys\n"
        "import elfen\n"
        "assert 'stanza' not in sys.modules, 'stanza was imported eagerly'\n"
        "assert 'spacy_transformers' not in sys.modules, "
        "'spacy_transformers was imported eagerly'\n"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


def test_stanza_backbone_has_actionable_error(monkeypatch):
    # Simulate a core-only installation where stanza is not available.
    monkeypatch.setitem(sys.modules, "stanza", None)

    data = pl.DataFrame({"text": ["This is a test sentence."]})

    with pytest.raises(ImportError, match=r"pip install 'elfen\[stanza\]'"):
        preprocess_data(data, backbone="stanza")
