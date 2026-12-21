"""Audit the recorded quotation clause by clause, including word-boundary losses."""

from collections import defaultdict
import sys
from araf_clauses import edit
from araf_quotes import Q, spans, texts, wider, fused
from intact_spans import save
from number_lookup import write
from three_ends import positions

BOUNDARY = (0, 8, 11, 15, 18, 21, 24)
KEY = ("opening", "A", "E", "B", "C", "D")


def findwords(pin, keys, stream, ps, ns):
    needles = defaultdict(list)
    for k, seq in keys.items():
        needles[seq[0]].append((k, seq))
    for j, t in enumerate(stream):
        for k, pat in needles.get(t, ()):
            if stream[j : j + len(pat)] == pat:
                yield dict(
                    key=k, pin=pin, at=j + 1, local=positions(ps, ns, (j, j + len(pat) - 1))
                )


def compare(path):
    quotes = spans(path[0])
    target = {
        "BB00078": ("prior_94", 11, 82),
        "BB00001": ("prior_33", 561, 18),
        "BB00080": ("quote", 20, 23),
    }
    res = {}
    detail = defaultdict(list)
    parts = {k: Q[i:j] for k, i, j in zip(KEY, BOUNDARY, BOUNDARY[1:])}
    variants = [parts, {k: wider(q) for k, q in parts.items()}]
    for pin, ns, streams in texts(path):
        w, ps = streams[0]
        for label, variant, (x, px) in zip(("plain", "wide"), variants, streams):
            detail[pin[:2] + "/" + label] += list(findwords(pin, variant, x, px, ns))
        detail[pin[:2] + "/letters"] += list(fused(w, ps, ns, pin, parts))
        if pin not in target:
            continue
        key, para, n = target[pin]
        start = ps[ns.index(para)]
        seq = w[start : start + n]
        q = quotes[key]
        res[key] = dict(
            pin=pin,
            local=positions(ps, ns, (start, start + n - 1)),
            lengths=[len(q), len(seq)],
            edits=edit(q, seq, True),
            joined_letters_same="".join(q) == "".join(seq),
            minus_standalone_hamza="".join(q).replace("ٴ", "") == "".join(seq).replace("ٴ", ""),
        )
    summary = {
        k: {
            s: dict(
                n=sum(r["key"] == s for r in v),
                pins=len(set(r["pin"] for r in v if r["key"] == s)),
                source80=[r["local"] for r in v if r["key"] == s and r["pin"] == "BB00080"],
            )
            for s in KEY
        }
        for k, v in detail.items()
    }
    assert all(len(z["source80"]) for z in summary["BB/letters"].values())
    assert not summary["BB/plain"]["E"]["source80"]
    assert res["prior_33"]["minus_standalone_hamza"] and res["quote"]["joined_letters_same"]
    return dict(near=res, clauses=summary), detail


if __name__ == "__main__":
    results, ledger = compare(sys.argv[1:4])
    save(ledger, sys.argv[4])
    write(results, sys.argv[5])
