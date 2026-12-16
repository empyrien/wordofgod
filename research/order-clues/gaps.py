"""Collect all exact contextual replacements, no semantic expansion."""

from stage import read
from collections import defaultdict
from pathlib import Path
import json, sys


def spans(rows, source, size):
    for h in source["pairs"]:
        if h["gap"] > 8:
            continue
        k, n = h["pin"], h["paragraph"]
        w = rows[k, n]
        x = h["slot1"] - 1
        y = h["slot2"] - 1 + len(h["word2"].split())
        if x < 1:
            continue
        options = [x]
        if w[x - 1] == "حروف":
            options.append(x - 1)
            if x >= 2 and w[x - 2] == "ذات":
                options.append(x - 2)
        for a in options:
            if a >= size and len(w) - y >= size:
                yield dict(
                    pin=k,
                    para=n,
                    at=a + 1,
                    words=" ".join(w[a:y]),
                    forecast=h["prediction"],
                    before=tuple(w[a - size : a]),
                    after=tuple(w[y : y + size]),
                    alternatives=[],
                )


def compare(cache, source):
    pins = {(r["pin"], r["paragraph"]) for r in source["pairs"]}
    rows = {(k, n): t.split() for k, n, t in read(cache) if (k, n) in pins}
    q = {s: list(spans(rows, source, s)) for s in (2, 3)}
    pre = {2: defaultdict(list), 3: defaultdict(list)}
    terminals = set()
    for size, queries in q.items():
        for r in queries:
            pre[size][r["before"]].append(r)
            terminals.add(r["before"][-1])
    for k, n, t in read(cache):
        w = t.split()
        for j, s in enumerate(w, 1):
            if s not in terminals:
                continue
            for size in [2, 3]:
                if j < size:
                    continue
                for r in pre[size].get(tuple(w[j - size : j]), []):
                    for e in range(j + 1, min(j + 8, len(w) - size) + 1):
                        if tuple(w[e : e + size]) != r["after"]:
                            continue
                        alt = " ".join(w[j:e])
                        if alt == r["words"]:
                            continue
                        r["alternatives"].append([k, n, j + 1, alt])
    for size, qs in q.items():
        for r in qs:
            # Keep every location. The local routine can reconstruct the
            # full alternatives, but do not redistribute incidental phrases.
            r["span_length"] = len(r["words"].split())
            del r["before"], r["after"], r["words"]
            for a in r["alternatives"]:
                s = a.pop()
                label = (
                    s
                    if s
                    in (
                        "السبع",
                        "عليا",
                        "عليا قبل محمد",
                        "عليا قبل نبيل",
                        "علي محمد",
                        "محمد علي",
                        "من يظهره الله",
                    )
                    else None
                )
                a.extend([len(s.split()), label])
    return q


if __name__ == "__main__":
    q = compare(sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding="utf8")))
    Path(sys.argv[3]).write_text(
        json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
