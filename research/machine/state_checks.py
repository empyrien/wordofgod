"""Supplementary source checks, retrospective. See checks-plan.md."""

import json
import gzip
import re
import sys
from pathlib import Path
from itertools import combinations
from collections import defaultdict, Counter
import numpy as np
from states import (
    panel,
    records,
    words,
    read,
    follow,
    numbers,
    land,
    index,
    val,
    write,
    LETTERS,
)
from refrain import tokens
from test_machine import ranks


def distinct(s):
    return "".join(dict.fromkeys(s))


def modes(groups):
    s = "".join(groups)
    return dict(
        ordinary=val(s),
        group_once=val("".join(dict.fromkeys(groups))),
        letters=distinct(s),
        once=val(distinct(s)),
    )


def compare():
    a = numbers()["openings"]
    codes = [
        2,
        3,
        7,
        10,
        11,
        12,
        13,
        14,
        15,
        19,
        20,
        26,
        27,
        28,
        29,
        30,
        31,
        32,
        36,
        38,
        40,
        41,
        42,
        43,
        44,
        45,
        46,
        50,
        68,
    ]
    b = list(dict.fromkeys(a))
    assert len(b) == 14 and len(codes) == len(a)
    pairs = list(combinations(b, 2))
    hits = [(x, y) for x, y in pairs if modes([x, y])["once"] == 361]
    assert set("المص" + "المر") == set("".join(a[:7])) == set("المصر")
    assert val("كلشيء") == val("واحد") ** 2 == 361
    return dict(
        seven=modes(a[:7]),
        quoted=modes(["المص", "المر"]),
        full=modes(a),
        codes=codes,
        stop_361=[n for i, n in enumerate(codes, 1) if modes(a[:i])["once"] == 361],
        seven_sums=[val(c) for c in a[:7]],
        pair_count=len(pairs),
        pair_hits=hits,
        unions=len({frozenset(x + y) for x, y in pairs}),
        matched_unions=len({frozenset(x + y) for x, y in hits}),
        fives=[t for t in map("".join, combinations(LETTERS, 5)) if val(t) == 361],
        pairs_with_multiplicity=sum(
            modes(p)["once"] == 361 for p in combinations(a, 2)
        ),
        middle=val("".join(a[3:6])),
    )


def contacts(original, other, stream):
    selected = {"BH01037": (0, 8), "BH00959": (1, 6), "BH01387": (3, 8)}
    ref = {}
    for k, (a, b) in selected.items():
        w = stream[k]
        p = follow(w)[a:b]
        ref[k] = dict(
            joins=sum(y == x + 1 for x, y in zip(p, p[1:])), positions=p, windows=[]
        )
        for n in range(min(6, b - a), b - a + 1):
            for start in range(len(p) - n + 1):
                ref[k]["windows"].append(
                    dict(
                        start=a + start + 1,
                        length=n,
                        phrase=words(w, p[start : start + n]),
                        matches=[],
                    )
                )
    checks = [
        (re.compile(r"(?<!\S)" + row["phrase"] + r"(?!\S)"), row)
        for sub in ref.values()
        for row in sub["windows"]
    ]
    contexts = {"BB00045": [25, 34], "BH00151": [32], "BH00020": [31], "BH01252": [4]}
    near = defaultdict(dict)
    seven = " ".join(numbers()["openings"][:7])
    # This is a phrase search, not silent normalization of abjad spellings.
    thing = r"كل ?ش(?:يي? ?[ءئ]?|ئ|ء)"
    allthings = re.compile(r"(?<!\S)[وفبلك]*" + thing + r"(?!\S)")
    phrases = {
        "enumerated": r"يحصي فيه " + thing,
        "encompassing": r"علي " + thing + r" محيط",
        "powerful": r"علي " + thing + r" قدير",
    }
    probes = {
        name: re.compile(r"(?<!\S)[وف]?" + value + r"(?!\S)")
        for name, value in phrases.items()
    }
    common = defaultdict(Counter)
    docs = defaultdict(set)
    raw = defaultdict(list)
    for file in (original, other):
        cur = None
        buf = []

        def close():
            if buf:
                t = " ".join(tokens(" ".join(buf)))
                for pattern, row in checks:
                    if row["phrase"] in t:
                        row["matches"] += [
                            [cur, t[: m.start()].count(" ") + 1]
                            for m in pattern.finditer(t)
                        ]

        for k, n, s in read(file):
            if k != cur:
                close()
                buf = []
                cur = k
            buf.append(s)
            if k[:2] in ("BB", "BH"):
                for name, pattern in probes.items():
                    if pattern.search(s):
                        common[k[:2]][name] += 1
                        docs[k[:2] + "/" + name].add(k)
            if k in contexts:
                if (k, n) == ("BB00045", 34):
                    assert seven in s
                near[k][n] = allthings.findall(s)
            if k in selected:
                raw[k] += s.split()
        close()
    out = {}
    for k, anchors in contexts.items():
        scope = near[k]
        out[k] = dict(
            paras=len(scope),
            with_term=sum(bool(c) for c in scope.values()),
            windows={
                a: {n: v for n, v in scope.items() if abs(n - a) <= 1} for a in anchors
            },
        )
    for k, t in raw.items():
        w = stream[k]
        variants = {"joined": w, "separate": t}
        if k == "BH01037":
            assert w[20] == "مينمايد"
            variants["mi_split"] = w[:20] + ("مي", "نمايد") + w[21:]
            variants["no_heading"] = w[6:]
        ref[k]["variants"] = {
            x: dict(positions=follow(seq), text=words(seq, follow(seq)[:9]))
            for x, seq in variants.items()
        }
    return dict(
        contexts=out,
        phrases=common,
        phrase_records={name: len(items) for name, items in docs.items()},
        readings=ref,
    )


def step(stream, folder):
    eligible = json.loads(gzip.decompress((folder / "locations.json.gz").read_bytes()))[
        "included"
    ]
    groups = panel()
    stats = np.zeros((len(groups), 3), dtype=int)
    matches = defaultdict(list)
    for k in eligible:
        ix = index(stream[k])
        p = np.array([land(ix, r)[:9] for r in groups])
        assert list(p[0]) == follow(stream[k])[:9]
        dif = np.diff(p, axis=1)
        tests = np.diff(dif, axis=1) == 0
        any4 = tests[:, :-1] & tests[:, 1:]
        events = np.column_stack(
            (any4[:, 0] & (dif[:, 0] == 5), any4[:, 0], any4.any(axis=1))
        )
        stats += events
        if events[0, 1]:
            matches[int(dif[0, 0])].append(k)
    return dict(
        eligible=len(eligible),
        initial_step_five=ranks(stats[:, 0]),
        initial_any=ranks(stats[:, 1]),
        any_four=ranks(stats[:, 2]),
        examples=matches,
    )


def run(original, other, out):
    text = records(original)
    results = compare()
    print(results, flush=True)
    results.update(contacts(original, other, text))
    print(results["contexts"], flush=True)
    results["steps"] = step(text, out)
    print(str(results["steps"])[:675])
    write(out / "audit.json", results)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
