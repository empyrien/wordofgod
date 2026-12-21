"""Check the Q 112 arithmetic with a direct, independently specified alphabet."""

import sys

from kawthar import load
from number_lookup import write
from stage import read

VALUES = dict(zip(
    "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
    (*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000),
))
VALUES.update({"ء": 1, "ؤ": 6, "ئ": 10, "ة": 5})
VARIANTS = (
    "الصمد", "صمد", "لم يلد", "ولم يولد", "لم يولد", "كفوا", "كفو",
    "ولم يكن له كفوا احد", "ولم يكن له كفو احد", "ولم يكون له كفوا احد",
    "كل شيء", "ضرب", "جامع", "بسم الله الرحمن الرحيم", "قل", "اعلي", "كافي",
)
DIRECT_PHRASES = {
    30: "ستة وستين",
    32: "ثلاثة عشر",
    38: "مائة واربعة وثلثين",
    40: "مائة واربعة عشر",
    43: "مائة وعشرين",
    46: "ثلث مائة واحد عشر",
}
DIRECT_NUMBERS = [66, 13, 134, 114, 120, 311]


def weight(word):
    return sum(VALUES[c] for c in word.replace(" ", ""))


def run(simple, uthmani, full, cache):
    out = {}
    for kind, source, pointed in (("simple", simple, full), ("uthmani", uthmani, uthmani)):
        q, raw = load(source, pointed, kind)
        words = [q[f"112.{i}"] for i in range(1, 5)]
        values = [[weight(word) for word in v] for v in words]
        verses = list(map(sum, values))
        assert verses == [220, 231, 240, 311], (kind, verses)
        assert sum(verses) == 1002
        out[kind] = {
            "word_values": values, "verse_values": verses, "chapter": sum(verses),
            "consonant_doublings_in_source": [
                sum(w.count("ّ") for w in raw[f"112.{i}"]) for i in range(1, 5)
            ],
        }
    text = {p: "".join(t.split()) for k, p, t in read(cache) if k == "BB00075"}
    assert all("".join(n.split()) in text[p] for p, n in DIRECT_PHRASES.items())
    assert text[45] == "ولميكونلهكفوااحد"
    assert "ولميكنلهكفوااحد" in text[46]
    out["inventory_direct_number_locations"] = list(zip(DIRECT_PHRASES, DIRECT_NUMBERS))
    out["phrase_weights"] = {t: weight(t) for t in VARIANTS}
    out["q112_plus_basmala"] = out["simple"]["chapter"] + weight("بسم الله الرحمن الرحيم")
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
