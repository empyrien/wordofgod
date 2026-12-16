"""Compare frozen outputs with whole word runs, including across adjacent paragraphs."""

from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import sys
from next_prayers import bank_from, ref, OMIT, FORMULA
from circle_text import conjunctions, quran
from boundaries import works
from number_lookup import write

LOCK = "e942777a11b138fb5eff5f78a1ef3e6f0d488f8d7015ebf79cf27c3e08bfff31"


def contiguous(q, bank):
    out = set()
    for r, w in q.items():
        c, v = map(int, r.split("."))
        following = q.get(str(c) + "." + str(v + 1))
        if following is None:
            continue
        t = " ".join(following)
        if t not in bank:
            continue
        for i in range(len(w)):
            s = " ".join(w[i:])
            if s in bank:
                out.add((s, t))
    return out


def analyze(cache, extra, simple, other, calls, proof):
    assert sha256(Path(calls).read_bytes()).hexdigest() == LOCK
    q = quran(simple, "simple")
    bank = bank_from(q)
    lookup = {ref(h): s for s, h in bank.items()}
    forecasts = defaultdict(list)
    for r in Path(calls).read_text(encoding="utf8").splitlines():
        k, p, j, labels, t, x, a, b = r.split("\t")
        forecasts[lookup[a], lookup[b]].append([k, int(p), int(j), labels])
    assert len(forecasts) == 32996
    direct = contiguous(q, bank)
    first = {s.split()[0] for s in bank}
    found = defaultdict(lambda: defaultdict(set))
    contact = defaultdict(lambda: defaultdict(list))
    tracker = [None, None, [], {}]
    for k, i, t in works(cache, extra, other):
        if k in OMIT or k == "BB00032":
            continue
        a = k[:2]
        w = conjunctions(t).split()
        left = {}
        for j, u in enumerate(w):
            if u not in first:
                continue
            size = 0
            for stop in range(j, len(w)):
                size += len(w[stop])
                if size >= 19:
                    break
            if size != 19:
                continue
            s = " ".join(w[j : stop + 1])
            if s in bank:
                left[j] = (stop + 1, s)
                found[a][s].add(k)
        for j, (end, s1) in left.items():
            if end in left:
                s2 = left[end][1]
                contact[a][s1, s2].append([k, i, j + 1, False])
        prev, n, u, d = tracker
        if prev == k and n + 1 == i and 0 in left:
            for j, (end, s1) in d.items():
                if end == len(u):
                    contact[a][s1, left[0][1]].append([k, n, j + 1, True])
        tracker = k, i, w, left
    out = {}
    for a in ["BB", "BH", "AB", "JA"]:
        coll = contact[a]
        matched = []
        bylabel = defaultdict(Counter)
        for (u, v), spans in forecasts.items():
            labels = {"all"}
            for k, p, j, tag in spans:
                if tag != "-":
                    labels.update(tag.split(","))
            par = coll.get((u, v), [])
            rev = coll.get((v, u), [])
            allowed = " ".join((u, v)) != FORMULA and (u, v) not in direct
            if par or rev:
                item = dict(
                    pair=[ref(bank[u]), ref(bank[v])],
                    source=spans,
                    forward=par,
                    reverse=rev,
                    same_as_discovery=" ".join((u, v)) == FORMULA,
                    consecutive=(u, v) in direct,
                    reverse_consecutive=(v, u) in direct,
                )
                matched.append(item)
                if proof:
                    print(a, item, u, v, file=proof)
            for label in sorted(labels):
                c = bylabel[label]
                c["distinct"] += 1
                c["first"] += int(u in found[a])
                c["second"] += int(v in found[a])
                c["both_anywhere"] += int(u in found[a] and v in found[a])
                c["both_in_a_record"] += int(
                    not found[a].get(u, set()).isdisjoint(found[a].get(v, set()))
                )
                c["forward"] += int(any(not r[-1] for r in par))
                c["survives"] += int(allowed and any(not r[-1] for r in par))
                c["across"] += int(any(r[-1] for r in par))
                c["reverse"] += int(any(not r[-1] for r in rev))
        out[a] = dict(
            halves=len(found[a]),
            unique_pairs=len(coll),
            non_consecutive=sum(t not in direct for t in coll),
            by_label=bylabel,
            matched=matched,
        )
        if proof:
            for key, loc in coll.items():
                if key not in direct:
                    print("bank", a, " | ".join(key), loc[:2], file=proof)
    return dict(lock=LOCK, n_consecutive=len(direct), corpora=out)


if __name__ == "__main__":
    proof = open(sys.argv[7], "w", encoding="utf8") if len(sys.argv) > 7 else None
    write(analyze(*sys.argv[1:6], proof), sys.argv[6])
    if proof:
        proof.close()
