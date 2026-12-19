"""Condition first on the two words+connector and predict only what follows.
All extraction is in existing order. No search for unknown prose."""

from collections import Counter, defaultdict
import json
from pathlib import Path
from hashlib import sha256
import sys
import xml.etree.ElementTree as ET

from connector import FAMILY, short_hash
from directions import DOWN, UP, BACK, DOT, ALIASES
from sources import HERE, works, table, save, inv, pack
from voice import utterances, head, follow


def brl(folder):
    manifest = json.loads((HERE.parent / "alignments" / "volumes.json").read_bytes())
    for k, row in manifest.items():
        raw = Path(folder, k + ".xhtml").read_bytes()
        assert sha256(raw).hexdigest() == row["sha256"]
        root = ET.fromstring(raw)
        ps = (p for p in root.iter() if p.tag.split("}")[-1] == "p")
        yield pack(k, ((i, inv.normalize("".join(p.itertext()))) for i, p in enumerate(ps, 1)))


def collapse(seg):
    return [head(t) for t in seg if t != "و"]


def trigger(text, cue):
    return " " + cue + " " in " " + text.replace("لااله", "لا اله") + " "


def cues(x, i, k):
    past = x.w[max(0, i - k) : i]
    text = " ".join(collapse(past))
    tests = {
        "shahida": trigger(text, "شهد الله انه لا اله الا هو"),
        "unity": trigger(text, "لا اله الا هو"),
        "creation": trigger(text, "له الخلق الامر"),
        "command": trigger(text, "له الامر الخلق"),
        "time": trigger(text, "له الخلق الامر من قبل من بعد"),
        "point": any(DOT.fullmatch(t) for t in past),
        "up": any(UP.search(t) for t in past),
        "down": any(DOWN.search(t) for t in past),
        "return": any(BACK.search(t) for t in past),
    }
    tests["joint"] = tests["shahida"] and tests["unity"] and tests["creation"]
    # Previous editorial paragraph in that record, inspected independently.
    prev = []
    n, _ = x.at[i]
    for j in range(i - 1, -1, -1):
        if x.at[j][0] < n - 1:
            break
        if x.at[j][0] == n - 1 and x.w[j] in ALIASES["places"]:
            prev.append(ALIASES["places"][x.w[j]])
    tests["decimal"] = "1234" in "".join(prev[::-1])
    return [t for t, v in tests.items() if v]


def openings(x):
    w = x.w
    for ps, s, cs, p, h in utterances(w):
        if p not in ("you", "he") or not s.startswith("LD") or cs[0] != "و":
            continue
        a, b = ps[:2]
        if w[b + 1 : b + 2] != ["ثم"]:
            continue
        tail = w[b + 2 : b + 9]
        next_two = tuple(collapse(tail)[:2])
        prefix = tuple(collapse(w[max(0, a - 18) : a])[-6:])
        expected = (follow(w, a)[2], head(w[a]))
        suffix = follow(w, b + 2, False) if len(w) > b + 2 else None
        ok = bool(suffix and w[b + 2] == expected[0] and suffix[2] == expected[1])
        label = (
            "return"
            if next_two == ("اليه", "ترجعون")
            else "raise"
            if any("بعث" in z for z in next_two)
            else "-"
            if ok
            else "inspect"
        )
        local = collapse(w[max(0, a - 36) : a]) + ["#"] + collapse(w[min(len(w), b + 2) : b + 40])
        yield dict(
            key=x.key,
            fam=FAMILY.get(x.key, x.key),
            loc=x.loc(a),
            person=p,
            preceding=prefix,
            actual=next_two,
            expected=expected,
            correct=int(ok),
            tag=label,
            indicators={k: cues(x, a, k) for k in (15, 40, 80)},
            window=local,
            witness=short_hash(local),
            paragraph=int(x.at[a][0] == x.at[ps[-1]][0]),
        )


def predict(query, train):
    s = query["preceding"]
    v = query["person"]
    for size in range(min(6, len(s)), -1, -1):
        t = defaultdict(set)
        for sample in train:
            if sample["person"] != v or (size and sample["preceding"][-size:] != s[-size:]):
                continue
            t[sample["actual"]].add(sample["fam"])
        if len(set().union(*t.values())) < 3:
            continue
        ranked = Counter({z: len(a) for z, a in t.items()}).most_common()
        if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
            continue
        return size, ranked[0][0], ranked[0][1]
    return -1, (), 0


def common(left, right):
    i = left.index("#")
    j = right.index("#")

    def agree(a, b):
        n = 0
        for x, y in zip(a, b):
            if x != y:
                break
            n += 1
        return n

    return agree(left[:i][::-1], right[:j][::-1]), agree(left[i + 1 :], right[j + 1 :])


def main(collection, volumes):
    data = [r for x in works(collection) for r in openings(x)]
    train = [r for r in data if r["key"].startswith("BB")]
    scores = defaultdict(Counter)
    rows, check = [], []
    for row in data:
        who = row["key"][:2]
        suffix, choice, support = predict(row, train) if who == "BH" else ("", (), 0)
        for k, flags in row["indicators"].items():
            for flag in ["all", *flags]:
                scores[who + "/" + str(k) + "/" + flag][str(row["correct"])] += 1
        rows.append(
            [
                row["key"],
                row["fam"],
                row["loc"],
                row["person"],
                row["correct"],
                row["tag"],
                " ".join(row["actual"]),
                suffix,
                " ".join(choice),
                support,
                int(row["actual"] == choice) if choice else "",
                row["witness"],
                row["paragraph"],
                *[" ".join(row["indicators"][k]) for k in (15, 40, 80)],
            ]
        )
    for x in brl(volumes):
        for r in openings(x):
            # PI material includes earlier pages, Báb and BH. Preserve
            # ties. Exact publication identity must be checked manually.
            choices = []
            for u in data:
                if u["person"] != r["person"]:
                    continue
                left, right = common(r["window"], u["window"])
                choices.append((left + right, left, right, u["key"], u["loc"]))
            best = max(choices)
            ties = [s[3] + "/" + s[4] for s in choices if s[0] == best[0]]
            check.append(
                [
                    x.key,
                    r["loc"],
                    r["person"],
                    r["correct"],
                    " ".join(r["actual"]),
                    *best[:3],
                    " ".join(ties),
                ]
            )
    table(
        "predictions.csv",
        "id family position person correct class actual suffix predicted support lexical_match hash same_paragraph cue15 cue40 cue80",
        rows,
    )
    table("official.csv", "volume position person correct actual both left right best", check)
    save("forecast.json", scores)
    print(len(rows), len(check))


if __name__ == "__main__":
    main(*sys.argv[1:])
