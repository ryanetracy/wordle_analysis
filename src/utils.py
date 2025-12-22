
"""
helper functions for loading and preprocessing data
"""

import pandas as pd
from collections import Counter
import spacy

nlp = spacy.load("en_core_web_md")


def load_words(word_file: str) -> pd.DataFrame:
    """wrapper for loading the pre-saved word file.

    args:
        word_file (str): filepath and name where data is stored.

    returns:
        DataFrame: loaded pandas dataframe.    
    """
    df = pd.read_csv(word_file, header=None, names=["answer"])
    df["answer"] = df["answer"].str.strip().str.upper()
    df = df[df["answer"] != ""]

    return df

def get_pos(word: str) -> str:
    """return word part of speech.

    args:
        word (str): word to infer part of speech.

    returns:
        str: part of speech tag of word.
    """
    word = word.lower()
    token = nlp(word)[0]
    return token.pos_

def get_tag(word: str) -> str:
    """infer fine-grained POS tag.

    args:
        word (str): word to infer.

    returns:
        str: fine-grained POS of word.
    """
    word = word.lower()
    token = nlp(word)[0]
    return token.tag_

def is_stop(word: str) -> bool:
    """determine if word is stop word.

    args:
        word (str): word to infer.

    returns:
        bool: logical is_stop word indicator.
    """
    word = word.lower()
    token = nlp(word)[0]
    return token.is_stop

def letter_counts(word: str) -> dict:
    """get counts of each letter in the word.

    args:
        word (str): wordle answer.

    returns:
        dict: dictionary containing letter frequencies > 1.
    """
    word_list = [",".join(l) for l in word]
    count_dict = dict(Counter(word_list))

    return {k: v for k, v in count_dict.items() if v > 1}

def get_ngrams(word: str, n: int) -> list[str]:
    """
    """
    w = word.strip().upper()
    if n <= 0:
        raise ValueError("n must be <= 1")

    if len(w) < n:
        return []

    return [w[i:i+n] for i in range(len(w) - n + 1)]

def prep_wordle_df(word_file: str) -> pd.DataFrame:
    """wrapper for loading and prepping wordle data.

    args:
        word_file (str): filepath and name where data is stored.

    returns:
        DataFrame: loaded and prepped pandas dataframe.
    """
    df = (
        load_words(word_file)
        .assign(
            first=lambda d: d["answer"].str[0],
            second=lambda d: d["answer"].str[1],
            third=lambda d: d["answer"].str[2],
            fourth=lambda d: d["answer"].str[3],
            fifth=lambda d: d["answer"].str[4],
            pos=lambda d: d["answer"].apply(get_pos),
            tag=lambda d: d["answer"].apply(get_tag),
            is_stop=lambda d: d["answer"].apply(is_stop),
            bigrams=lambda d: d["answer"].apply(lambda x: get_ngrams(x, 2)),
            trigrams=lambda d: d["answer"].apply(lambda x: get_ngrams(x, 3)),
            letter_counts=lambda d: d["answer"].apply(letter_counts)
        )
    )

    return df
