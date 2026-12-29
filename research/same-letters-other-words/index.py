"""Compare BB00352, a list of names by month, with the 361 rows of BB00016. See index-plan.md."""

from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory as inv  # noqa: E402

FOLD = str.maketrans("آأإٱیىئکۀةؤ", "اااايييكههو", "ءـ\u200c\u200d")
MONTHS = "بها جلال جمال عظمه نور رحمت كلمات اسما كمال عزت مشيه علم قدره قول مسايل شرف سلطان من علا".split()
VALUE = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                 [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400,
                  500, 600, 700, 800, 900, 1000]))


def fold(word):
    word = unicodedata.normalize("NFKC", word)
    return "".join(c for c in word if not unicodedata.category(c).startswith("M")).translate(FOLD)


def shape(word):
    """The word without its dots."""
    out = []
    for i, c in enumerate(word):
        last = i == len(word) - 1
        for group, sign in (("جحخ", "ح"), ("دذ", "د"), ("رز", "ر"), ("سش", "س"), ("صض", "ص"),
                            ("طظ", "ط"), ("عغ", "ع"), ("فق", "ف"), ("بتث", "ب")):
            if c in group:
                c = sign
        if not last and c in "ني":
            c = "ب"
        out.append(c)
    return "".join(out)


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a):
        new = [i + 1]
        for j, y in enumerate(b):
            new.append(min(new[j] + 1, row[j + 1] + 1, row[j] + (x != y)))
        row = new
    return row[-1]


def relation(a, b):
    if not a or not b:
        return "missing"
    if a == b:
        return "same"
    if shape(a) == shape(b):
        return "dots"
    return "one letter" if distance(a, b) == 1 else "different"


def months(raw):
    text = raw.decode("utf-8-sig")
    text = text.replace("جل ذكره", " ").replace("این يوم غروبات", " ").replace("...", " ")
    out = []
    for block in re.split(r"(?<!\S)شهر(?!\S)", text)[1:]:
        tokens = re.findall(r"\[[^\]]*\]|\S+", block)
        names = []
        for t in tokens[1:]:
            supplied = t.startswith("[")
            word = fold(re.sub(r"[\[\]؟?]", "", t))
            if word:
                names.append((word, supplied, t))
        out.append((fold(tokens[0]), names))
    return out


def align(names, row):
    """Order-preserving alignment of a month with nineteen places."""
    cost = {"same": 0, "dots": 1, "one letter": 2, "different": 4}
    n, m = len(names), len(row)
    best = {(0, 0): (0, None)}
    for i in range(n + 1):
        for j in range(m + 1):
            options = []
            if i and j:
                options.append((best[i - 1, j - 1][0] + cost[relation(names[i - 1][0], row[j - 1])], (i - 1, j - 1)))
            if j:
                options.append((best[i, j - 1][0] + 3, (i, j - 1)))
            if i:
                options.append((best[i - 1, j][0] + 3, (i - 1, j)))
            if options:
                best[i, j] = min(options)
    pairs, extra, at = {}, [], (n, m)
    while at != (0, 0):
        back = best[at][1]
        if back == (at[0] - 1, at[1] - 1):
            pairs[at[1]] = names[at[0] - 1]
        elif back == (at[0] - 1, at[1]):
            extra.append(names[at[0] - 1][2])
        at = back
    return pairs, extra


def main(collection):
    raw = next(r for _, _, r in inv.records(Path(collection), "BB00352"))
    second = months(raw)
    chart = json.loads((HERE.parent / "last-gate/key.json").read_text(encoding="utf8"))
    first = {(u, g): (p, name, noun, last) for u, g, p, name, noun, last in chart["chart"]}
    headings = {}
    for p, u, g, name, words, *_ in chart["comparison"]["rows"]:
        if u == 6 and g > 1:
            g += 1  # the shift found by last-gate
        headings.setdefault((u, g), (p, name, words))
    rows, report = [], []
    for u, (month, names) in enumerate(second, 1):
        middle = []
        for g in range(1, 20):
            words = first[u, g][3].split()
            middle.append(re.sub("ا$", "", fold(words[1])) if len(words) == 3 else "")
        pairs = {g: names[g - 1] for g in range(1, 20)} if len(names) == 19 else None
        extra = []
        if pairs is None:
            pairs, extra = align(names, middle)
        report.append(dict(unit=u, month=month, names=len(names), extra=extra))
        for g in range(1, 20):
            word, supplied, printed = pairs.get(g, ("", False, ""))
            p, name, noun, last = first[u, g]
            h = headings.get((u, g), ("", "", ""))
            rows.append(dict(unit=u, gate=g, paragraph=p, opening=name, noun=noun, forms=last, middle=middle[g - 1],
                             second=word, printed=printed, supplied=int(supplied),
                             relation=relation(middle[g - 1], word), heading_paragraph=h[0], heading=h[1],
                             heading_forms=h[2]))
    return rows, report


if __name__ == "__main__":
    rows, report = main(sys.argv[1])
    dest = HERE / "index.csv"
    with dest.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in report:
        print(r)
    count = Counter(r["relation"] for r in rows)
    print(count, "same or dots", (count["same"] + count["dots"]) / 361)
    for r in rows:
        if r["relation"] != "same":
            print(r["unit"], r["gate"], f"¶{r['paragraph']}", r["relation"], "|", r["opening"], "/", r["noun"], "/", r["forms"],
                  "| 352:", r["printed"], "| heading:", r["heading"], "/", r["heading_forms"])
