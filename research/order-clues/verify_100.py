"""Recount BB00299 ¶59. No corpus or third-party packages required.

Run: python3 verify_100.py
Source, PI Browser c6ce6b98de1e26023a5470980303ed132289d5c9.
https://portlandiator.github.io/PI_browser/?id=BB00299&paragraph=59&lang=original
Phelps, Partial Inventory, vol. 27, printed p. 152 (PDF p. 167).
A test in nine_frame.py compares this entire string to the corpus.
"""

from collections import Counter

TEXT = (
    "سبحانك اللهم اياك نعبد واياك نسجد واياك نقنت واياك نخشع واياك نخضع "
    "واياك نرجو واياك نسبح واياك نقدس واياك نوحد واياك نكبر واياك نستعين"
)
LETTER = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9,
            10,
            20,
            30,
            40,
            50,
            60,
            70,
            80,
            90,
            100,
            200,
            300,
            400,
            500,
            600,
            700,
            800,
            900,
            1000,
        ],
    )
)
WORDS = TEXT.split()
PAIRS = tuple(" ".join(WORDS[i : i + 2]) for i in range(0, len(WORDS), 2))
PREFACE, START, *INSIDE, END = PAIRS
VERSE = START + " " + END
FRAME = "واياك ن"
TRIPLES = tuple(x[len(FRAME) :] for x in INSIDE)
ACTIONS = tuple(x.split()[1] for x in INSIDE)


def weight(text):
    return sum(LETTER[ch] for ch in text.replace(" ", ""))


def letters(text):
    return len(text.replace(" ", ""))


def inspect():
    assert len(PAIRS) == 12 and len(WORDS) == 24
    assert VERSE == "اياك نعبد واياك نستعين"
    assert [letters(x) for x in PAIRS] == [11, 8] + [9] * 9 + [11]
    assert all(len(t) == 3 and pair == FRAME + t for t, pair in zip(TRIPLES, INSIDE))
    assert letters(VERSE) == 19 and sum(map(letters, INSIDE)) == 81
    assert letters(TEXT) == 111 and letters(TEXT) - letters(PREFACE) == 100
    assert TRIPLES == tuple("سجد قنت خشع خضع رجو سبح قدس وحد كبر".split())
    assert [weight(s) for s in TRIPLES] == [67, 550, 970, 1470, 209, 70, 164, 18, 222]
    assert weight(PREFACE) == 247 and weight(VERSE) == 836
    assert weight(VERSE) == 4 * weight(TRIPLES[4]) == 4 * 11 * 19
    assert sum(map(weight, TRIPLES[-4:])) == 3 * weight(START) == 474
    assert sum(map(weight, TRIPLES)) == 20 * weight("حسبنا الله") == 3740
    assert weight(TEXT) - weight(PREFACE) == 61 * weight(FRAME) == 5368
    assert Counter((x.split()[0], x.split()[1][0]) for x in INSIDE) == {("واياك", "ن"): 9}
    return [
        {
            "pair": s,
            "letters": letters(s),
            "abjad": weight(s),
            "variable": s[len(FRAME) :] if i in range(2, 11) else None,
            "variable_value": weight(s[len(FRAME) :]) if i in range(2, 11) else None,
        }
        for i, s in enumerate(PAIRS)
    ]


if __name__ == "__main__":
    for i, r in enumerate(inspect()):
        print(f"{i:2}   {r['letters']:2} letters    {r['abjad']:3}    {r['pair']}", end="")
        if r["variable"]:
            print("   ", r["variable"], r["variable_value"], end="")
        print()
    print("With the preface set aside, 8 + 9 × 9 + 11 = 100 written letters.")
    print("Spaces and optional pronunciation marks never count here.")
