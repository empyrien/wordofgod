"""Predeclared endpoint classes for the insertion comparison."""
from page_words import letters
CONTEXT={k:frozenset(letters(w) for w in s.split())for k,s in {
 'Ara':'و ف او ثم ان من في الى على عن ب ك ل فان انما اذا قد لا ما كان بل يا',
 'Per':'و یا که تا از به بر در با را چون اگر این آن است بود شد هم نه اما',
}.items()}


def role(lang,w):
    return 1 if w in CONTEXT[lang]else 2 if len(w)<=3 else 3
