"""Score the two readers' lists.

python3 score.py meanings   writes meanings.csv: every distinct meaning, alphabetical, without its letter or place.
                            The rank column is then filled in by hand (blank = no rank).
python3 score.py            needs the filled meanings.csv; writes units.csv, places.csv and result.json.
"""
import csv
import itertools
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "letter-meanings"))
from extract import plain

KNOWN = {("BH00020", "40"), ("BH00020", "41"), ("BB00008", "6")}


def norm(text):
    return " ".join(w for w in (plain(x) for x in str(text).split()) if w)


def read(k):
    rows = [json.loads(line) for line in open(HERE / f"read-{k}.jsonl", encoding="utf-8") if line.strip()]
    return [r for r in rows if "letters" in r], [r for r in rows if "place" in r]


def agreeing(ranks):
    """Pairs of letters with different ranks: (higher rank first, lower rank first)."""
    pairs = [(a, b) for a, b in itertools.combinations(ranks, 2) if a != b]
    return sum(a < b for a, b in pairs), sum(a > b for a, b in pairs)


def spread(ranks):
    n = Counter(agreeing(p)[0] for p in itertools.permutations(ranks))
    total = sum(n.values())
    return {k: Fraction(v, total) for k, v in n.items()}


def test(units):
    units = [u for u in units if len(set(u)) > 1]
    dist = {0: Fraction(1)}
    for u in units:
        new = Counter()
        for a, p in dist.items():
            for b, q in spread(u).items():
                new[a + b] += p * q
        dist = new
    good = sum(agreeing(u)[0] for u in units)
    bad = sum(agreeing(u)[1] for u in units)
    p = float(sum(v for k, v in dist.items() if k >= good))
    return {"units": len(units), "agree": good, "reversed": bad, "p": round(p, 5), "best_p": float(dist[max(dist)]),
            "chance": float(sum(k * v for k, v in dist.items()))}


def main():
    (w1, p1), (w2, p2) = read(1), read(2)
    if sys.argv[1:] == ["meanings"]:
        found = sorted({norm(m) for r in w1 + w2 for _, m in r["letters"]})
        with open(HERE / "meanings.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([["meaning", "rank"]] + [[m, ""] for m in found])
        print(len(found), "distinct meanings")
        return
    place = {r["id"]: r for r in csv.DictReader(open(HERE / "passages.csv", encoding="utf-8"))}
    rank = {r["meaning"]: int(r["rank"]) for r in csv.DictReader(open(HERE / "meanings.csv", encoding="utf-8"))
            if r["rank"]}

    def ranked(row):
        out, seen = [], Counter()
        for l, m in row["letters"]:
            l = norm(l)
            seen[l] += 1
            out.append((l, seen[l], rank.get(norm(m))))
        return [x for x in out if x[2]]

    both, either, order_differs = [], [], []
    for r in w1:
        a = ranked(r)
        best = []
        for s in w2:
            if s["id"] == r["id"]:
                b = ranked(s)
                common = [x for x in a if x in b]
                if len(common) > len(best):
                    best, other = common, [x for x in b if x in a]
        if len(best) > 1:
            (both if best == other else order_differs).append((r["id"], r["word"], best, r.get("quote", "")))
    for rows in (w1, w2):
        either += [(r["id"], r["word"], ranked(r), r.get("quote", "")) for r in rows]

    def units(rows):
        out, seen = [], set()
        rows = sorted(rows, key=lambda x: (place[x[0]]["text"], int(place[x[0]]["paragraph"]), int(place[x[0]]["word"])))
        for id_, word, got, quote in rows:
            p = place[id_]
            key = (p["text"], norm(word) if norm(word) else "".join(x[0] for x in got))
            if key in seen or len({x[2] for x in got}) < 2:
                continue
            seen.add(key)
            known = (p["text"], p["paragraph"]) in KNOWN
            out.append({"author": p["author"], "text": p["text"], "paragraph": p["paragraph"], "id": id_, "word": word,
                        "letters": " ".join(x[0] for x in got), "ranks": [x[2] for x in got],
                        "known": "yes" if known else "", "quote": quote})
        return out

    result = {"readers": {"words": [len(w1), len(w2)], "places": [len(p1), len(p2)]},
              "order_differs": [list(map(str, x[:2])) for x in order_differs]}
    main_units = units(both)
    for name, us in (("both", main_units), ("either", units(either))):
        for author in ("BB", "BH"):
            use = [u["ranks"] for u in us if u["author"] == author and not u["known"]]
            result[f"{name} {author}"] = test(use)
            swap = [[r for r in u if r != 4] for u in use]
            result[f"{name} {author} without Fatimah"] = test(swap)
    ps = sorted((result[f"both {a}"]["p"], a) for a in ("BB", "BH"))
    result["holm"] = {ps[0][1]: min(1, 2 * ps[0][0]), ps[1][1]: min(1, max(2 * ps[0][0], ps[1][0]))}
    with open(HERE / "units.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["author", "text", "paragraph", "id", "word", "letters", "ranks", "agree", "reversed", "known",
                               "quote"], lineterminator="\n")
        w.writeheader()
        for u in main_units:
            good, bad = agreeing(u["ranks"])
            w.writerow({**u, "ranks": " ".join(map(str, u["ranks"])), "agree": good, "reversed": bad})
    with open(HERE / "places.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "author", "text", "paragraph", "reader 1", "reader 2", "quote"])
        one, two = {r["id"]: r for r in p1}, {r["id"]: r for r in p2}
        for i in sorted(set(one) | set(two)):
            p = place[i]
            q = (one.get(i) or two.get(i)).get("quote", "")
            w.writerow([i, p["author"], p["text"], p["paragraph"], one.get(i, {}).get("place", ""),
                        two.get(i, {}).get("place", ""), q])
    result["places_both"] = len(set(one) & set(two))
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
