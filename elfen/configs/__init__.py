"""Default configuration objects for ELFEN's feature extraction.

This package collects the default configurations that are used by
:class:`~elfen.extractor.Extractor` and the morphological features:

- :mod:`elfen.configs.dependency_config`
    Dependency-label sets used when counting dependency-type features.
- :mod:`elfen.configs.extractor_config`
    The canonical ``CONFIG_ALL`` configuration selecting the SpaCy backbone and
    the full set of extractable features.
- :mod:`elfen.configs.morphological_config`
    Universal morphological feature-value sets and the ``MORPH_CONFIG`` mapping.
"""
