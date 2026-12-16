"""Spell out the arithmetic behind two counts and the two-word insertion.
The external readings are manual collations, not automatic transcriptions.
"""

from pathlib import Path
import sys
from collections import Counter
from number_lookup import write
from stage import records, paragraphs, normalize
from tha import letters, mark_counts, split, test
from partners import ab, val
from verbs import rows


def formula(text):
    words = text.split()
    terms = []
    for word in words:
        c = normalize(word)
        assert len(letters(word)) == len(c)
        values = [ab[a] for a in c]
        assert val(c) == sum(values)
        terms.append(
            dict(
                raw=word,
                letters=list(c),
                values=values,
                adjusted=[n - 1 for n in values],
                total=sum(values),
                count=len(c),
            )
        )
    score = sum(t["total"] for t in terms)
    length = sum(t["count"] for t in terms)
    assert score - length == sum(sum(t["adjusted"]) for t in terms)
    return dict(words=terms, value=score, length=length, adjusted=score - length)


def assess(name, first, last):
    marker = last[3]
    assert marker.startswith("ال") and val(marker) > 0
    return dict(
        name=name,
        body_tokens=len(first),
        ending_tokens=len(last),
        word=marker,
        **test(len("".join(first)), len("".join(last)), val(marker), ab[marker[2]]),
    )


def run(folder, paths):
    result = {}
    source = next(raw for k, m, raw in records(Path(folder)) if k == "BH00181")
    para = paragraphs(source)[21]
    regular, last = split(normalize(para).split())
    raw = para.split()
    assert len(regular) == 23 and len(last) == 8 and last[4:6] == ["بايات", "الحزن"]
    piece = raw[142:144]
    tally = formula(" ".join(piece))
    assert [t["values"] for t in tally["words"]] == [[2, 1, 10, 1, 400], [1, 30, 8, 7, 50]]
    assert tuple(tally[k] for k in ("value", "length", "adjusted")) == (510, 10, 500)
    main = assess("PI", sum(regular, []), last)
    marks = mark_counts(piece)
    assert marks["madda"] == 1 and marks["shadda"] == marks["on_ya"] == marks["standalone"] == 0
    base = last[:4] + last[-2:]
    common = len("".join(base))
    assert main["difference"] == tally["adjusted"] == ab[last[3][2]]
    assert common == main["closing"] - tally["length"] == 23
    assert main["body"] == tally["value"] + common
    assert main["value"] == main["body"]
    sensitivity = []
    for name, v, l in [
        ("as written", 510, 10),
        ("one madda alif counted twice", 510, 11),
        ("one madda alif valued twice", 511, 10),
        ("expand both", 511, 11),
        ("omit one alif in both", 509, 9),
        ("madda as one written letter, with value zero", 509, 10),
        ("shadda expanded (none here)", 510, 10),
        ("omit or give zero to standalone hamzas (none here)", 510, 10),
    ]:
        sensitivity.append(
            dict(change=name, value=v, length=l, adjusted=v - l, hit=v - l == ab["ث"])
        )
    result["sermon"] = dict(
        original=tally,
        main=main,
        marks=marks,
        unextended_length=common,
        conventions=sensitivity,
        slots=[
            dict(lower_gap=gap, **formula(" ".join(last[gap : gap + 2]))) for gap in (2, 3, 4)
        ],
        per_clause=[
            dict(row=j, word_lengths=list(map(len, row)), letters=len("".join(row)))
            for j, row in enumerate(regular + [last], 1)
        ],
        variants=[
            assess("alternative noun " + w, sum(regular, []), last[:3] + [w] + last[4:])
            for w in ("الثاء", "الثا", "الثناء", "السناء", "البهاء")
        ],
        final_words=[formula(w) for w in raw[138:146]],
    )
    tags = {"BB00021": (4, 13), "BH03994": (2, 14), "BB00067": (12, 45), "IT01": (5316, 14)}
    variants = []
    others = Counter()
    outside = []
    for _, k, n, w in rows(*paths):
        if k in tags and n == tags[k][0]:
            j = tags[k][1] - 1
            a, b = w[: j - 3], w[j - 3 : j + 5]
            if len(b) == 8:
                row = assess(k + " PI" if k != "IT01" else "IT01 OpenITI", a, b)
                variants.append(row)
            else:
                assert k == "BB00067" and len(b) == 7
                result["incomplete"] = dict(
                    pin=k,
                    paragraph=n,
                    word=w[j],
                    value=val(w[j]),
                    body=sum(map(len, a)),
                    available=len(b),
                    remaining=sum(map(len, b)),
                )
            if k == "BB00021":
                assert a[0] == "الحمد" and b[-1] == "بعد" and w[j + 5] == "الالف"
                wa = ("و" + a[0],) + a[1:]
                variants.append(
                    assess("BB00021 prefix waw, rest held at normalized lengths", wa, b)
                )
                variants.append(
                    assess("BB00021 prefix waw, include the object of بعد", wa, b + (w[j + 5],))
                )
                assert variants[-2]["joint"] and not variants[-1]["joint"]
            if k == "BH03994":
                assert b[4] == "والمشرق" and w[j + 5] == "اشهد"
                printed = b[:4] + ("المشرق",) + b[5:]
                variants.append(assess("BH03994 NNY p122", a, printed))
                variants.append(assess("BH03994 include initial هو as a control", ("هو",) + a, b))
            if k == "IT01":
                assert w[j + 5] == "تعالي" and w[j + 6] == "عنه"
                variants.append(
                    assess("IT01 include remainder of honorific", a, b + w[j + 5 : j + 7])
                )
        for j in range(len(w) - 1):
            if w[j] in ("وحمامة", "حمامة", "وحمامه", "حمامه"):
                others[k[:2]] += 1
                if w[j + 1] in (
                    "الثا",
                    "الثنا",
                    "الثاء",
                    "الثناء",
                    "السنا",
                    "السناء",
                    "البها",
                    "البهاء",
                ):
                    outside.append(
                        dict(
                            pin=k,
                            paragraph=n,
                            first=j + 1,
                            form=w[j : j + 2],
                            value=val(w[j + 1]),
                        )
                    )
    assert len(variants) == 8
    result["contrast_after_dove"] = dict(all_with_follower=others, restricted_set=outside)
    result["witness_lengths"] = variants
    result["nearby_forms"] = [
        formula(t)
        for t in (
            "بآيات الثناء",
            "بآيات الأحزان",
            "بيت الحزن",
            "بيت الأحزان",
            "بما ناديت",
            "اسمه اسم",
            "محمد حجته",
            "حجته في",
        )
    ]
    result["warning"] = (
        "All numeric checks refer to the specified transcription or described changes. The listed word substitutions are diagnostics only. They are not reconstructions of the Princeton text."
    )
    return result


if __name__ == "__main__":
    write(run(sys.argv[1], sys.argv[2:5]), sys.argv[5])
