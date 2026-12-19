"""Count the texts by Bahá'u'lláh that hold short sentences of the Báb. Written after the result was known.

Usage: python3 phrases.py COLLECTION
"""
import json
import re
import sys
from pathlib import Path

import extract

PHRASES = {
    "nobody but God knows of the appearance (BB00001 ¶561)": ["عالم بظهور نيست غير الله"],
    "whenever it comes, all must accept (BB00001 ¶561)": ["هر وقت شود بايد كل تصديق"],
    "his proof is his verses (BB00001 ¶561)": ["الدليل اياته"],
    "not pointed to by My allusion (BB00078 ¶11)": ["لا يستشار باشارتي", "لا يشار باشارتي"],
    "nor by what is mentioned in the Bayán (BB00078 ¶11)": ["لا بما ذكر في البيان", "لا بما نزل في البيان"],
    "lest you be veiled by the words of the Bayán (BB00078 ¶17)": ["تحتجب بكلمات ما نزلت في البيان"],
    "the whole Bayán will not save you (BB00551 ¶61)": ["كل بيان نميدهد"],
}


def fold(raw):
    return " " + " ".join(re.findall("[ء-ي]+", extract.text.bare(raw).replace("‌", ""))) + " "


def main():
    found = {k: set() for k in PHRASES}
    for pin, _, raw in extract.inventory.records(Path(sys.argv[1]), "BH"):
        body = fold(raw.decode("utf-8-sig"))
        for k, forms in PHRASES.items():
            if any(fold(f) in body for f in forms):
                found[k].add(pin)
    out = {k: dict(texts=len(v), ids=sorted(v)) for k, v in found.items()}
    (extract.HERE / "phrases.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for k, v in out.items():
        print(v["texts"], k)


if __name__ == "__main__":
    main()
