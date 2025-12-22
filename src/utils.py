
"""
helper functions for loading and preprocessing data
"""

import pandas as pd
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

def get_letter(w: str, idx: int) -> str:
    """return letter at indexed position.

    args:
        w (str): word to parse.
        idx (int): index position sought.

    returns:
        str: single letter at idx position.
    """
    return w[idx]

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

def prep_wordle_df(word_file: str) -> pd.DataFrame:
    """wrapper for loading and prepping wordle data.

    args:
        word_file (str): filepath and name where data is stored.

    returns:
        DataFrame: loaded and prepped pandas dataframe.
    """
    df = load_words(word_file)

    df["first"] = df["answer"].apply(lambda x: get_letter(x, 0))
    df["second"] = df["answer"].apply(lambda x: get_letter(x, 1))
    df["thid"] = df["answer"].apply(lambda x: get_letter(x, 2))
    df["fourth"] = df["answer"].apply(lambda x: get_letter(x, 3))
    df["fifth"] = df["answer"].apply(lambda x: get_letter(x, 4))
    df["pos"] = df["answer"].apply(lambda x: get_pos(x))
    df["tag"] = df["answer"].apply(lambda x: get_tag(x))
    df["is_stop"] = df["answer"].apply(lambda x: is_stop(x))

    return df
