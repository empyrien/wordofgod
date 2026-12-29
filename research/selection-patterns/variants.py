"""Replay the externally checked printed variants and quantify local and grid sensitivity."""

import sys
from bisect import bisect_left
from collections import Counter
from itertools import accumulate
from pathlib import Path

from audit_positions import ALPHABET
from blind import string
from residue import OLDDIR
from sample_texts import firsts, lang, paras, records, table, tag, vocab, write

PAGES = [
    (
        "ar1",
        "BRL",
        "https://www.bahai.org/r/409395414",
        "8d30811f85efe4739443d429b19a2e8a3be1d1ebab7b5b00466688db3185e3e8",
    ),
    (
        "ar1",
        "OOL",
        "https://oceanoflights.org/bahaullah-st-105-ar/",
        "2a93e7a5773fbfea5be22f399a8308b83b62aee8c949b94bb7439deff36ae707",
    ),
    (
        "fa6",
        "BRL",
        "https://www.bahai.org/r/907676286",
        "607b6cbf7a26878526f395e8e9803d62b5c12d4628e55b99454419e9e4692956",
    ),
]
RULES = {
    "inventory": (False, False),
    "heh": (True, False),
    "waw": (False, True),
    "combined": (True, True),
}


def collate(name, label, t):
    if name == "ar1" and label == "OOL":
        # One-based original positions, before consolidation.
        assert t[20] == "لتجتذب"
        t[20] = "لتنجذب"
        for i in [61, 55, 49, 47, 31, 6]:
            assert t[i - 1] == "و"
            t[i - 1 : i + 1] = ["و" + t[i]]
    if name == "fa6" and label == "BRL":
        for j in (51, 52):
            assert t[j - 1].endswith("هٴ")
            t[j - 1] = t[j - 1][:-1]
    return t[:57]


def openings(ab):
    """All eligible inner removals, zero-based with exclusive end."""
    assert len(ab) == 19
    sums = list(accumulate(ab, initial=0))
    return [
        (i, j, sums[j] - sums[i])
        for j in range(6, 15)
        for i in range(5, j)
        if sums[i] % 19 == sums[j] % 19
    ]


def groups(vals):
    assert len(vals) == 57
    return [openings(vals[i : i + 19]) for i in range(0, 57, 19)]


def pages(out, texts):
    samples = {r["item"]: r for r in table(out, "residue-sample")}
    rows = []
    for name, label, link, digest in PAGES:
        t = samples[name]
        start = int(t["first"]) - 1
        seq = collate(name, label, texts[t["pin"], start][:])
        assert len(seq) == 57 and tag(" ".join(seq)) == digest
        values = [sum(ALPHABET[c] for c in w) for w in seq]
        for b, opts in enumerate(groups(values), 1):
            rows.append(
                [
                    name,
                    label,
                    link,
                    digest,
                    b,
                    len(opts),
                    string(x for i, j, s in sorted(opts) for x in (i + 1, j, s)),
                ]
            )
    write(out, "residue-pages", "item source url text block solutions positions_and_sums", rows)


def revise(words, amounts, heh, waw):
    starts = []
    ends = []
    totals = []
    i = 0
    while i < len(words):
        k = i + 1
        if waw and words[i] == "و":
            while k < len(words) and words[k] == "و":
                k += 1
            k = k + 1 if k < len(words) else i + 1
        starts.append(i)
        ends.append(k)
        v = sum(amounts[i:k])
        if heh and words[k - 1].endswith("هٴ"):
            v -= 1
        totals.append(v if min(amounts[i:k]) > 0 else -1)
        i = k
    return starts, ends, totals


def recover(index, opts, starts, ends):
    pos = []
    for j, block in enumerate(opts):
        lo, hi, _ = block[0]
        at = index + j * 19
        pos.extend((starts[at + lo] + 1, ends[at + hi - 1]))
    return tuple(pos)


def check(raw, out):
    forms, v = vocab(raw)
    omit = {"BH00001", "BH02252", "BH00223", "BH00336"}
    omit.update(r["pin"] for name in ("targets", "pair-sites") for r in table(out, name))
    omit.update(
        r["target"]
        for name in ("first", "opus")
        for r in table(OLDDIR / (name + "-sample"), "targets")
    )
    pins = firsts(raw, "BH") - omit
    census = Counter()
    old = {(r["pin"], int(r["first"]) - 1): r for r in table(out, "residue-groups")}
    selected = {(r["pin"], int(r["first"]) - 1): r["item"] for r in table(out, "residue-sample")}
    details = []
    shown = {}
    for pin, fam, _, ends, seq in records(raw, ("BH",)):
        if pin not in pins:
            continue
        for j, offset, part in paras(ends, seq):
            if len(part) < 57:
                continue
            words = [forms[i] for i in part]
            language = lang(words)
            if language not in ("ar", "fa"):
                continue
            amounts = [v[i] for i in part]
            baseline = {}
            for variant, policy in RULES.items():
                start, end, vals = revise(words, amounts, *policy)
                for i in range(0, len(vals) - 56, 57):
                    census[variant, language, "trials"] += 1
                    whole = vals[i : i + 57]
                    if min(whole) <= 0:
                        continue
                    cuts = groups(whole)
                    if not all(len(b) == 1 for b in cuts):
                        continue
                    census[variant, language, "qualify"] += 1
                    addr = (pin, offset + start[i])
                    if addr not in old:
                        census[variant, language, "new"] += 1
                    if variant == "inventory":
                        a = old[addr]
                        assert a["cuts"] == string(
                            x for [(lo, hi, s)] in cuts for x in (lo + 1, hi, s)
                        )
                        baseline[i] = recover(i, cuts, start, end)
                        if addr in selected:
                            shown[addr] = words[i : i + 68]
                if variant == "inventory":
                    continue
                for k, original in baseline.items():
                    at = bisect_left(start, k)
                    boundary = at < len(start) and start[at] == k
                    aligned = boundary and at % 57 == 0
                    label = counts = same_end = ""
                    observed = ()
                    if not boundary:
                        label = "joined_start"
                    elif at + 57 > len(start):
                        label = "short"
                    elif min(vals[at : at + 57]) <= 0:
                        label = "unknown"
                    else:
                        group = groups(vals[at : at + 57])
                        same_end = int(end[at + 56] == k + 57)
                        counts = string(len(b) for b in group)
                        if all(len(b) == 1 for b in group):
                            observed = recover(at, group, start, end)
                            label = "same" if original == observed else "changed"
                        elif any(len(b) == 0 for b in group):
                            label = "missing"
                        else:
                            label = "multiple"
                    addr = (pin, offset + k)
                    details.append(
                        [
                            variant,
                            language,
                            pin,
                            j,
                            offset + k + 1,
                            selected.get(addr, ""),
                            int(aligned),
                            same_end,
                            counts,
                            string(original),
                            string(observed),
                            label,
                        ]
                    )
    assert len(details) == (len(RULES) - 1) * len(old)
    pages(out, shown)
    write(
        out,
        "residue-variants",
        "rule lang pin paragraph first item on_grid same_end options original variant status",
        sorted(details),
    )
    totals = []
    for rule in RULES:
        for code in ("ar", "fa", "both"):
            bucket = [x for x in details if x[0] == rule and code in ("both", x[1])]
            reasons = Counter(x[-1] for x in bucket)
            row = [
                rule,
                code,
                *[
                    sum(census[rule, c, i] for c in ("ar", "fa") if code in (c, "both"))
                    for i in ("trials", "qualify", "new")
                ],
                len(bucket),
                *[
                    reasons[n]
                    for n in (
                        "same",
                        "changed",
                        "multiple",
                        "missing",
                        "joined_start",
                        "short",
                        "unknown",
                    )
                ],
                sum(x[-1] == "same" and x[6] for x in bucket),
                sum(x[-1] == "same" and x[6] and x[7] for x in bucket),
            ]
            totals.append(row)
            if code == "both":
                print(row)
    write(
        out,
        "residue-sensitivity",
        "rule lang groups qualify new_starts anchored same changed multiple missing joined_start short unknown same_grid same_grid_end",
        totals,
    )


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:3]))
