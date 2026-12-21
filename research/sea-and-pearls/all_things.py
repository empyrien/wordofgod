"""Two Qur’anic nouns, two predicted complements. See all-things-plan.md."""

from collections import Counter
import argparse
from itertools import groupby
from pathlib import Path
import csv
import json
from sun import HERE, paragraphs, records, A, T
from references import SOLAR

FORMS = {
    p + t: base
    for base in (A, T)
    for p in ("", "و", "ف")
    for t in (base, base[2:], base[2:] + "ا")
}
THING = {"شي", "شئ", "شيء", "شيئ", "شيي", "شييء"}
EACH = {"لكل", "كل"}
GOALS = {"للناس": A, "لكل": T}
STARTS = set(FORMS)
HEAD = [
    "panel",
    "id",
    "paragraph",
    "start",
    "anchor",
    "label",
    "target",
    "distance",
    "right",
    "echo",
    "selected",
    "other_word",
    "solar",
]
LINK = [
    "panel",
    "id",
    "paragraph",
    "begin",
    "end",
    "start",
    "word",
    "sun",
    "other",
    "thing",
]


def thing(w, i):
    return (
        w[i] in EACH
        and i + 1 < len(w)
        and w[i + 1] in THING
        or any(w[i] == x + y for x in EACH for y in THING)
    )


def target(w, i):
    if w[i] == "للناس":
        return w[i]
    if w[i].startswith("لكل") and thing(w, i):
        return "لكل"
    return ""


def scan(volumes, collection):
    rows = []
    links = []
    near = []
    for item in records(volumes, collection):
        k = item.key
        panel = k[:2] if k[0].isupper() else "BRL"
        seen = False
        for n, w in paragraphs(item):
            lex = set(w)
            if STARTS.isdisjoint(lex):
                continue
            sols = [i for i, t in enumerate(w) if t in SOLAR]
            terms = [i for i, t in enumerate(w) if t in FORMS]
            allthings = [
                i
                for i, t in enumerate(w)
                if t.startswith(("كل", "لكل")) and thing(w, i)
            ]
            if sols and allthings:
                for i in terms:
                    if FORMS[w[i]] != T:
                        continue
                    for j in allthings:
                        if abs(i - j) > 40:
                            continue
                        near.append((panel, k, n, i + 1, j + 1))
                        for other in terms:
                            if FORMS[w[other]] != A or abs(i - other) > 40:
                                continue
                            for s in sols:
                                start, end = (
                                    min(i, other, s, j),
                                    max(i, other, s, j + int(w[j] in EACH)),
                                )
                                if end - start <= 40:
                                    links.append(
                                        [
                                            panel,
                                            k,
                                            n,
                                            start + 1,
                                            end + 1,
                                            i + 1,
                                            w[i],
                                            s + 1,
                                            other + 1,
                                            j + 1,
                                        ]
                                    )
            for i in terms:
                for j in range(i + 1, min(len(w), i + 11)):
                    mark = target(w, j)
                    if not mark:
                        continue
                    base = FORMS[w[i]]
                    quoted = int(
                        i > 0 and w[i - 1] == ("الكتاب" if base == T else "هذا")
                    )
                    neighbors = w[max(0, i - 40) : i + 41]
                    rows.append(
                        [
                            panel,
                            k,
                            n,
                            i + 1,
                            w[i],
                            base,
                            mark,
                            j - i,
                            int(GOALS[mark] == base),
                            quoted,
                            int(not seen),
                            int(
                                any(
                                    FORMS.get(q) in (A, T) and FORMS[q] != base
                                    for q in neighbors
                                )
                            ),
                            int(bool(SOLAR.intersection(neighbors))),
                        ]
                    )
                    seen = True
                    break
    return rows, links, near


def report(rows):
    out = {}
    for p in ("BH", "BB", "AB", "BRL"):
        data = [r for r in rows if r[0] == p]
        for span in (1, 10):
            subset = [r for r in data if r[7] <= span]
            for quoted in (True, False):
                group = [r for r in subset if quoted or not r[9]]
                first = [next(items) for k, items in groupby(group, key=lambda r: r[1])]
                for tag, obs in (("first", first), ("sites", group)):
                    counts = Counter((r[6], r[5]) for r in obs)
                    out[f"{p}_{span}_{'full' if quoted else 'reduced'}_{tag}"] = dict(
                        people=[counts["للناس", A], counts["للناس", T]],
                        things=[counts["لكل", A], counts["لكل", T]],
                        n=len(obs),
                        right=sum(r[8] for r in obs),
                        baseline=max((sum(r[5] == b for r in obs) for b in (A, T))),
                    )
    return out


def run(volumes, collection, out):
    rows, links, near = scan(volumes, collection)
    details = report(rows)
    out.mkdir(exist_ok=True, parents=True)
    for name, columns, data in (
        ("complements", HEAD, rows),
        ("solar-all", LINK, links),
    ):
        with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(data)
    result = dict(details=details, solar_links=len(links), near_in_solar_paragraph=near)
    (out / "all-things.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("Sites, solar links", len(rows), len(links))
    for k, v in details.items():
        if k.endswith("_first") and k.startswith(("BB", "BH")):
            print(k, v)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("volumes", type=Path)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.volumes, args.collection, args.out)
