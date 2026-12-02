"""Universal morphological (UD) feature-value configurations for ELFEN.

Every constant in this module is a list of the valid values for a single
Universal Dependencies (UD) universal morphological feature (see
https://universaldependencies.org/u/feat/index.html). They are gathered into
the :data:`MORPH_CONFIG` dictionary, which maps each universal part-of-speech
(UPOS) tag to the set of morphological features that ELFEN extracts for it.
"""

#: Valid values for the UD ``Gender`` feature.
GENDER = ["Com",
          "Fem",
          "Masc",
          "Neut"]

#: Valid values for the UD ``Animacy`` feature.
ANIMACITY = ["Anim",
             "Hum",
             "Inan",
             "Nhum"]

#: Valid values for the UD ``Tense`` feature.
TENSE = ["Fut",
         "Imp",
         "Past",
         "Pres",
         "Pqp"]

#: Valid values for the UD ``Aspect`` feature.
ASPECT = ["Hab",
                   "Imp",
                   "Iter",
                   "Perf",
                   "Prog",
                   "Prosp"]

#: Valid values for the UD ``Voice`` feature.
VOICE = ["Act",
                  "Antip",
                  "Bfoc",
                  "Cau",
                  "Dir",
                  "Inv",
                  "Lfoc",
                  "Mid",
                  "Pass",
                  "Rcp"]

#: Valid values for the UD ``Polarity`` feature.
POLARITY = ["Neg", "Pos"]

#: Valid values for the UD ``Clusivity`` feature.
CLUSIVITY = ["Ex", "In"]

#: Valid values for the UD ``Number`` feature.
NUMBER = ["Coll",
                   "Count",
                   "Dual",
                   "Grpa",
                   "Grpl",
                   "Inv",
                   "Pauc",
                   "Plur",
                   "Ptan",
                   "Sing",
                   "Tri"]

#: Valid values for the UD ``Case`` feature, covering core, non-core, and
#: local cases.
CASE = [  # Core
                 "Abs",
                 "Acc",
                 "Erg",
                 "Nom",
                 #Non-core
                 "Abe",
                 "Ben",
                 "Cau",
                 "Cmp",
                 "Cns",
                 "Com",
                 "Dat",
                 "Dis",
                 "Equ",
                 "Gen",
                 "Ins",
                 "Par",
                 "Tem",
                 "Tra",
                 "Voc",
                 # Local
                 "Abl",
                 "Add",
                 "Ade",
                 "All",
                 "Del",
                 "Ela",
                 "Ill",
                 "Ine",
                 "Lat",
                 "Loc",
                 "Per",
                 "Sbe",
                 "Sub",
                 "Sup",
                 "Ter",]

#: Valid values for the UD ``Degree`` feature.
DEGREE = ["Abs",
          "Aug",
          "Cmp",
          "Dim",
          "Equ",
          "Pos",
          "Sup"]

#: Valid values for the UD ``PronType`` feature.
PRON_TYPE = ["Art",
                     "Dem",
                     "Emp",
                     "Exc",
                     "Ind",
                     "Int",
                     "Neg",
                     "Prs",
                     "Rcp",
                     "Rel",
                     "Tot"]

#: Valid values for the UD ``DeixisRef`` feature.
DEIXIS_REF = ["0", "1"]

#: Valid values for the UD ``Deixis`` feature.
DEIXIS = ["Abv",
                   "Bel",
                   "Even",
                   "Med",
                   "Nvis",
                   "Prox",
                   "Remt",]

#: Valid values for the UD ``Abbr`` feature.
ABBR = ["Yes"]

#: Valid values for the UD ``Foreign`` feature.
FOREIGN = ["Yes"]

#: Valid values for the UD ``Definite`` feature.
DEFINITIVE = ["Com",
                     "Cons",
                     "Def",
                     "Ind",
                     "Spec"]

#: Valid values for the UD ``Person`` feature.
PERSON = ["0",
                   "1",
                   "2",
                   "3",
                   "4"]

#: Valid values for the UD ``Mood`` feature.
MOOD = ["Adm",
                 "Cnd",
                 "Des",
                 "Imp",
                 "Ind",
                 "Irr",
                 "Jus",
                 "Nec",
                 "Opt",
                 "Pot",
                 "Prp",
                 "Qot",
                 "Sub"]

#: Valid values for the UD ``Polite`` feature.
POLITE = ["Elev",
                   "Form",
                   "Humb",
                   "Infm"]

#: Valid values for the UD ``Evident`` feature.
EVIDENT = ["Fh", "Nfh"]

#: Mapping of universal part-of-speech (UPOS) tags to the UD morphological
#: features that ELFEN extracts for each of them, built from the feature-value
#: constants defined above.
MORPH_CONFIG = {
    # full UD universal features, 
    # check https://universaldependencies.org/u/feat/index.html
    # You may want to use a subset of these features
    # for your specific research question, dataset and language
    "VERB": {
        "VerbForm": ["Conf",
                     "Fin",
                     "Gdv",
                     "Ger",
                     "Inf",
                     "Part",
                     "Sup",
                     "Vnoun"],
        "Mood": MOOD,
        "Tense": TENSE,
        "Aspect": ASPECT,
        "Voice": VOICE,
        "Evident": EVIDENT,
        "Polarity": POLARITY,
        "Person": PERSON,
        "Polite": POLITE, 
        "Clusivity": CLUSIVITY,
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Number": NUMBER,
        "Case": CASE,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "NOUN": {
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        # "NounClass": [], # only applicable to Wolof and Bantu languages;
        # not included here (yet). If you work with these languages, you
        # may want to include this feature.
        "Number": NUMBER,
        "Case": CASE,
        "Definite": DEFINITIVE,
        "Abbr": ABBR,
        "Degree": DEGREE,
        "Tense": TENSE,
        "Aspect": ASPECT,
        "Voice": VOICE,
        "Polarity": POLARITY,
        "Foreign": FOREIGN,
    },
    "PRON": {
        "PronType": PRON_TYPE,
        "Poss": ["Yes"],
        "Reflex": ["Yes"],
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Aspect": ASPECT,
        "Tense": TENSE,
        "Voice": VOICE,
        "Polarity": POLARITY,
        "Number": NUMBER,
        "Case": CASE,
        "Deixis": DEIXIS,
        "DeixisRef": DEIXIS_REF,
        "Person": PERSON,
        "Clusivity": CLUSIVITY,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "ADJ": {
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Number": NUMBER,
        "Case": CASE,
        "Definite": DEFINITIVE,
        "Degree": DEGREE,
        "Ten": TENSE,
        "Aspect": ASPECT,
        "Voice": VOICE,
        "Polarity": POLARITY,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "DET": {
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Number": NUMBER,
        "Case": CASE,
        "Definite": DEFINITIVE,
        "Deixis": DEIXIS,
        "DeixisRef": DEIXIS_REF,
        "Person": PERSON,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "NUM": {
        "NumType": ["Card",
                    "Dist",
                    "Frac",
                    "Mult",
                    "Ord",
                    "Range",
                    "Sets",],
        "NumForm": ["Digit",
                    "Combi",
                    "Word",
                    "Roman"],
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Number": NUMBER,
        "Case": CASE,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "ADV": {
        "Polarity": POLARITY,
        "Degree": DEGREE,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
        "Deixis": DEIXIS,
        "DeixisRef": DEIXIS_REF,
        "Tense": TENSE,
        "Aspect": ASPECT,
        "Voice": VOICE,
    },
    "PROPN": {
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Number": NUMBER,
        "Case": CASE,
        "Definite": DEFINITIVE,
        "Degree": DEGREE,
        "Tense": TENSE,
        "Aspect": ASPECT,
        "Voice": VOICE,
        "Polarity": POLARITY,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "AUX": {
        "VerbForm": ["Fin",
                     "Inf",
                     "Part"],
        "Tense": TENSE,
        "Aspect": ASPECT,
        "Voice": VOICE,
        "Evident": EVIDENT,
        "Polarity": POLARITY,
        "Person": PERSON,
        "Clusivity": CLUSIVITY,
        "Mood": MOOD,
        "Polite": POLITE,
        "Gender": GENDER,
        "Animacy": ANIMACITY,
        "Number": NUMBER,
        "Case": CASE,
        "Abbr": ABBR,
        "Foreign": FOREIGN,
    },
    "PUNCT": {
        "PunctType": ["Brck",
                      "Comm",
                      "Dash",
                      "Excl",
                      "Peri",
                      "Qest",
                      "Quot",
                      "Semi",
                      "Symb",],
        "PunctSide": ["Fin",
                      "Ini"],
    },
    "CONJ": {
        "ConjType": ["Cmp",
                     "Oper"],
    },
    "CCONJ": {
        "ConjType": ["Cmp",
                     "Oper"],
    },
    "SCONJ": {
        "ConjType": ["Cmp",
                     "Oper"],
    },
    "ADP": {
        "AdpType": ["Prep",
                    "Post",
                    "Circ",
                    "Voc"],
    }
}