"""Retrospective grammar check from the saved forecasts and the two PI releases.

Train each comparator only on OTHER BH works. Include all possible answers.
To repeat, run python3 agreement.py COLLECTION UPDATED in this directory.
"""

from collections import Counter, defaultdict
from pathlib import Path
import argparse

from gates import ONE, MANY, GATE, OPEN, FULL, mode
from sunset import FOLDER, saved_zip
from corpus import corpora


def read_rows(base, update):
    groups = defaultdict(list)
    for row, ans in zip(
        saved_zip(FOLDER / "gate-guesses.csv.gz"),
        saved_zip(FOLDER / "gate-answers.csv.gz"),
        strict=True,
    ):
        if (row["panel"], row["test"], row["known"]) == ("BH", "gate", "0"):
            assert (row["id"], row["at"]) == (ans["id"], ans["at"])
            groups[row["id"]].append(row | ans)
    out = []
    for _, k, ps, _ in corpora(base, update):
        for r in groups.pop(k, []):
            n, i = map(int, r["at"].split("."))
            i -= 1
            w = ps[n]
            assert w[i] == r["actual"] and w[i + 1] == r["cue"]
            assert (w[i + 2] if i + 2 < len(w) else "") == r["near"]
            left = tuple(w[max(0, i - 5) : i])
            right = tuple(w[i + 2 : i + 7])
            out.append(r | dict(pre=w[i - 1] if i else "", left=left, right=right))
    assert not groups and len(out) == 2261
    return sorted(out, key=lambda r: (r["id"], tuple(map(int, r["at"].split(".")))))


def train(rows, keys, omit_near=False):
    counts = defaultdict(Counter)
    own = defaultdict(Counter)
    similar = defaultdict(Counter)
    both = defaultdict(Counter)

    def group(r):
        # Equal four neighbours after blanking the verb, holding the noun fixed.
        return tuple(r[x] for x in keys), r["left"][-2:] + (r["cue"], r["near"])

    for r in rows:
        k, context = group(r)
        a, who = r["actual"], r["id"]
        counts[k][a] += 1
        own[k, who][a] += 1
        similar[k, context][a] += 1
        both[k, who, context][a] += 1
    for r in rows:
        k, context = group(r)
        who = r["id"]
        trainset = counts[k] - own[k, who]
        if omit_near:
            trainset -= similar[k, context] - both[k, who, context]
        yield mode(trainset)


def first(rows, field):
    seen = set()
    for r in rows:
        if r[field] not in seen:
            yield r
            seen.add(r[field])


def score(rows):
    checks = {
        "head": list(train(rows, ["cue"])),
        "post": list(train(rows, ["cue", "near"])),
        "before": list(train(rows, ["pre"])),
        "two": list(train(rows, ["pre", "cue"])),
        "three": list(train(rows, ["pre", "cue", "near"])),
        "unlike": list(train(rows, ["pre", "cue"], True)),
    }
    for i, r in enumerate(rows):
        r.update({n: t[i] for n, t in checks.items()})
        r["backoff"] = next(r[key] for key in ("three", "two", "head") if r[key] != "—")
        r["plain"] = next(r[key] for key in ("two", "head") if r[key] != "—")
    methods = [
        "model",
        "head",
        "post",
        "before",
        "two",
        "three",
        "backoff",
        "plain",
        "unlike",
    ]
    print("n", *methods)
    for name, part in (
        ("whole", rows),
        ("bi-hi", [r for r in rows if r["pre"] == "به"]),
        (
            "bi-hi-new-position",
            [r for r in rows if r["pre"] == "به" and not r["earlier"]],
        ),
        (
            "bi-hi-Arabic-work",
            [r for r in rows if r["pre"] == "به" and r["lang"] == "Ara"],
        ),
    ):
        for f in ("id", "mask", None):
            v = list(first(part, f)) if f else part
            print(
                len(v),
                *[sum(r[key] == r["actual"] for r in v) for key in methods],
                name,
                f or "all",
            )
        if name == "bi-hi":
            for h in GATE:
                v = [r for r in first(part, "id") if r["cue"] == h]
                print(h, Counter(r["actual"] for r in v))
                print(
                    "Agreement with number",
                    len(v),
                    *[sum(r[key] == r["model"] for r in v) for key in methods],
                )
    for r in rows:
        if r["id"] in {"BH00616", "BH05492"} and r["near"] == "العلم":
            print(
                r["id"],
                r["at"],
                " ".join(r["left"][-2:]),
                r["actual"],
                r["cue"],
                " ".join(r["right"][:4]),
            )
            print("Predictions", *[r[key] for key in methods])


def pairs(rows):
    # First singular and plural from different works for each frame.
    for m in range(1, 6):
        for n in range(1, 6):
            frame = defaultdict(lambda: defaultdict(list))
            for r in rows:
                if len(r["left"]) >= m and len(r["right"]) >= n:
                    frame[r["left"][-m:], r["right"][:n]][r["cue"]].append(r)
            matches = []
            for (left, r), hits in frame.items():
                pair = next(
                    (
                        (a, b)
                        for a in hits[ONE]
                        for b in hits[MANY]
                        if a["id"] != b["id"]
                    ),
                    None,
                )
                if pair:
                    a, b = pair
                    ans = a["actual"], b["actual"]
                    matches.append(
                        (
                            ans == (OPEN, FULL),
                            ans == (FULL, OPEN),
                            not a["earlier"] and not b["earlier"],
                        )
                    )
                    if m + n >= 6 and m == 2:
                        print(
                            "Frame",
                            m,
                            n,
                            " ".join(left),
                            "[ ]",
                            " ".join(r),
                            a["id"],
                            a["at"],
                            ans[0],
                            b["id"],
                            b["at"],
                            ans[1],
                        )
            print(
                "Widths",
                m,
                n,
                len(matches),
                sum(a for a, b, c in matches),
                sum(b for a, b, c in matches),
                sum(c for a, b, c in matches),
                sum(a and c for a, b, c in matches),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("updated", type=Path)
    opts = parser.parse_args()
    data = read_rows(opts.collection, opts.updated)
    score(data)
    pairs(data)
