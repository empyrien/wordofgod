"""Sensitivity to two attested word divisions. No language-based selection."""

import subprocess
import sys
from dataclasses import replace
from collections import Counter
from pathlib import Path
from materials import HERE, documents, family, save, load
from spacing import points, edges, proofs, COLS, BAGS, keys, groups, mark
from volume_test import metric
from spacing_read import make, tag
from language import nearby, packet
from interior import scramble

MAPS = {"fa": {"موجوديرا": ("موجودي", "را")}, "ar": {"الذينهم": ("الذين", "هم")}}
SOURCE = {"BH00777", "BH08334"}


def prepare(D, label):
    # Record eligible tokens in source coordinates. Keep clitics on first component.
    code = MAPS[label]
    wanted = {a + s: (a + x, y) for s, (x, y) in code.items() for a in ["", "و"]}
    assert all(
        x + y == w and not mark(x) and not mark(y) and not mark(w)
        for w, (x, y) in wanted.items()
    )
    return {
        k: loc
        for k, d in D.items()
        if (
            loc := {
                (p, i): wanted[w]
                for p, r in d.paragraphs.items()
                for i, (w, *_) in enumerate(r)
                if w in wanted
            }
        )
    }


def change(D, opts, orig):
    ans = D.copy()
    pos = orig.copy()
    n = Counter()
    for k in sorted(set().union(*(set(m) for m in opts))):
        d = D[k]
        changes = {t: v for opt in opts for t, v in opt.get(k, {}).items()}
        paragraphs = {}
        if family(k) == k and not d.marked:
            n["works"] += 1
            n["changes"] += len(changes)
        for p, row in d.paragraphs.items():
            v = []
            for i, (w, left, right) in enumerate(row):
                v.extend((e, left, right) for e in changes.get((p, i), (w,)))
            paragraphs[p] = v
        ans[k] = replace(d, paragraphs=paragraphs, length=d.length + len(changes))
        pts = points(ans[k])
        assert [[x[0], x[3], x[4]] for x in pts] == [[x[0], x[3], x[4]] for x in pos[k]]
        pos[k] = pts
    return ans, pos, n


def disconnect(parts):
    answer = []
    for r in parts:
        new = []
        for k in r:
            new.append(k)
            if k in SOURCE:
                answer.append(new)
                new = []
        if new:
            answer.append(new)
    assert sum(map(len, answer)) == sum(map(len, parts))
    return answer


def follow(parts, tr, at):
    eligible = sorted(k for r in parts for k in r if at[k])
    details = {}
    for r in parts:
        for i, k in enumerate(r[:-1]):
            if k not in SOURCE:
                continue
            seq = []
            for a, b in zip(r[i : i + 3], r[i + 1 : i + 4]):
                candidates = {
                    t: p
                    for t in eligible
                    if a != t and (p := proofs(a, t, at, "words"))
                }
                seq.append(
                    dict(
                        expected=b,
                        source=a,
                        winner=tr["steps"].get(a),
                        alternatives=candidates,
                    )
                )
            details[k] = seq
    return details


def main(src, folder, temp):
    exe = Path(temp).resolve() / "spacing-divisions"
    subprocess.run(
        ["c++", "-std=c++17", "-O3", str(HERE / "spacing_scan.cpp"), "-o", str(exe)],
        check=True,
    )
    D = documents(src, folder)
    base = {k: points(d) for k, d in D.items()}
    opts = {s: prepare(D, s) for s in MAPS}
    vv = (keys(9999, 491929, True) @ BAGS.T).tolist()
    big = (keys(999, 491930, True) @ BAGS.T).tolist()
    groups0 = groups()[0]
    pool = [[k] for k, d in D.items() if family(k) == k and not d.marked]
    raw = load("spacing-traces.json.gz")
    old = load("spacing-loci.json.gz")
    cached = {}
    summary = {}
    details = {}
    cases = []
    seen = set()
    for a in old.values():
        for rec in a.values():
            if rec["prefix"] >= 6:
                seen.add(tag(rec["locations"], min(12, rec["prefix"])))
    basecase = old["words/before"]["all/BH07509"]
    sequences = {}
    for mode in ["unchanged", "fa", "ar", "both"]:
        use = (
            list(opts.values())
            if mode == "both"
            else [opts[mode]]
            if mode in opts
            else []
        )
        docs, at, n = change(D, use, base)
        print(mode, n, flush=True)
        s = summary[mode] = dict(edits=n)
        trial = {}
        for group, parts in groups0.items():
            for test in ["full", "outside"]:
                key = group + "/" + test
                target = parts if test == "full" else disconnect(parts)
                sig = tuple(
                    (tuple(r), tuple(tuple(tuple(x) for x in at[k]) for k in r))
                    for r in target
                )
                if sig not in cached:
                    cached[sig] = edges(key, "words", at, target, exe, vv)
                o, tr, res = cached[sig]
                s[key] = dict(
                    tests=o["tests"],
                    hits=o["accepted"],
                    stats=o["stats"],
                    eligible=o["gold"],
                )
                if test == "full":
                    s[key]["steps"] = follow(parts, tr, at)
                trial[key] = res
        for test in ["full", "outside"]:
            z = sum(trial[g + "/" + test] for g in ("19-32", "36-71"))
            s["known/" + test] = {
                t: metric(z[COLS.index(t)]) for t in ["correct", "equations"]
            }
        if use:
            o, tr, res = edges("all", "words", at, pool, exe, big, True)
            s["global"] = o
            trial["global"] = res
        else:
            tr = raw["global/words"]
            s["global"] = load("spacing.json")["global"]["words"]
        details[mode] = dict(scores={k: x.tolist() for k, x in trial.items()}, graph=tr)
        for side in [-1, 1]:
            rows, stats = make(docs, tr, side)
            g = mode + "/" + str(side)
            sequences[g] = rows
            s[g] = dict(info=stats)
            if side == -1:
                a = rows.get("all/BH07509")
                s[g]["original_path"] = bool(a and a["works"] == basecase["works"])
                s[g]["addresses_and_words"] = bool(
                    a and a["locations"] == basecase["locations"]
                )
            for k, row in rows.items():
                if not k.startswith("multiple/") or row["prefix"] < 6:
                    continue
                p = row["locations"][: min(row["prefix"], 12)]
                tk = tag(p, len(p))
                if tk in seen:
                    continue
                seen.add(tk)
                path = g + "/" + k
                w = [x for x, y in p]
                alt = [y for x, y in p]
                for role, seq in [
                    ("ordered", w),
                    ("shuffled", scramble(w)),
                    (
                        "neighbor" if all(alt) else "reversed",
                        alt if all(alt) else w[::-1],
                    ),
                    ("prose", nearby(docs, w, len(w))),
                ]:
                    cases.append((path, role, seq))
        save(Path(temp) / "running-divisions.json", summary)
    summary["blind"] = packet(temp, "divisions", cases, 491932)
    save("divisions.json", summary)
    save("divisions-traces.json.gz", details)
    save("divisions-loci.json.gz", sequences)
    print("new readings", len(cases), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
