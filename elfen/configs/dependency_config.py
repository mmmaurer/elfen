"""Dependency label configurations for the SpaCy backbones.

This module collects the sets of dependency labels that ELFEN uses when
counting per-dependency-type features. SpaCy annotates EN and DE sentences
with the ClearNLP dependency labels, while every other language follows the
Universal Dependencies (UD) tagset.
"""

#: Dependency labels used by Spacy for EN and DE languages.
#:
#: Spacy uses the Universal Dependencies (UD) tagset for dependency parsing,
#: except for EN and DE languages, where it uses the ClearNLP dependency labels.
CLEARNLP_DEPENDENCIES_CONFIG = [
   "acl", "acomp", "advcl", "advmod", "agent", "amod", "appos", "attr", "aux",
    "auxpass", "case", "cc", "ccomp", "compound", "conj", "csubj", "csubjpass",
    "dative", "dep", "det", "dobj", "expl", "intj", "mark", "meta", "neg",
    "nounmod", "npmod", "nsubj", "nsubjpass", "nummod", "oprd", "parataxis",
    "pcomp", "pobj", "poss", "preconj", "predet", "prep", "prt", "punct",
    "quantmod", "relcl", "root", "xcomp"
]

#: Dependency labels from the Universal Dependencies (UD) tagset, used by
#: Spacy for all languages except EN and DE (see ``CLEARNLP_DEPENDENCIES_CONFIG``).
UNIVERSAL_DEPENDENCIES_CONFIG = [
   "nsubj", "obj", "iobj", "csubj", "ccomp", "xcomp", "obl", "vocative",
   "expl", "dislocated", "advcl", "advmod", "discourse", "aux", "cop", "mark",
    "nmod", "appos", "nummod", "acl", "amod", "det", "clf", "case", "conj",
    "cc", "fixed", "flat", "list", "parataxis", "compound", "orphan", "goeswith",
    "reparandum", "punct", "root", "dep"
]