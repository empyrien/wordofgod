"""Freeze ordered numerical forecasts separately from checking the rest of the collection."""

from hashlib import sha256
import sys
from pathlib import Path
from collections import defaultdict, Counter
from circle_text import quran, conjunctions
from two_totals import prefix, tracks, filtered
from number_lookup import write
from positions import val
from stage import read
from paired import C1, C2

OMIT = {"BH00075", "BH02611"}
FLAGS = ("mizan", "hisab", "broad", "grammar", "following")
FORMULA = C1 + " " + C2


def bank_from(full):
    return filtered(full, tracks(full, False), "end")


def flags(w, j, endings):
    x = w[j : j + 7]
    f = set()
    if x[0] == "بميزان":
        f.add("mizan")
    if set(x) & {"حساب", "وحساب", "بحساب", "الحساب"}:
        f.add("hisab")
    if any(t in u for t in ("ميزان", "حساب", "عدد", "قدر") for u in x[:2]):
        f.add("broad")
    if (
        j
        and w[j - 1] == "را"
        and j + 8 < len(w)
        and len(w[j + 7]) > 1
        and w[j + 7].startswith("و")
        and w[j + 8] == "را"
    ):
        f.add("grammar")
    for k in range(j + 7, min(len(w), j + 15)):
        if any(w[k : k + len(h)] == h for h in endings.get(w[k], ())):
            f.add("following")
            break
    return f


def questions(cache, bank):
    endings = defaultdict(list)
    for text in bank:
        endings[text.split()[0]].append(text.split())
    rows = {}
    for k, n, t in read(cache):
        if k[:2] != "BH" or k in OMIT:
            continue
        w = conjunctions(t).split()
        size = sum(map(len, w[:6]))
        for j in range(len(w) - 6):
            size += len(w[j + 6])
            if size == 30 and all(val(s) > 0 for s in w[j : j + 7]):
                x = " ".join(w[j : j + 7])
                ids = flags(w, j, endings)
                row = rows.setdefault(x, [[k, n, j + 1], set()])
                row[1].update(ids)
            size -= len(w[j])
    return rows


def solve(rows, bank):
    first = defaultdict(list)
    last = defaultdict(list)
    for text in bank:
        total = val(text.replace(" ", ""))
        first[prefix(text)].append((total, text))
        last[total].append(text)
    for x, (where, labels) in rows.items():
        p = prefix(x)
        t = val(x.replace(" ", ""))
        possible = [(a, b) for n, a in first.get(p, []) for b in last.get(t - n, [])]
        yield x, where, labels, p, t, possible


def ref(positions):
    r, j, stop, cut = positions[0]
    assert cut == 0
    return r + "." + str(j)


def encode(where, labels, p, t, a, b):
    fields = (*map(str, where), ",".join(sorted(labels)) or "-", str(p), str(t), a, b)
    return "\t".join(fields) + "\n"


def call(cache, simple, private):
    q = quran(simple, "simple")
    bank = bank_from(q)
    rows = questions(cache, bank)
    assert len(bank) == 1144
    c = defaultdict(Counter)
    seen = defaultdict(set)
    subset = []
    with open(private, "w", encoding="utf8", newline="") as f:
        for _, where, labels, p, t, pairs in solve(rows, bank):
            for label in sorted({"all"} | labels):
                counts = c[label]
                counts["windows"] += 1
                counts["some"] += int(bool(pairs))
                counts["unique"] += int(len(pairs) == 1)
            if len(pairs) != 1:
                continue
            a, b = pairs[0]
            for label in sorted({"all"} | labels):
                seen[label].add((a, b))
            first, second = ref(bank[a]), ref(bank[b])
            record = encode(where, labels, p, t, first, second)
            f.write(record)
            if labels:
                subset.append(record.strip().split("\t"))
    for k, rows in seen.items():
        c[k]["distinct_pairs"] = len(rows)
    return dict(
        rows=c,
        file_sha256=sha256(Path(private).read_bytes()).hexdigest(),
        fields="pin paragraph first_token flags prefix total first_ref second_ref".split(),
        with_flags=subset,
    )


if __name__ == "__main__":
    write(call(*sys.argv[1:4]), sys.argv[4])
