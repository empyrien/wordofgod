"""Reproduce a retrospective length observation from raw PI text and independently from the cache.
Numerical sensitivity is distinct from evidence that a scribe wrote each letter.
"""

from hashlib import sha256
from pathlib import Path
import sys
import unicodedata
from stage import normalize, paragraphs, records, read
from positions import val
from partners import ab
from number_lookup import write

PIN = "BH00181"
NAMES = "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
assert len(NAMES) == len(set(n[0] for n in NAMES)) == 28


def letters(raw):
    # A second method operating on the archival Unicode text without compatibility folding.
    return "".join(
        c for c in raw if unicodedata.category(c) == "Lo" and "ARABIC" in unicodedata.name(c, "")
    )


def hash_words(t):
    return sha256(" ".join(t).encode("utf8")).hexdigest()


def split(w):
    j = 0
    clauses = []
    while (
        w[j : j + 2] == ["الا", "ان"]
        and w[j + 4] == "قد"
        and len(w[j + 5]) == 6
        and w[j + 5].startswith("است")
    ):
        clauses.append(w[j : j + 6])
        j += 6
    i = w.index("قد", j + 2)
    assert w[j : j + 2] == ["الا", "ان"] and w[j + 4 : i] == ["بايات", "الحزن"]
    assert w[i + 1].startswith("است") and len(w[i + 1]) == 6 and w[i + 2] == "كذلك"
    assert w[j + 3][2] == "ث" and w[j + 3][2:] in NAMES
    last = w[j : i + 2]
    assert len({r[-1] for r in clauses + [last]}) == len(clauses) + 1
    return clauses, last


def mark_counts(words):
    t = "".join(words)
    return dict(
        tokens=len(words),
        raw_letters=len(letters(t)),
        normalized=len(normalize(t).replace(" ", "")),
        standalone=t.count("ء"),
        on_ya=t.count("ئ"),
        madda=t.count("آ") + t.count("\u0653"),
        shadda=t.count("\u0651"),
    )


def test(a, b, n, unit=500):
    return dict(
        body=a,
        closing=b,
        value=n,
        difference=a - b,
        unit=unit,
        body_match=a == n,
        difference_match=a - b == unit,
        joint=a == n and a - b == unit,
    )


def diagnostics(first, final, word, name):
    a, b = map(mark_counts, (first, final))
    h = mark_counts([word])
    x, y = a["raw_letters"], b["raw_letters"]
    z = val(name)
    options = {
        "primary": test(x, y, z),
        "hamza_worth_zero_count_written": test(x, y, z - h["standalone"]),
        "omit_standalone_hamza_everywhere": test(
            x - a["standalone"], y - b["standalone"], z - h["standalone"]
        ),
        "omit_standalone_in_count_only": test(x - a["standalone"], y - b["standalone"], z),
        "madda_count_twice": test(x + a["madda"], y + b["madda"], z),
        "madda_count_and_value_twice": test(x + a["madda"], y + b["madda"], z + h["madda"]),
        "shadda_count_twice": test(x + a["shadda"], y + b["shadda"], z),
        "shadda_count_and_value_twice": test(
            x + a["shadda"], y + b["shadda"], z + ab["ث"] * h["shadda"]
        ),
        "hamza_on_ya_as_two": test(x + a["on_ya"], y + b["on_ya"], z + h["on_ya"]),
        "target_without_article": test(x, y, val(name[2:])),
        "target_letter_only": test(x, y, val(name[2])),
    }
    return dict(core=a, exception=b, word=h, options=options)


def local(g, last, para):
    name = last[3]
    x = len("".join("".join(r) for r in g))
    y = len("".join(last))
    extension = len("".join(last[4:-2]))
    allrows = g + [last[:4] + last[-2:]]
    placed = []
    for j, row in enumerate(allrows, 1):
        close = len("".join(row)) + extension
        placed.append(dict(row=j, **test(x + y - close, close, val(name))))
    choices = []
    for w in NAMES:
        noun = "ال" + w
        choices.append(
            dict(name=noun, **test(x, y - len(name) + len(noun), val(noun), val(w[0])))
        )
    matched = []
    for j, w in enumerate(para, 1):
        a = val(w)
        if a in (x, y, x - y):
            matched.append(
                dict(
                    index=j,
                    value=a,
                    word=w,
                    where="regular"
                    if j <= sum(map(len, g))
                    else "exception"
                    if j <= sum(map(len, g)) + len(last)
                    else "following",
                )
            )
    return dict(move_extra=placed, replace_name=choices, values=matched)


def run(folder, cache):
    raw = next(t for k, m, t in records(Path(folder)) if k == PIN)
    original = paragraphs(raw)[21]
    cache_words = next(t.split() for k, n, t in read(cache) if k == PIN and n == 22)
    # Independent raw segmentation. There is no inserted punctuation or separate waw here.
    words = original.split()
    assert [normalize(w) for w in words] == cache_words
    starts = [
        j
        for j in range(len(words) - 1)
        if letters(words[j]) == "الا" and letters(words[j + 1]) == "ان"
    ]
    end = next(j for j in range(starts[-1], len(words)) if letters(words[j]) == "کذلک")
    g, last = split(cache_words)
    ends = starts[1:] + [end]
    assert len(starts) == len(g) + 1 == 24 and starts[0] == 0
    scans = []
    for j, (a, b, row) in enumerate(zip(starts, ends, g + [last]), 1):
        s = words[a:b]
        assert [normalize(w) for w in s] == row
        assert [len(letters(w)) for w in s] == list(map(len, row))
        scans.append(
            dict(
                row=j,
                first=a + 1,
                last=b,
                parts=list(map(len, row)),
                **mark_counts(s),
                predicate=row[-1],
                digest=hash_words(row),
            )
        )
    first, final = words[: starts[-1]], words[starts[-1] : end]
    marker = last[3]
    manual = dict(zip("الثء", [1, 30, 500, 1]))
    assert sum(manual[c] for c in marker) == val(marker)
    codes = [
        dict(character=c, point=f"U+{ord(c):04X}", unicode=unicodedata.name(c)) for c in final[3]
    ]
    terms = [[c, ab[c]] for c in marker]
    assert [j for c, j in terms] == [1, 30, 500, 1, 1]
    pure = diagnostics(first, final, final[3], marker)
    main = pure["options"]["primary"]
    assert main["joint"] and main["body"] == 533 and main["closing"] == 33
    assert main["body"] == sum(r["raw_letters"] for r in scans[:-1])
    assert main["closing"] == scans[-1]["raw_letters"]
    return dict(
        pin=PIN,
        paragraph=22,
        source_sha256=sha256(raw).hexdigest(),
        paragraph_sha256=sha256(original.encode("utf8")).hexdigest(),
        word=marker,
        original=final[3],
        word_location=starts[-1] + 4,
        codepoints=codes,
        terms=terms,
        base_rows=scans,
        calculation=pure,
        comparisons=local(g, last, cache_words),
        note="The two blocks are fixed by the first departure from a recurrent six-word formula and the next six-letter predicate. In the archival spelling count Unicode Lo Arabic letters, and separately count normalized inventory characters with marks and spaces removed. The 24 alternative endings keep the target name fixed as a numerical reference while relocating the two-word insertion. The 28 substitutions change both the name and the length of its clause. Neither is a probability sample. The end of the full paragraph is not used as a boundary.",
    )


if __name__ == "__main__":
    write(run(sys.argv[1], sys.argv[2]), sys.argv[3])
