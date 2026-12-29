"""Make the sheet for judging proposed sources among decoys, or score it. Written after the result was known.

Usage: python3 sources.py COLLECTION --write FOLDER    (sources.txt, sources-key.csv)
       python3 sources.py COLLECTION                   (sayings.csv and sources.json from judge-1.csv and judge-2.csv)
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import after  # repairs the Persian letters
import extract
import match

H = match.HERE


def rows(name):
    return list(csv.DictReader(open(H / name, encoding="utf-8")))


def main():
    groups, R = json.loads((H / "groups.json").read_text()), {r["id"]: r for r in rows("after.csv")}
    found = defaultdict(list)
    for r in rows("proposed.csv"):
        if r["match"] != "NONE":
            found[r["saying"]].append(r)
    if "--write" in sys.argv:
        rng = random.Random(20261216)
        paras = {pin: extract.inventory.paragraphs(raw) for pin, _, raw in extract.inventory.records(Path(sys.argv[1]), "BB")}

        def passage(r):
            words = extract.text.bare(paras[r["pin"]][int(r["paragraph"]) - 1]).replace("‌", "").split()
            q, k = r["quote"].translate(after.REPAIR).split(), max
            at = k(range(len(words)), key=lambda i: sum(a == b for a, b in zip(words[i:i + len(q)], q)))
            return " ".join(words[max(0, at - 15):at + len(q) + 15])
        first = {s: f[0] for s, f in found.items()}
        bag = {s: set(extract.keyed(" ".join(R[i]["text"] for i in groups[s]).split())) | set(passage(first[s]).split() if s in first else []) for s in groups}
        key, order = [], sorted(groups)
        rng.shuffle(order)
        with open(Path(sys.argv[-1]) / "sources.txt", "w", encoding="utf-8") as f:
            for s in order:
                mine = [("proposed", s, r) for r in found[s][:2]]
                places = {(r["pin"], r["paragraph"]) for r in found[s]}
                others = sorted((t for t in first if t != s and (first[t]["pin"], first[t]["paragraph"]) not in places), key=lambda t: -len(bag[s] & bag[t]) / len(bag[t]) ** .5)
                mine += [("decoy", t, first[t]) for t in rng.sample(others[:8], 4 - len(mine))]
                rng.shuffle(mine)
                forms = sorted((R[i]["text"] for i in groups[s]), key=len, reverse=True)[:3]
                f.write(f"{s}\n" + "".join(f"  saying: {t}\n" for t in forms))
                for letter, (kind, t, r) in zip("abcd", mine):
                    f.write(f"  {letter}. {passage(r)}\n")
                    key.append(dict(saying=s, passage=letter, kind=kind, of=t, pin=r["pin"], paragraph=r["paragraph"], finder=r["match"] if kind == "proposed" else ""))
                f.write("\n")
        with open(H / "sources-key.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, list(key[0]))
            w.writeheader()
            w.writerows(key)
        return
    J = [{(r["saying"], r["passage"]): r["code"] for r in rows(f"judge-{i}.csv")} for i in (1, 2)]
    speech = [{r["id"]: r["code"] for r in rows(f"kind-{i}.csv")} for i in (1, 2)]
    rank = {"0": 0, "R": 1, "T": 2, "W": 3}
    count, best = {"proposed": Counter(), "decoy": Counter()}, defaultdict(lambda: (-1, None, ""))
    for k in rows("sources-key.csv"):
        a, b = (j[k["saying"], k["passage"]] for j in J)
        count[k["kind"]][" ".join(sorted((a, b), key=lambda c: -rank[c]))] += 1
        low = min(rank[a], rank[b]) * 10 + rank[a] + rank[b]
        if low > best[k["saying"]][0]:
            best[k["saying"]] = (low, k, a + b)
    out = []
    for s, ids in sorted(groups.items()):
        low, k, codes = best[s]
        lowest = low // 10
        out.append(dict(saying=s, places=len(ids), texts=len({R[i]["pin"] for i in ids}), language="/".join(sorted({R[i]["language"] for i in ids})),
                        source={3: "same words", 2: "same thought"}.get(lowest, "one reader only" if low % 10 >= 3 and "T" in codes + "" or "W" in codes else "none"),
                        place=f"{k['pin']} ¶{k['paragraph']}" if lowest >= 2 or "T" in codes or "W" in codes else "", codes=codes,
                        earlier_saying=all(x[i] == "E" for x in speech for i in ids), ids=" ".join(ids), wording=max((R[i]["text"] for i in ids), key=len)))
    with open(H / "sayings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    res = dict(sayings=len(out), by_source=dict(Counter(r["source"] for r in out)), places_by_source={c: sum(r["places"] for r in out if r["source"] == c) for c in sorted({r["source"] for r in out})},
               passages={k: dict(v) for k, v in count.items()}, agreement=round(sum(J[0][k] == J[1][k] for k in J[0]) / len(J[0]), 3),
               speeches=sorted(i for i in speech[0] if speech[0][i] == speech[1][i] == "S"))
    (H / "sources.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    for r in out:
        print(r["saying"], r["places"], r["source"], r["codes"], r["place"], r["wording"][:60])


if __name__ == "__main__":
    main()
