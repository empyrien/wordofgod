"""Read only the forced omissions in two consecutive qualifying 57-word groups."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from blind import nums, pack, shuffled
from residue import OLDDIR
from sample_texts import table, tag, write, firsts, lang, paras, records, vocab


def intervals(record, delta=0):
    sizes = nums(record["cuts"])
    first = int(record["first"])
    blocks = []
    for j in range(3):
        a, b, v = sizes[j * 3 : j * 3 + 3]
        assert 6 <= a <= b <= 14 and v > 0 and v % 19 == 0
        index = first + j * 19 + delta
        blocks.append(tuple(range(index + a - 1, index + b)))
    return blocks


def options(record, ident):
    pieces = intervals(record)
    core = sum(pieces, ())
    own = {"main": core, "random": shuffled(core, ident), "reverse": sum(pieces[::-1], ())}
    for name, shift in [("minus", -1), ("plus", 1)]:
        own[name] = sum(intervals(record, shift), ())
    assert len({len(v) for v in own.values()}) == 1
    return own


def opportunity(raw, out, addrs):
    forms, amounts = vocab(raw)
    omit = {"BH00001", "BH02252", "BH00223", "BH00336"}
    omit.update(r["pin"] for name in ("targets", "pair-sites") for r in table(out, name))
    omit.update(
        r["target"]
        for name in ("first", "opus")
        for r in table(OLDDIR / (name + "-sample"), "targets")
    )
    usable = firsts(raw, "BH") - omit
    counts = Counter()
    for pin, family, _, ends, seq in records(raw, ("BH",)):
        if pin not in usable:
            continue
        for j, offset, part in paras(ends, seq):
            if len(part) < 57:
                continue
            label = lang([forms[i] for i in part])
            if label not in ("ar", "fa"):
                continue
            for idx in range(0, len(part) - 56, 57):
                addr = pin, offset + idx + 1
                counts[label, "groups"] += 1
                if addr in addrs:
                    counts[label, "hits"] += 1
                if idx + 114 > len(part):
                    continue
                counts[label, "pairs"] += 1
                if any(amounts[i] <= 0 for i in part[idx : idx + 114]):
                    continue
                counts[label, "usable"] += 1
                if addr in addrs:
                    counts[label, "first"] += 1
                    if (pin, addr[1] + 57) in addrs:
                        counts[label, "both"] += 1
    fields = "groups hits pairs usable first both"
    rows = [[label, *[counts[label, f] for f in fields.split()]] for label in ("ar", "fa")]
    write(out, "omission-opportunities", "lang " + fields, rows)
    assert sum(r[2] for r in rows) == len(addrs)
    return sum(r[-1] for r in rows)


def run(raw, out, private):
    by_addr = {(r["pin"], int(r["first"])): r for r in table(out, "residue-groups")}
    seen = {(r["pin"], int(r["first"])) for r in table(out, "residue-sample")}
    stable = {
        (r["pin"], int(r["first"]), r["rule"])
        for r in table(out, "residue-variants")
        if r["on_grid"] == r["same_end"] == "1" and r["status"] == "same"
    }
    pairs = defaultdict(list)
    for (pin, k), r in by_addr.items():
        nxt = by_addr.get((pin, k + 57))
        if nxt and nxt["paragraph"] == r["paragraph"]:
            assert int(nxt["pos"]) == int(r["pos"]) + 57
            pairs[pin].append((tag(f"omissions/{pin}/{k}"), k))
    links = []
    trials = defaultdict(list)
    for index, (pin, pool) in enumerate(sorted(pairs.items()), 1):
        for idx, (digest, k) in enumerate(sorted(pool)):
            ident = f"O{index:02}" if idx == 0 else ""
            first, second = (by_addr[pin, j] for j in (k, k + 57))
            exposure = sum((pin, j) in seen for j in (k, k + 57))
            check = [
                sum((pin, j, v) in stable for j in (k, k + 57)) for v in ("heh", "waw", "combined")
            ]
            links.append(
                [ident, pin, first["paragraph"], first["lang"], k, k + 57, exposure, *check, digest]
            )
            if not ident:
                continue
            chunks = [options(group, ident + str(i)) for i, group in enumerate((first, second))]
            for label, n in (("omitshort", 1), ("omitlong", 2)):
                active = {a: sum([parts[a] for parts in chunks[:n]], ()) for a in chunks[0]}
                start = active["main"][0]
                active["prose"] = tuple(range(start, start + len(active["main"])))
                for arm, words in active.items():
                    trials[label].append((pin, ident, arm, pin, words))
    write(
        out,
        "omissions",
        "item pin paragraph lang first second exposure heh waw combined priority",
        links,
    )
    assert opportunity(raw, out, by_addr) == len(links)
    print(len(links), "consecutive pairs", len(pairs), "records", Counter(r[3] for r in links))
    for label, items in sorted(trials.items()):
        pack(raw, out, private, label, items, 9)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
