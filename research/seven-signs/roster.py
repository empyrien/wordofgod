"""Compare the ordered signs, personal names and the proposed scripture groups."""

from collections import Counter
from math import factorial
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "third-word"))
from passages import c, normalized, raw_rows  # noqa: E402
from openings import save  # noqa: E402

TWELVE = "AHSAMJUAMAHM"
NAMES = ("محمد", "علي", "فاطمة", "حسن", "حسين", "جعفر", "موسى")
CODES = "MAFHSJU"
PERSON = dict(zip(CODES, NAMES, strict=True))
# Normalized yā can also be the preposition. Keep the false positives visible.
WORDS = {
    p + b + a: key
    for key, forms in zip(
        CODES,
        ("محمد", "علي", "فاطمة فاطمه", "حسن الحسن", "حسين الحسين", "جعفر", "موسي موسا"),
        strict=True,
    )
    for b in forms.split()
    for p in ("", "و", "ف")
    for a in ("", "ا")
}
FOURTEEN = "MAF" + TWELVE[1:]
OTHER = "HSJUH"
PLACES = {"M": [5, 9, 12], "A": [1, 4, 8, 10], "O": [2, 3, 6, 7, 11]}
SIGNS = [
    ("star", "M", 45),
    ("uprights", "AHS", 49),
    ("bar", "F", 52),
    ("mim", "A", 55),
    ("ladder", "MJ", 59),
    ("fingers", "UAMA", 63),
    ("ha", "H", 66),
    ("waw", "M", 69),
]


def label(s):
    return "".join(x if x in "AM" else "O" for x in s)


def arrangements(s):
    v = factorial(len(s))
    for n in Counter(s).values():
        v //= factorial(n)
    return v


def account(out):
    rows = []
    people = 0
    for sign, who, at in SIGNS:
        for j, t in enumerate(who):
            k = int(sign not in ("star", "bar"))
            people += k
            rows.append(
                dict(
                    sign=sign,
                    person=PERSON[t],
                    key=t,
                    source="SK062",
                    p=at + j if sign == "uprights" else at,
                    letter=int(sign != "star"),
                    proposed_position=people if k else "",
                    group=label(t) if k else "",
                )
            )
    path = "".join(r["key"] for r in rows if r["proposed_position"])
    assert path == TWELVE
    c.write(out / "signs.csv", rows)
    save(
        out / "constraint.json",
        dict(
            fourteen=FOURTEEN,
            ordered_sign_assignments="".join(r["key"] for r in rows),
            letters=sum(r["letter"] for r in rows),
            twelve=path,
            groups=label(path),
            indices={
                k: [i + 1 for i, t in enumerate(label(path)) if t == k] for k in "MAO"
            },
            distinct_name_sequences=arrangements(path),
            category_sequences=arrangements(label(path)),
            sequences_at_fixed_labels=arrangements(OTHER),
            sequences_with_internal_order=1,
        ),
    )


def corpus(base, school):
    for k, rows in raw_rows(base, school):
        words = []
        coords = []
        for p, s in rows:
            group = normalized(s).split()
            words.extend(group)
            coords.extend((p, j) for j in range(1, len(group) + 1))
        yield k, words, coords


def extract(w):
    for i, t in enumerate(w):
        if t in WORDS:
            yield i, i, WORDS[t]
        elif t in ("م", "وم", "فم") and w[i + 1 : i + 4] == ["ح", "م", "د"]:
            yield i, i + 3, "M"


def location(k, at, a, b):
    return dict(
        pin=k, p=at[a][0], start=at[a][1], end_p=at[b][0], end=at[b][1], width=b - a + 1
    )


def find(k, w, at, hits, mode, cnts, results):
    panel = k[:2]
    six = [row for row in hits if row[2] != "F"]
    cats = label("".join(t for a, b, t in six))
    for j in range(len(six) - 11):
        a, b = six[j][0], six[j + 11][1]
        boundary = "inside" if at[a][0] == at[b][0] else "across"
        cnt = cnts.setdefault((panel, mode, boundary), Counter())
        cnt["windows"] += 1
        if b - a < 150:
            cnt["within_150"] += 1
        group = cats[j : j + 12]
        if group.count("A") != 4 or group.count("M") != 3:
            continue
        cnt["totals"] += 1
        s = "".join(t for _, _, t in six[j : j + 12])
        if Counter(s) == Counter(TWELVE):
            cnt["same_names"] += 1
        if group != label(TWELVE):
            continue
        cnt["labels"] += 1
        if s == TWELVE:
            cnt["exact"] += 1
            if b - a < 150:
                cnt["exact_150"] += 1
        marks = [str(at[i][0]) + "." + str(at[i][1]) for i, _, t in six[j : j + 12]]
        results.append(
            dict(
                **location(k, at, a, b),
                mode=mode,
                boundary=boundary,
                names=s,
                exact=int(s == TWELVE),
                positions=" ".join(marks),
            )
        )


def main(base, school, out):
    out.mkdir(exist_ok=True, parents=True)
    account(out)
    results = []
    cnts = {}
    for k, w, at in corpus(base, school):
        hits = list(extract(w))
        find(k, w, at, hits, "all", cnts, results)
        subset = [
            r for r in hits if r[0] == 0 or w[r[0] - 1] not in ("ابن", "بن", "بنت")
        ]
        find(k, w, at, subset, "skip_parent", cnts, results)
    fields = "windows within_150 totals same_names labels exact exact_150".split()
    totals = [
        dict(section=panel, mode=mode, boundary=kind, **{z: d[z] for z in fields})
        for (panel, mode, kind), d in sorted(cnts.items())
    ]
    c.write(
        out / "lists.csv",
        sorted(results, key=lambda r: (r["pin"], r["p"], r["start"], r["mode"])),
    )
    c.write(out / "totals.csv", totals)
    print(len(results), "list windows")
    return results, totals


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
