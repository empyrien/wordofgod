"""Audit the two plain-text records. No attempt to reconstruct coordinates from order."""
import argparse
from collections import Counter
from pathlib import Path
import json
import re
import sys

from mim import inclusion, normalize
from score import MAP

PLATES = ("BB00126", "BB00312")
HEADER = "شهد الله انه لا اله الا هو"
SHORT = "شهد الله"
SPELLINGS = tuple(MAP.values()) + ("فاطمه",)
NAME = re.compile(r"([وف]?)(" + "|".join(SPELLINGS) + ")")
BEGIN = "بسم الله"


def count(data, start):
    result = []
    needle = start.split()
    for n, words in data:
        result.extend([n, j+1] for j in range(len(words) - len(needle) + 1)
                      if words[j:j+len(needle)] == needle)
    return result


def profile(data):
    exact = count(data, HEADER)
    variant = count(data, SHORT)
    headings = count(data, BEGIN)
    breaks = [i for i, j in headings if j == 1]
    ranges = list(zip([1] + [n+1 for n in breaks], [n-1 for n in breaks] + [data[-1][0]]))
    def block(a, b):
        return {
            "span": [a, b], "paragraphs": b - a + 1,
            "exact": sum(a <= i <= b and j == 1 for i, j in exact),
            "broad": sum(a <= i <= b and j == 1 for i, j in variant),
        }
    return {
        "strict_total": len(exact),
        "strict_internal": [p for p in exact if p[1] > 1],
        "broad_total": len(variant),
        "broad_internal": [p for p in variant if p[1] > 1],
        "different": [i for i, j in variant if j == 1 and [i,1] not in exact],
        "other": [n for n, _ in data if [n,1] not in variant],
        "bismillah": headings,
        "between_headings": [block(a, b) for a, b in ranges],
        "after_second_detail": [block(a, b) for a, b in ((41,58),(59,59),(60,60),(61,61),(62,72))],
        "frame_through": count(data, "قل كل به"),
        "frame_to": count(data, "قل كل له"),
    }


def lookup(texts):
    words = {pin:[(n, normalize(s).split()) for n,s in paras] for pin,paras in texts.items()}
    output = {}
    for pin, data in words.items():
        # علي may be the preposition على. The matches below are not interpreted names.
        terms = Counter(w for _, v in data for w in v)
        matches = [[n, i, t] for n, v in data for i, t in enumerate(v, 1)
                   if NAME.fullmatch(t)]
        terms_all = sum(terms.values())
        output[pin] = {
            "paragraphs": len(data), "words": terms_all,
            "single_token_paragraphs": [n for n, v in data if len(v) == 1],
            "matching_tokens": dict(sorted(Counter(e[-1] for e in matches).items())),
            "non_allah_places": [e for e in matches if not e[2].endswith("الله")],
            "heavens": sum(freq for w,freq in terms.items() if w.endswith(("السموات","السماوات"))),
            "earth": sum(freq for w,freq in terms.items() if w.endswith("الارض")),
        }
    output["declarations"] = profile(words["BB00312"])
    return output


def extract(base):
    docs = {pin:paras for pin, _, paras in inclusion.readings(base, "BB") if pin in PLATES}
    if set(docs) != set(PLATES):
        raise ValueError("Missing plate")
    return lookup(docs)


def self_check():
    assert count([(1, HEADER.split()), (2, ("و " + HEADER).split())], HEADER) == [[1,1],[2,2]]
    assert not count([(1, "شهد".split()),(2, "الله".split())], SHORT)
    assert count([(3,"شهد الله شهد الله".split())], SHORT) == [[3,1],[3,3]]
    assert NAME.fullmatch(normalize("فاطمه")) and NAME.fullmatch(normalize("وَحُسَيْنٍ"))
    assert NAME.fullmatch(normalize("عَلَى")) and not NAME.fullmatch(normalize("العلي"))


if __name__ == "__main__":
    self_check()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection", type=Path)
    a = ap.parse_args()
    print(json.dumps(extract(a.collection), ensure_ascii=False, sort_keys=True, indent=2))
