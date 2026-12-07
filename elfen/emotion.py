"""
This module contains functions to calculate the VAD dimensions, Plutchik
emotions, the sentiment and emotion intensity of text data.

If you are using this functionality, please cite the original authors of
the resources.

The lexicons used in this module are:

- NRC VAD Lexicon:
    Mohammad, S. M., & Turney, P. D. (2013).
    Crowdsourcing a Word-Emotion Association Lexicon.
    Computational Intelligence, 29(3), 436-465.
- NRC Emotion Intensity Lexicon:
    Mohammad, S. M. (2018).
    Obtaining reliable human ratings of valence, arousal, and dominance
    for 20,000 English words.
    In Proceedings of the 56th Annual Meeting of the Association for
    Computational Linguistics (Volume 1: Long Papers) (pp. 174-184).
- NRC Sentiment Lexicon:
    Mohammad, S.M. (2018).
    Word Affect Intensities.
    In Proceedings of the 11th Edition of the Language Resources and 
    Evaluation Conference (LREC-2018), May 2018, Miyazaki, Japan.

The VAD lexicon contains three dimensions: Valence, Arousal, and Dominance.

The emotion intensity lexicon contains the intensity of eight Plutchik
emotions: Anger, Anticipation, Disgust, Fear, Joy, Sadness, Surprise,
and Trust.

The sentiment lexicon contains the sentiment of words: Positive and
Negative.

The following functions are implemented in this module:

- VAD Dimensions:

    - load_vad_lexicon: 
        Loads the VAD lexicon as a polars DataFrame.
    - get_avg_valence:
        Calculates the average valence of the text.
    - get_avg_arousal:
        Calculates the average arousal of the text.
    - get_avg_dominance:
        Calculates the average dominance of the text.
    - get_n_low_valence
        Calculates the number of words with valence lower than the
        threshold.
    - get_n_high_valence:
        Calculates the number of words with valence higher than the
        threshold.
    - get_n_low_arousal:
        Calculates the number of words with arousal lower than the
        threshold.
    - get_n_high_arousal:
        Calculates the number of words with arousal higher than the
        threshold.
    - get_n_low_dominance:
        Calculates the number of words with dominance lower than the
        threshold.
    - get_n_high_dominance:
        Calculates the number of words with dominance higher than the
        threshold.
    - get_max_valence:
        Calculates the maximum valence of the text.
    - get_min_valence:
        Calculates the minimum valence of the text.
    - get_sd_valence:
        Calculates the standard deviation of valence of the text.
    - get_max_arousal:
        Calculates the maximum arousal of the text.
    - get_min_arousal:
        Calculates the minimum arousal of the text.
    - get_sd_arousal:
        Calculates the standard deviation of arousal of the text.
    - get_max_dominance:
        Calculates the maximum dominance of the text.
    - get_min_dominance:
        Calculates the minimum dominance of the text.
    - get_sd_dominance:
        Calculates the standard deviation of dominance of the text.

- Emotion Intensity:

    - load_intensity_lexicon:
        Loads the emotion intensity lexicon as a polars DataFrame.
    - get_avg_emotion_intensity:
        Calculates the average emotion intensity of the text.
    - get_n_low_intensity:
        Calculates the number of words with emotion intensity lower than
        the threshold.
    - get_n_high_intensity:
        Calculates the number of words with emotion intensity higher than
        the threshold.
    - get_max_emotion_intensity:
        Calculates the maximum emotion intensity of the text.
    - get_min_emotion_intensity:
        Calculates the minimum emotion intensity of the text.
    - get_sd_emotion_intensity:
        Calculates the standard deviation of emotion intensity of the text.
    
- Sentiment Analysis:

    - load_sentiment_nrc_lexicon:
        Loads the sentiment NRC lexicon as a polars DataFrame.
    - get_n_positive_sentiment:
        Calculates the number of words with positive sentiment.
    - get_n_negative_sentiment:
        Calculates the number of words with negative sentiment.
"""
import warnings

import polars as pl

from .generic import (
    get_avg,
    get_max,
    get_min,
    get_n_high,
    get_n_low,
    get_rating_per_word,
    get_sd,
)
from .preprocess import (
    get_lemmas,
)
from .resource_utils.langs import (
    LANGUAGES_NRC,
)
from .resource_utils.resource_map import (
    RESOURCE_MAP,
)
from .schemas import (
    INTENSITY_SCHEMA,
    INTENSITY_SCHEMA_MULTILINGUAL,
    SENTIMENT_NRC_SCHEMA,
    SENTIMENT_NRC_SCHEMA_MULTILINGUAL,
    VAD_SCHEMA_NRC,
    VAD_SCHEMA_NRC_MULTILINGUAL,
)
from .surface import (
    get_num_tokens,
)

EMOTIONS = [
    "anger",
    "anticipation",
    "disgust",
    "fear",
    "joy",
    "sadness",
    "surprise",
    "trust"
]

VAD_NRC_PATH = RESOURCE_MAP["vad_nrc"]["filepath"]
INTENSITY_PATH = RESOURCE_MAP["intensity_nrc"]["filepath"]
SENTIWORDNET_PATH = RESOURCE_MAP["sentiwordnet"]["filepath"]
SENTIMENT_NRC_PATH = RESOURCE_MAP["sentiment_nrc"]["filepath"]

# --------------------------------------------------------------------- #
#                           VAD dimensions                              #
# --------------------------------------------------------------------- #

def load_vad_lexicon(path: str = VAD_NRC_PATH,
                     language: str = "en",
                     has_header: bool = True,
                     separator: str = "\t",
                     **kwargs: dict[str, str],
                     ) -> pl.DataFrame:
    """
    Loads the VAD lexicon as a polars DataFrame.

    Args:
        path (str): The path to the VAD lexicon.
        schema (dict): The schema for the VAD lexicon.
        has_header (bool): Whether the lexicon has a header.
        separator (str): The separator used in the lexicon.

    Returns:
        vad_lexicon (pl.DataFrame):
            The VAD lexicon as a polars DataFrame.
    """
    if language != "en":
        schema = VAD_SCHEMA_NRC_MULTILINGUAL
    else:
        schema = VAD_SCHEMA_NRC

    vad_lexicon = pl.read_csv(path,
                              has_header=has_header,
                              schema=schema,
                              separator=separator)
    if "V.Mean" in vad_lexicon.columns: # rename columns for consistency
        vad_lexicon = vad_lexicon.rename(
            {"V.Mean": "valence",
             "A.Mean": "arousal",
             "D.Mean": "dominance"}
        )
    elif "Valence" in vad_lexicon.columns:
        vad_lexicon = vad_lexicon.rename(
            {"Valence": "valence",
             "Arousal": "arousal",
             "Dominance": "dominance"}
        )
    return vad_lexicon

def get_valence(data: pl.DataFrame,
                lexicon: pl.DataFrame,
                backbone: str = "spacy",
                language: str = "en",
                **kwargs: dict[str, str],
                ) -> pl.DataFrame:
    """
    Calculates the valence of the text. Only takes into account
    words in the text that are present in the VAD lexicon.

    The valence of the text is calculated as the mean of the valence
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str): The language of the text.

    Returns:
        data (pl.DataFrame):
            The input data with the valence columns,
            named "valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    data = get_rating_per_word(data=data,
                               lexicon=lexicon,
                               lexicon_word_col=word_column,
                               lexicon_rating_col="valence",
                               new_col_name="valence",
                               backbone=backbone,
                               **kwargs
                               )

    return data

def get_arousal(data: pl.DataFrame,
                lexicon: pl.DataFrame,
                backbone: str = "spacy",
                language: str = "en",
                **kwargs: dict[str, str],
                ) -> pl.DataFrame:
    """
    Calculates the arousal of the text. Only takes into account
    words in the text that are present in the VAD lexicon.

    The arousal of the text is calculated as the mean of the arousal
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str): The language of the text.

    Returns:
        data (pl.DataFrame):
            The input data with the arousal columns,
            named "arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    data = get_rating_per_word(data=data,
                               lexicon=lexicon,
                               lexicon_word_col=word_column,
                               lexicon_rating_col="arousal",
                               new_col_name="arousal",
                               backbone=backbone,
                               **kwargs
                               )

    return data

def get_dominance(data: pl.DataFrame,
                  lexicon: pl.DataFrame,
                  backbone: str = "spacy",
                  language: str = "en",
                  **kwargs: dict[str, str],
                  ) -> pl.DataFrame:
    """
    Calculates the dominance of the text. Only takes into account
    words in the text that are present in the VAD lexicon.

    The dominance of the text is calculated as the mean of the dominance
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str): The language of the text.

    Returns:
        data (pl.DataFrame):
            The input data with the dominance columns,
            named "dominance".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    data = get_rating_per_word(data=data,
                               lexicon=lexicon,
                               lexicon_word_col=word_column,
                               lexicon_rating_col="dominance",
                               new_col_name="dominance",
                               backbone=backbone,
                               **kwargs
                               )

    return data

def get_avg_valence(data: pl.DataFrame,
                    lexicon: pl.DataFrame,
                    backbone: str = "spacy",
                    language: str = "en",
                    **kwargs: dict[str, str],
                    ) -> pl.DataFrame:
    """
    Calculates the average valence of the text. Only takes into account
    words in the text that are present in the VAD lexicon.

    The valence of the text is calculated as the mean of the valence
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.

    Returns:
        data (pl.DataFrame):
            The input data with the average valence columns,
            named "avg_valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_avg(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="valence",
                   new_col_name="avg_valence",
                   backbone=backbone
    )
    
    # raise warning: if no words from the lexicon are found in the text
    if data.filter(pl.col("avg_valence").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The average valence for these texts is set to null."
            "You may want to consider filling nulls with a specific value."
        )
    
    return data

def get_avg_arousal(data: pl.DataFrame,
                    lexicon: pl.DataFrame,
                    backbone: str = "spacy",
                    language: str = "en",
                    **kwargs: dict[str, str],
                    ) -> pl.DataFrame:
    """
    Calculates the average arousal of the text. Only takes into account
    words in the text that are present in the VAD lexicon.
    
    The arousal of the text is calculated as the mean of the arousal
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
    
    Returns:
        data (pl.DataFrame):
            The input data with the average arousal columns,
            named "avg_arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    data = get_avg(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="arousal",
                   new_col_name="avg_arousal",
                   backbone=backbone
    )

    # raise warning: if no words from the lexicon are found in the text
    if data.filter(pl.col("avg_arousal").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The average arousal for these texts is set to null."
            "You may want to consider filling nulls with a specific value."
        )
    
    return data

def get_avg_dominance(data: pl.DataFrame,
                      lexicon: pl.DataFrame,
                      backbone: str = "spacy",
                      language: str = "en",
                      **kwargs: dict[str, str],
                      ) -> pl.DataFrame:
    """
    Calculates the average dominance of the text. Only takes into account
    words in the text that are present in the VAD lexicon.

    The dominance of the text is calculated as the mean of the dominance
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str): The language of the text and lexicon.
                        Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the average dominance columns,
            named "avg_dominance".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_avg(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="dominance",
                   new_col_name="avg_dominance",
                   backbone=backbone
    )

    # raise warning: if no words from the lexicon are found in the text
    if data.filter(pl.col("avg_dominance").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The average dominance for these texts is set to null."
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_n_low_valence(data: pl.DataFrame,
                      lexicon: pl.DataFrame,
                      backbone: str = "spacy",
                      threshold: float = 0.33,
                      nan_value: float = 0.0,
                      language: str = "en",
                      **kwargs: dict[str, str],
                      ) -> pl.DataFrame:
    """
    Calculates the number of words with valence lower than the threshold.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        threshold (float): The threshold for low valence.
                            Defaults to 0.33.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the low valence count column,
            named "n_low_valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    data = get_n_low(data=data,
                     lexicon=lexicon,
                     lexicon_word_col=word_column,
                     lexicon_rating_col="valence",
                     threshold=threshold,
                     new_col_name="n_low_valence",
                     backbone=backbone,
                     **kwargs
    )
    
    return data

def get_n_high_valence(data: pl.DataFrame,
                       lexicon: pl.DataFrame,
                       backbone: str = "spacy",
                       threshold: float = 0.66,
                       nan_value: float = 0.0,
                       language: str = "en",
                       **kwargs: dict[str, str],
                       ) -> pl.DataFrame:
    """
    Calculates the number of words with valence higher than the threshold.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        threshold (float): The threshold for high valence.
                         Defaults to 0.66.
        nan_value (float): The value to use for NaNs.
                         Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the high valence count column,
            named "n_high_valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_n_high(data=data,
                      lexicon=lexicon,
                      lexicon_word_col=word_column,
                      lexicon_rating_col="valence",
                      threshold=threshold,
                      new_col_name="n_high_valence",
                      backbone=backbone,
                      **kwargs
    )
    
    return data

def get_n_low_arousal(data: pl.DataFrame,
                      lexicon: pl.DataFrame,
                      backbone: str = "spacy",
                      threshold: float = 0.33,
                      nan_value: float = 0.0,
                      language: str = "en",
                      **kwargs: dict[str, str],
                      ) -> pl.DataFrame:
    """
    Calculates the number of words with arousal lower than the threshold.

    Args:
        data (pl.DataFrame): 
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        threshold (float): The threshold for low arousal.
                         Defaults to 0.33.
        nan_value (float): The value to use for NaNs.
                         Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the low arousal count column, named
            "n_low_arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    data = get_n_low(data=data,
                     lexicon=lexicon,
                     lexicon_word_col=word_column,
                     lexicon_rating_col="arousal",
                     threshold=threshold,
                     new_col_name="n_low_arousal",
                     backbone=backbone,
                     **kwargs
    )
    
    return data

def get_n_high_arousal(data: pl.DataFrame,
                       lexicon: pl.DataFrame,
                       backbone: str = "spacy",
                       threshold: float = 0.66,
                       nan_value: float = 0.0,
                       language: str = "en",
                       **kwargs: dict[str, str],
                       ) -> pl.DataFrame:
    """
    Calculates the number of words with arousal higher than the threshold.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        threshold (float): The threshold for high arousal.
                         Defaults to 0.66.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the high arousal count column. The
            column name is "n_high_arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_n_high(data=data,
                      lexicon=lexicon,
                      lexicon_word_col=word_column,
                      lexicon_rating_col="arousal",
                      threshold=threshold,
                      new_col_name="n_high_arousal",
                      backbone=backbone,
                      **kwargs
    )
    
    return data

def get_n_low_dominance(data: pl.DataFrame,
                        lexicon: pl.DataFrame,
                        backbone: str = "spacy",
                        threshold: float = 0.33,
                        nan_value: float = 0.0,
                        language: str = "en",
                        **kwargs: dict[str, str],
                        ) -> pl.DataFrame:
    """
    Calculates the number of words with dominance lower than the threshold.

    Args:
        data (pl.DataFrame): 
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        threshold (float): The threshold for low dominance.
                         Defaults to 0.33.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the low dominance count column. The
            column name is "n_low_dominance".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_n_low(data=data,
                     lexicon=lexicon,
                     lexicon_word_col=word_column,
                     lexicon_rating_col="dominance",
                     threshold=threshold,
                     new_col_name="n_low_dominance",
                     backbone=backbone,
                     **kwargs
    )
    
    return data

def get_n_high_dominance(data: pl.DataFrame,
                         lexicon: pl.DataFrame,
                         backbone: str = "spacy",
                         threshold: float = 0.66,
                         nan_value: float = 0.0,
                         language: str = "en",
                         **kwargs: dict[str, str],
                         ) -> pl.DataFrame:
    """
    Calculates the number of words with dominance higher than the
    threshold.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        threshold (float): The threshold for high dominance.
                            Defaults to 0.66.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the high dominance count column. The
            column name is "n_high_dominance".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)
    
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_n_high(data=data,
                      lexicon=lexicon,
                      lexicon_word_col=word_column,
                      lexicon_rating_col="dominance",
                      threshold=threshold,
                      new_col_name="n_high_dominance",
                      backbone=backbone,
                      **kwargs
    )
    
    return data

def get_max_valence(data: pl.DataFrame,
                    lexicon: pl.DataFrame,
                    backbone: str = "spacy",
                    language: str = "en",
                    **kwargs: dict[str, str],
                    ) -> pl.DataFrame:
    """
    Calculates the maximum valence of the text. Only takes into account
    words in the text that are present in the VAD lexicon.

    The valence of the text is calculated as the maximum of the valence
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".
    
    Returns:
        data (pl.DataFrame):
            The input data with the maximum valence columns,
            named "max_valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_max(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="valence",
                   new_col_name="max_valence",
                   backbone=backbone,
                   **kwargs
    )

    if data.filter(pl.col("max_valence").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The maximum valence for these texts is set to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_min_valence(data: pl.DataFrame,
                    lexicon: pl.DataFrame,
                    backbone: str = "spacy",
                    language: str = "en",
                    **kwargs: dict[str, str],
                    ) -> pl.DataFrame:
    """
    Calculates the minimum valence of the text. Only takes into account
    words in the text that are present in the VAD lexicon.
    The valence of the text is calculated as the minimum of the valence
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
        The language of the text and lexicon.
            Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the minimum valence columns,
            named "min_valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_min(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="valence",
                   new_col_name="min_valence",
                   backbone=backbone,
                   **kwargs
    )

    if data.filter(pl.col("min_valence").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The minimum valence for these texts is set to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_sd_valence(data: pl.DataFrame,
                   lexicon: pl.DataFrame,
                   backbone: str = "spacy",
                   language: str = "en",
                   **kwargs: dict[str, str],
                   ) -> pl.DataFrame:
    """
    Calculates the standard deviation of valence of the text. Only takes
    into account words in the text that are present in the VAD lexicon.
    The valence of the text is calculated as the standard deviation of
    the valence values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".
    
    Returns:
        data (pl.DataFrame):
            The input data with the standard deviation of valence columns,
            named "sd_valence".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_sd(data=data,
                  lexicon=lexicon,
                  lexicon_word_col=word_column,
                  lexicon_rating_col="valence",
                  new_col_name="sd_valence",
                  backbone=backbone,
                  **kwargs
    )

    if data.filter(pl.col("sd_valence").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The standard deviation of valence for these texts is set "
            "to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_max_arousal(data: pl.DataFrame,
                    lexicon: pl.DataFrame,
                    backbone: str = "spacy",
                    language: str = "en",
                    **kwargs: dict[str, str],
                    ) -> pl.DataFrame:
    """
    Calculates the maximum arousal of the text. Only takes into account
    words in the text that are present in the VAD lexicon.
    The arousal of the text is calculated as the maximum of the arousal
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".
    
    Returns:
        data (pl.DataFrame):
            The input data with the maximum arousal columns,
            named "max_arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_max(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="arousal",
                   new_col_name="max_arousal",
                   backbone=backbone,
                   **kwargs
    )

    if data.filter(pl.col("max_arousal").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The maximum arousal for these texts is set to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_min_arousal(data: pl.DataFrame,
                    lexicon: pl.DataFrame,
                    backbone: str = "spacy",
                    language: str = "en",
                    **kwargs: dict[str, str],
                    ) -> pl.DataFrame:
    """
    Calculates the minimum arousal of the text. Only takes into account
    words in the text that are present in the VAD lexicon.
    The arousal of the text is calculated as the minimum of the arousal
    values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the minimum arousal columns,
            named "min_arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    data = get_min(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="arousal",
                   new_col_name="min_arousal",
                   backbone=backbone,
                   **kwargs
    )

    if data.filter(pl.col("min_arousal").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The minimum arousal for these texts is set to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_sd_arousal(data: pl.DataFrame,
                   lexicon: pl.DataFrame,
                   backbone: str = "spacy",
                   language: str = "en",
                   **kwargs: dict[str, str],
                   ) -> pl.DataFrame:
    """
    Calculates the standard deviation of arousal of the text. Only takes
    into account words in the text that are present in the VAD lexicon.
    The arousal of the text is calculated as the standard deviation of
    the arousal values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the standard deviation of arousal columns,
            named "sd_arousal".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_sd(data=data,
                  lexicon=lexicon,
                  lexicon_word_col=word_column,
                  lexicon_rating_col="arousal",
                  new_col_name="sd_arousal",
                  backbone=backbone,
                  **kwargs
    )

    if data.filter(pl.col("sd_arousal").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The standard deviation of arousal for these texts is set "
            "to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_max_dominance(data: pl.DataFrame,
                      lexicon: pl.DataFrame,
                      backbone: str = "spacy",
                      language: str = "en",
                      **kwargs: dict[str, str],
                      ) -> pl.DataFrame:
    """
    Calculates the maximum dominance of the text. Only takes into account
    words in the text that are present in the VAD lexicon.
    The dominance of the text is calculated as the maximum of the
    dominance values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the maximum dominance columns,
            named "max_dominance".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    data = get_max(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="dominance",
                   new_col_name="max_dominance",
                   backbone=backbone,
                   **kwargs
    )

    if data.filter(pl.col("max_dominance").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The maximum dominance for these texts is set to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_min_dominance(data: pl.DataFrame,
                      lexicon: pl.DataFrame,
                      backbone: str = "spacy",
                      language: str = "en",
                      **kwargs: dict[str, str],
                      ) -> pl.DataFrame:
    """
    Calculates the minimum dominance of the text. Only takes into account
    words in the text that are present in the VAD lexicon.
    The dominance of the text is calculated as the minimum of the
    dominance values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".
    
    Returns:
        data (pl.DataFrame):
            The input data with the minimum dominance columns,
            named "min_dominance".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    data = get_min(data=data,
                   lexicon=lexicon,
                   lexicon_word_col=word_column,
                   lexicon_rating_col="dominance",
                   new_col_name="min_dominance",
                   backbone=backbone,
                   **kwargs
    )

    if data.filter(pl.col("min_dominance").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The minimum dominance for these texts is set to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

def get_sd_dominance(data: pl.DataFrame,
                     lexicon: pl.DataFrame,
                     backbone: str = "spacy",
                     language: str = "en",
                     **kwargs: dict[str, str],
                     ) -> pl.DataFrame:
    """
    Calculates the standard deviation of dominance of the text. Only takes
    into account words in the text that are present in the VAD lexicon.
    The dominance of the text is calculated as the standard deviation of
    the dominance values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The VAD lexicon.
        backbone (str): The NLP backbone to use.
        language (str):
            The language of the text and lexicon.
            Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the standard deviation of dominance columns,
            named "sd_dominance".
    """
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    data = get_sd(data=data,
                  lexicon=lexicon,
                  lexicon_word_col=word_column,
                  lexicon_rating_col="dominance",
                  new_col_name="sd_dominance",
                  backbone=backbone,
                  **kwargs
    )

    if data.filter(pl.col("sd_dominance").is_null()).shape[0] > 0:
        warnings.warn(
            "Some texts do not contain any words from the VAD lexicon. "
            "The standard deviation of dominance for these texts is set "
            "to None/null. "
            "You may want to consider filling nulls with a specific value."
        )

    return data

# --------------------------------------------------------------------- #
#                           EMOTION INTENSITY                           #
# --------------------------------------------------------------------- #

def load_intensity_lexicon(path: str = INTENSITY_PATH,
                           language: str = "en",
                           has_header: bool = True,
                           separator: str = "\t",
                           **kwargs: dict[str, str],
                           ) -> pl.DataFrame:
    """
    Loads the intensity lexicon as a polars DataFrame.

    Args:
        path (str): The path to the intensity lexicon.
        schema (dict): The schema for the intensity lexicon.
        has_header (bool): Whether the lexicon has a header.

    Returns:
        intensity_lexicon (pl.DataFrame):
            The intensity lexicon as a polars DataFrame.
    """
    if language != "en":
        schema = INTENSITY_SCHEMA_MULTILINGUAL
    else:
        schema = INTENSITY_SCHEMA

    intensity_lexicon = pl.read_csv(path,
                                    has_header=has_header,
                                    schema=schema,
                                    separator=separator)
    # rename columns for consistency
    if "Emotion-Intensity-Score" in intensity_lexicon.columns:
        intensity_lexicon = intensity_lexicon.rename(
            {"Emotion-Intensity-Score": "emotion_intensity",
             "Emotion": "emotion"}
        )
    return intensity_lexicon

def filter_intensity_lexicon(lexicon: pl.DataFrame,
                             words: list,
                             emotion: str,
                             word_column: str = "word",
                             **kwargs: dict[str, str],
                             ) -> pl.DataFrame:
    """
    Filters the intensity lexicon for the given words and emotions.

    Args:
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        words (list): The list of words to filter.
        emotion (str): The emotion to filter for.

    Returns:
        filtered_intensity_lexicon (pl.DataFrame):
            The filtered emotion intensity lexicon.
    """
    filtered_intensity_lexicon = lexicon.filter(
        (pl.col(word_column).is_in(words)) &
        (pl.col("emotion") == emotion)
    )
    
    return filtered_intensity_lexicon

def get_emotion_intensity(data: pl.DataFrame,
                          lexicon: pl.DataFrame,
                          backbone: str = "spacy",
                          emotions: list = EMOTIONS,
                          language: str = "en",
                          **kwargs: dict[str, str],
                          ) -> pl.DataFrame:
    """
    Calculates the emotion intensity of each word in the text. Only takes
    into account words in the text that are present in the emotion intensity lexicon.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.
                       Defaults to the Plutchik emotions.
        language (str): The language of the text. Defaults to "en".

    Returns:
        data (pl.DataFrame):
            The input data with the emotion intensity columns.
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)

    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    for emotion in emotions:
        filtered_lexicon = lexicon.filter(pl.col("emotion") == emotion)

        data = get_rating_per_word(data=data,
                                   lexicon=filtered_lexicon,
                                   lexicon_word_col=word_column,
                                   lexicon_rating_col="emotion_intensity",
                                   new_col_name=f"intensity_{emotion}",
                                   backbone=backbone,
                                   **kwargs
                                   )

    return data

def get_avg_emotion_intensity(data: pl.DataFrame,
                              lexicon: pl.DataFrame,
                              backbone: str = "spacy",
                              emotions: list = EMOTIONS,
                              language: str = "en",
                              **kwargs: dict[str, str],
                              ) -> pl.DataFrame:
    """
    Calculates the average emotion intensity of the text. Only takes into
    account words in the text that are present in the emotion intensity
    lexicon.

    The average emotion intensity is calculated as the mean of the emotion
    intensity values of the words in the text.

    NaN/Null values are filled with 0 as the emotion intensity is in the
    range [0,1] and 0 is the neutral value in the NRC emotion intensity
    lexicon.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.
                       Defaults to the Plutchik emotions.

    Returns:
        data (pl.DataFrame):
            The input data with the average emotion intensity columns
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)

    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    # Keeping custom implementation instead of using get_avg to
    # handle multiple emotions
    for emotion in emotions:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_intensity_lexicon(
                    lexicon, x, emotion, word_column=word_column). \
                    select("emotion_intensity"). \
                    mean().item(),
                return_dtype=pl.Float64
            ).alias(f"avg_intensity_{emotion}")
        )
    
        # raise warning: if no words from the lexicon are found in the text
        if data.filter(
            pl.col(f"avg_intensity_{emotion}").is_null()).shape[0] > 0:
            warnings.warn(
                "Some texts do not contain any words from the "
                f"emotion intensity lexicon for the emotion '{emotion}'. "
                "The average intensity for these texts is set to null."
                "You may want to consider filling nulls with a specific "
                "value."
            )

    return data

def get_n_low_intensity(data: pl.DataFrame,
                        lexicon: pl.DataFrame,
                        backbone: str = "spacy",
                        emotions: list = EMOTIONS,
                        threshold: float = 0.33,
                        nan_value: float = 0.0,
                        language: str = "en",
                        **kwargs: dict[str, str],
                        ) -> pl.DataFrame:
    """
    Calculates the number of words with emotion intensity lower than the
    threshold.

    Args:
        data (pl.DataFrame): The preprocessed input data. Contains the
                           "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.
        threshold (float): The threshold for low intensity.
                         Defaults to 0.33.
        nan_value (float): The value to use for NaNs.
                         Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the low intensity count column for each
            emotion. The column names are in the format
            "n_low_intensity_{emotion}".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)
        
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    # Keeping custom implementation instead of using get_n_low_intensity
    # to handle multiple emotions
    for emotion in emotions:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_intensity_lexicon(
                    lexicon, x, emotion, word_column=word_column). \
                    select("emotion_intensity").filter(
                        pl.col("emotion_intensity") < threshold).shape[0],
                return_dtype=pl.UInt32
            ).fill_null(nan_value).fill_nan(nan_value). \
                alias(f"n_low_intensity_{emotion}")
        )

    return data

def get_n_high_intensity(data: pl.DataFrame,
                         lexicon: pl.DataFrame,
                         backbone: str = "spacy",
                         emotions: list = EMOTIONS,
                         threshold: float = 0.66,
                         nan_value: float = 0.0,
                         language: str = "en",
                         **kwargs: dict[str, str],
                         ) -> pl.DataFrame:
    """
    Calculates the number of words with emotion intensity higher than the
    threshold.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.
        threshold (float): The threshold for high intensity.
                            Defaults to 0.66.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the high intensity count column for each
            emotion. The column names are in the format
            "n_high_intensity_{emotion}".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)
    
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    # Keeping custom implementation instead of using get_n_high_intensity
    # to handle multiple emotions
    for emotion in emotions:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_intensity_lexicon(
                    lexicon, x, emotion, word_column=word_column). \
                    select("emotion_intensity").filter(
                        pl.col("emotion_intensity") > threshold).shape[0],
                return_dtype=pl.UInt32
            ).fill_nan(nan_value).fill_null(nan_value). \
                alias(f"n_high_intensity_{emotion}")
        )

    return data

def get_max_emotion_intensity(data: pl.DataFrame,
                              lexicon: pl.DataFrame,
                              backbone: str = "spacy",
                              emotions: list = EMOTIONS,
                              language: str = "en",
                              **kwargs: dict[str, str],
                              ) -> pl.DataFrame:
    """
    Calculates the maximum emotion intensity of the text. Only takes into
    account words in the text that are present in the emotion intensity
    lexicon.
    The emotion intensity of the text is calculated as the maximum of the
    emotion intensity values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.

    Returns:
        data (pl.DataFrame):
            The input data with the maximum emotion intensity columns for
            each emotion. The column names are in the format
            "max_intensity_{emotion}".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)

    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    # Keeping custom implementation instead of using get_max to
    # handle multiple emotions
    for emotion in emotions:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_intensity_lexicon(
                    lexicon, x, emotion, word_column=word_column). \
                    select("emotion_intensity"). \
                    max().item(),
                return_dtype=pl.Float64
            ).alias(f"max_intensity_{emotion}")
        )

        if data.filter(pl.col(f"max_intensity_{emotion}").is_null()).shape[0] > 0:
            warnings.warn(
                "Some texts do not contain any words from the "
                f"emotion intensity lexicon for the emotion '{emotion}'. "
                "The maximum intensity for these texts is set to None/null. "
                "You may want to consider filling nulls with a specific "
                "value."
            )

    return data

def get_min_emotion_intensity(data: pl.DataFrame,
                              lexicon: pl.DataFrame,
                              backbone: str = "spacy",
                              emotions: list = EMOTIONS,
                              language: str = "en",
                              **kwargs: dict[str, str],
                              ) -> pl.DataFrame:
    """
    Calculates the minimum emotion intensity of the text. Only takes into
    account words in the text that are present in the emotion intensity
    lexicon.
    The emotion intensity of the text is calculated as the minimum of the
    emotion intensity values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.

    Returns:
        data (pl.DataFrame):
            The input data with the minimum emotion intensity columns for
            each emotion. The column names are in the format
            "min_intensity_{emotion}".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)

    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    # Keeping custom implementation instead of using get_min to
    # handle multiple emotions
    for emotion in emotions:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_intensity_lexicon(
                    lexicon, x, emotion, word_column=word_column). \
                    select("emotion_intensity"). \
                    min().item(),
                return_dtype=pl.Float64
            ).alias(f"min_intensity_{emotion}")
        )

        if data.filter(pl.col(f"min_intensity_{emotion}").is_null()).shape[0] > 0:
            warnings.warn(
                "Some texts do not contain any words from the "
                f"emotion intensity lexicon for the emotion '{emotion}'. "
                "The minimum intensity for these texts is set to None/null. "
                "You may want to consider filling nulls with a specific "
                "value."
            )

    return data

def get_sd_emotion_intensity(data: pl.DataFrame,
                             lexicon: pl.DataFrame,
                             backbone: str = "spacy",
                             emotions: list = EMOTIONS,
                             language: str = "en",
                             **kwargs: dict[str, str],
                             ) -> pl.DataFrame:
    """
    Calculates the standard deviation of emotion intensity of the text. Only
    takes into account words in the text that are present in the emotion
    intensity lexicon.
    The emotion intensity of the text is calculated as the standard
    deviation of the emotion intensity values of the words in the text.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the "nlp" column
            produced by the NLP backbone.
        lexicon (pl.DataFrame): The emotion intensity lexicon.
        backbone (str): The NLP backbone to use.
        emotions (list): The list of emotions to consider.

    Returns:
        data (pl.DataFrame):
            The input data with the standard deviation of emotion intensity
            columns for each emotion. The column names are in the format
            "sd_intensity_{emotion}".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)

    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"

    # Keeping custom implementation instead of using get_sd to
    # handle multiple emotions
    for emotion in emotions:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_intensity_lexicon(
                    lexicon, x, emotion, word_column=word_column). \
                    select("emotion_intensity"). \
                    std().item(),
                return_dtype=pl.Float64
            ).alias(f"sd_intensity_{emotion}")
        )

        if data.filter(pl.col(f"sd_intensity_{emotion}").is_null()).shape[0] > 0:
            warnings.warn(
                "Some texts do not contain any words from the "
                f"emotion intensity lexicon for the emotion '{emotion}'. "
                "The standard deviation of intensity for these texts is set "
                "to None/null. "
                "You may want to consider filling nulls with a specific "
                "value."
            )

    return data

# --------------------------------------------------------------------- #
#                           SENTIMENT ANALYSIS                          #
# --------------------------------------------------------------------- #

# ------------------------ Sentiment Lexicons ------------------------- #

def load_sentiment_nrc_lexicon(path: str = SENTIMENT_NRC_PATH,
                               language: str = "en",
                               has_header: bool = True,
                               separator: str = "\t",
                               **kwargs: dict[str, str],
                               ) -> pl.DataFrame:
    """
    Loads the sentiment NRC lexicon as a polars DataFrame.

    Args:
        path (str): The path to the sentiment NRC lexicon.
        schema (dict): The schema for the sentiment NRC lexicon.
        has_header (bool): Whether the lexicon has a header.
        separator (str): The separator used in the lexicon.

    Returns:
        sentiment_nrc (pl.DataFrame):
            The sentiment NRC lexicon as a polars DataFrame.
    """
    if language != "en":
        schema = SENTIMENT_NRC_SCHEMA_MULTILINGUAL
    else:
        schema = SENTIMENT_NRC_SCHEMA
    
    sentiment_nrc = pl.read_csv(path,
                               has_header=has_header,
                               schema=schema,
                               separator=separator)
    
    return sentiment_nrc

def filter_sentiment_lexicon(lexicon: pl.DataFrame,
                             words: list,
                             sentiment: str,
                             word_column: str = "word",
                             **kwargs: dict[str, str],
                             ) -> pl.DataFrame:
    """
    Filters the sentiment NRC lexicon for the given words and emotions.

    Args:
        lexicon (pl.DataFrame): The sentiment lexicon.
        words (list): The list of words to filter.
        sentiment (str): The sentiment to filter for.

    Returns:
        filtered_sentiment_nrc (pl.DataFrame):
            The filtered sentiment NRC lexicon.
    """
    if "label" in lexicon.columns:
        filtered_sentiment_nrc = lexicon.filter(
            (pl.col("emotion") == sentiment) &
            (pl.col("label") == 1) &
            (pl.col(word_column).is_in(words))
        )
    elif "Afrikaans" in lexicon.columns:
        filtered_sentiment_nrc = lexicon.filter(
            (pl.col(sentiment) == 1) &
            (pl.col(word_column).is_in(words))
        )
    else:  # unknown lexicon schema
        raise ValueError(
            "The sentiment lexicon does not have the expected columns. "
            "Please check the lexicon schema."
            "If you are trying to use a custom lexicon, " 
            "please ensure that it has the following columns: "
            "'word', 'emotion', and 'label'. 'emotion' should contain "
            "the sentiment labels, and 'label' should contain binary "
            "values (0 or 1) indicating whether the word is associated "
            "with positive (1) or negative (0) sentiment."
        )
    
    return filtered_sentiment_nrc

def get_n_positive_sentiment(data: pl.DataFrame,
                            lexicon: pl.DataFrame,
                            backbone: str = "spacy",
                            nan_value: float = 0.0,
                            language: str = "en",
                            **kwargs: dict[str, str],
                            ) -> pl.DataFrame:
    """
    Calculates the number of words with positive sentiment.
    
    Args:
        data (pl.DataFrame): 
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The sentiment lexicon.
        backbone (str): The NLP backbone to use.
        nan_value (float): The value to use for NaNs.
                         Defaults to 0.0.
    
    Returns:
        data (pl.DataFrame):
            The input data with the positive sentiment count column.
            The column name is "n_positive_sentiment".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)

    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    # ensure that the column is not already present;
    # this may happen if sentiment_score is called before
    # n_negative_sentiment or n_positive_sentiment
    if "n_positive_sentiment" not in data.columns:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_sentiment_lexicon(
                    lexicon, x, sentiment="positive",
                    word_column=word_column).shape[0],
                return_dtype=pl.UInt32
            ).fill_nan(nan_value).fill_null(nan_value). \
            # convention to fill NaNs with 0 as this maps to
            # the absence of positive sentiment words
                alias("n_positive_sentiment")
        )

    return data

def get_n_negative_sentiment(data: pl.DataFrame,
                            lexicon: pl.DataFrame,
                            backbone: str = "spacy",
                            nan_value: float = 0.0,
                            language: str = "en",
                            **kwargs: dict[str, str],
                            ) -> pl.DataFrame:
    """
    Calculates the number of words with negative sentiment.

    Args:
        data (pl.DataFrame):
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The sentiment lexicon.
        backbone (str): The NLP backbone to use.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame):
            The input data with the negative sentiment count column.
            The column name is "n_negative_sentiment".
    """
    if "lemmas" not in data.columns:
        data = get_lemmas(data, backbone=backbone)
    
    if language != "en":
        word_column = LANGUAGES_NRC[language]
    else:
        word_column = "word"
    
    # ensure that the column is not already present;
    # this may happen if sentiment_score is called before
    # n_negative_sentiment or n_positive_sentiment
    if "n_negative_sentiment" not in data.columns:
        data = data.with_columns(
            pl.col("lemmas").map_elements(
                lambda x: filter_sentiment_lexicon(
                    lexicon, x, sentiment="negative",
                    word_column=word_column).shape[0],
                return_dtype=pl.UInt32
            ).fill_nan(nan_value).fill_null(nan_value). \
            # convention to fill NaNs with 0 as this maps to
            # the absence of negative sentiment words
                alias("n_negative_sentiment")
        )

    return data

def get_sentiment_score(data: pl.DataFrame,
                        lexicon: pl.DataFrame,
                        backbone: str = "spacy",
                        nan_value: float = 0.0,
                        language: str = "en",
                        **kwargs: dict[str, str],
                        ) -> pl.DataFrame:
    """
    Calculates the sentiment score of the text.

    The sentiment score is calculated as the difference between the number
    of positive and negative sentiment words divided by the number of
    tokens. The sentiment score is in the range [-1, 1], where -1
    indicates negative sentiment, 0 indicates neutral sentiment, and 1 
    indicates positive sentiment.

    Args:
        data (pl.DataFrame): 
            The preprocessed input data. Contains the
            "nlp" column produced by the NLP backbone.
        lexicon (pl.DataFrame): The sentiment lexicon.
        backbone (str): The NLP backbone to use.
        nan_value (float): The value to use for NaNs.
                            Defaults to 0.0.

    Returns:
        data (pl.DataFrame): 
            The input data with the sentiment score column. The column
            name is "sentiment_score".
    """
    if "n_positive_sentiment" not in data.columns:
        data = get_n_positive_sentiment(data,
                                        lexicon=lexicon,
                                        language=language,
                                        backbone=backbone)
    if "n_negative_sentiment" not in data.columns:
        data = get_n_negative_sentiment(data,
                                        lexicon=lexicon,
                                        language=language,
                                        backbone=backbone)
    if "n_tokens" not in data.columns:
        data = get_num_tokens(data, backbone=backbone)
    
    data = data.with_columns(
        ((pl.col("n_positive_sentiment") - pl.col("n_negative_sentiment")) /
         pl.col("n_tokens")).fill_nan(nan_value).fill_null(nan_value). \
         alias("sentiment_score")
    )

    return data

