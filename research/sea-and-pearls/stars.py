"""Predictions for other stars and counts of full sets of three. See stars-plan.md."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from itertools import chain, groupby, combinations
import json
import csv
from exchange import emit
from compare import HERE, paragraphs, works, brl
from sources import commentary, pack
from triangles import TERMS, triangles, find_all

RULE = {
    "البرهان": "و انزلنا",
    "العرفان": "طوبي لمن عرف",
    "البيان": "طوبي لمن شهد",
    "الايقان": "طوبي لمن ايقن",
    "الحكمة": "و التبيان",
}
LUMINOUS = {"بنجوم", "بكواكب", "بمصابيح"}


def records(volumes, collection):
    yield from chain(brl(volumes), works(collection))
    for k, g in groupby(commentary.make(collection), lambda t: t[0]):
        yield pack(k, ((n, w) for _, n, w in g))


def known():
    old = set()
    previous = set()
    with (HERE / "sky.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["exposed"] == "1" and r["panel"] == "BH":
                old.add(r["id"])
            if r["a"] == "سماء":
                previous.add((r["id"], int(r["paragraph"]), int(r["position"])))
    with (HERE / "reciprocals.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["panel"] == "BH" and r["a"] == "سماء" and r["b"] == "بانجم":
                for ref in (r["xy"] + " " + r["yx"]).split():
                    old.add(ref.partition(":")[0])
    assert len(old) == 18
    return old, previous


def kind(a, b):
    if a == "سماء":
        if b == "بانجم":
            return "main"
        if b in LUMINOUS:
            return "alternate"
    elif len(a) >= 3 and not a.startswith("ال") and b == "بانجم":
        return "head"
    return ""


def collect(volumes, collection):
    exposed, previous = known()
    seen = set()
    rows = []
    next_counts = defaultdict(Counter)
    old_records = exposed | {k for k, _, _ in previous}
    counts = Counter()
    for x in records(volumes, collection):
        k = x.key
        p = "BRL" if k[0].islower() else k[:2]
        counts[p] += 1
        offset = 0
        for n, w in paragraphs(x):
            if not LUMINOUS.isdisjoint(w) or "بانجم" in w or "سماء" in w:
                for i in range(len(w) - 3):
                    a, first_term, b, r = w[i : i + 4]
                    case = kind(a, b)
                    idx = (k, n, i + 1)
                    if not case and idx not in previous:
                        continue
                    t = offset + i
                    # Intersect a 12-word span with at least three of the four words.
                    shared = {
                        tuple(x.w[j : j + 12])
                        for j in range(max(t - 9, 0), min(t + 1, len(x.w) - 12) + 1)
                    }
                    if idx in previous or (
                        p == "BH"
                        and case == "main"
                        and first_term in TERMS
                        and r in TERMS
                    ):
                        seen.update(shared)
                    if not case:
                        continue
                    then = x.w[t + 4 : t + 7]
                    rows.append(
                        dict(
                            panel=p,
                            id=k,
                            paragraph=n,
                            start=i + 1,
                            kind=case,
                            a=a,
                            x=first_term,
                            b=b,
                            y=r,
                            known_work=int(k in exposed),
                            known_position=int(idx in previous),
                            focal=int(
                                p == "BH"
                                and case == "main"
                                and first_term in TERMS
                                and r in TERMS
                            ),
                            previous=" ".join(w[max(0, i - 2) : i]),
                            after=" ".join(then),
                            shared=shared,
                            sequence=x.w[max(0, t - 4) : t + 12],
                            crosses=int(i + 4 + len(RULE.get(r, "").split()) > len(w)),
                            guess=RULE.get(r, ""),
                            first="",
                            two="",
                            exact="",
                            split="",
                            x_match="",
                            base="",
                            base_first="",
                            base_match="",
                        )
                    )
            offset += len(w)
        if p == "BH" and k not in old_records:
            for i, r in enumerate(x.w[:-1]):
                if r in RULE:
                    next_counts[k, r].update([tuple(x.w[i + 1 : i + 4])])
    for r in rows:
        r["common"] = int(not seen.isdisjoint(r.pop("shared")))
    return rows, next_counts, old_records, counts


def base_mode(c):
    return min(c, key=lambda t: (-c[t], t)) if c else ()


def score(rows, next_counts, old_records):
    taken = set()
    for r in rows:
        reason = ""
        idx = (r["id"], r["kind"])
        if r["known_work"]:
            reason = "exposed_record"
        elif r["known_position"]:
            reason = "exposed_phrase"
        elif r["common"]:
            reason = "overlap"
        elif not r["guess"]:
            reason = "no_rule"
        elif not r["after"]:
            reason = "end"
        elif idx in taken:
            reason = "additional"
        else:
            taken.add(idx)
        r["omission"] = reason
    exclude = old_records | {
        r["id"] for r in rows if not r["omission"] and r["panel"] == "BH"
    }
    single = defaultdict(Counter)
    full = defaultdict(Counter)
    for (k, y), c in next_counts.items():
        if k in exclude:
            continue
        n = len(RULE[y].split())
        for seq, count in c.items():
            single[y][seq[0]] += count
            if len(seq) >= n:
                full[y][seq[:n]] += count
    for r in rows:
        if r["omission"]:
            continue
        want = r["guess"].split()
        got = r["after"].split()
        altered = ["و", "التبيان", *got[1:]] if got[:1] == ["والتبيان"] else got
        r.update(
            first=int(got[0] == want[0]),
            two=int(got[:2] == want[:2]),
            exact=int(got[: len(want)] == want),
            split=int(altered[: len(want)] == want),
        )
        if r["x"] in RULE:
            other = RULE[r["x"]].split()
            r["x_match"] = int(got[: len(other)] == other)
        if r["panel"] == "BH":
            high = base_mode(full[r["y"]])
            if high:
                r.update(
                    base=" ".join(high),
                    base_first=int(base_mode(single[r["y"]]) == got[0]),
                    base_match=int(list(high) == got[: len(want)]),
                )
    scores = {}
    for p in ("BRL", "BB", "BH", "AB"):
        for level in ("main", "alternate", "head"):
            part = [r for r in rows if r["panel"] == p and r["kind"] == level]
            chosen = [r for r in part if not r["omission"]]
            select = [r for r in chosen if r["x_match"] != ""]
            metrics = {
                key: sum(r[key] for r in chosen if r[key] != "")
                for key in (
                    "first",
                    "two",
                    "exact",
                    "split",
                    "base_first",
                    "base_match",
                )
            }
            scores[p + "-" + level] = dict(
                total=len(part),
                records=len({r["id"] for r in part}),
                omissions=dict(Counter(r["omission"] for r in part if r["omission"])),
                trials=len(chosen),
                full_types=sorted({r["guess"] for r in chosen if r["exact"]}),
                base_n=sum(bool(r["base"]) for r in chosen),
                x_vs_y=[
                    len(select),
                    sum(r["x_match"] for r in select),
                    sum(r["exact"] for r in select),
                ],
                triples=find_all({(r["x"], r["y"]) for r in part})
                if level == "main"
                else [],
                **metrics,
            )
    return scores


def fixed_context(rows):
    out = []
    for a, b in combinations((r for r in rows if r["focal"]), 2):
        x, y = a["sequence"], b["sequence"]
        common = max(
            [
                k
                for k in range(1, 17)
                if any(
                    x[i : i + k] == y[j : j + k]
                    for i in range(len(x) - k + 1)
                    for j in range(len(y) - k + 1)
                )
            ],
            default=0,
        )
        if common >= 3:
            out.append([a["id"], b["id"], common])
    return out


def run(volumes, collection, dest):
    data, followers, old, counts = collect(volumes, collection)
    cont = score(data, followers, old)
    identical = fixed_context(data)
    for row in data:
        row.pop("sequence")
    dest.mkdir(exist_ok=True, parents=True)
    emit(dest, "stars", data)
    print(cont["BH-main"], flush=True)
    tri = triangles(data, HERE)
    print(tri["ten"], tri["all"])
    summary = dict(
        sources=counts, sets=tri, continuations=cont, shared_lengths=identical
    )
    (dest / "stars.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("volumes", type=Path)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.volumes, args.collection, args.out)
