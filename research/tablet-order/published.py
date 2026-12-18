"""Rerun the distance choices after substituting complete published texts."""

from collections import Counter, defaultdict
from dataclasses import replace
from difflib import SequenceMatcher
from pathlib import Path
import sys
import re
import subprocess
from materials import catalog, cache, documents, family, tokens, load, save, HERE
from volumes import BAGS
from segmentation import official
from spacing import keys, points, edges, proofs
from divisions import change, prepare
from spacing_read import make
from editions import words
from window_audit import PHRASE


def loose(src, ab):
    refs = {PHRASE[j : j + i]: [] for i in range(2, 5) for j in range(5 - i)}
    first = set(p[0] for p in refs)
    allowed = {"و" + w for w in PHRASE}
    for f, flag in [(src, False), (ab, True)]:
        for k, p, t in cache(f, flag):
            w = tokens(t)
            z = tuple(v[1:] if v in allowed else v for v in w)
            for i, x in enumerate(z):
                if x not in first:
                    continue
                for n in range(2, 5):
                    hit = z[i : i + n]
                    if len(hit) == n and hit in refs:
                        refs[hit].append([k, p, i + 1])
    return {" ".join(k): v for k, v in refs.items()}


def grams(d):
    z = words(d)
    return Counter(zip(z, z[1:], z[2:], z[3:]))


def substitutions(D, folder, xhtml):
    c = catalog(Path(folder))
    P = official(xhtml)
    keys = {q: u for u, d in P.items() for q in d.refs.split(",")}
    by = defaultdict(set)
    rev = defaultdict(set)
    for k, r in c.items():
        if not k.startswith("BH"):
            continue
        for q in re.findall(r"bahai[.]org/r/(\d+)[^>]*>BRL_DA#", r["Publications"]):
            if q in keys:
                by[k].add(keys[q])
                rev[keys[q]].add(k)
    details = []
    keep = {}
    for k, ids in sorted(by.items()):
        if len(ids) != 1 or k not in D or k != family(k) or D[k].marked:
            continue
        v = next(iter(ids))
        if len(rev[v]) != 1:
            continue
        a, b = grams(D[k]), grams(P[v])
        yes = 2 * (a & b).total()
        den = a.total() + b.total()
        passed = bool(den and yes * 10 >= 9 * den)
        details.append([k, v, yes, den, passed])
        if passed:
            keep[k] = replace(P[v], k=k)
    focus = {
        k: replace(P[v], k=k)
        for k, v in [("BH11278", "DA-509435927"), ("BH00493", "DA-599730971")]
    }
    return focus, keep, details


def differences(src, dst):
    a = words(src)
    b = words(dst)
    m = SequenceMatcher(None, a, b, autojunk=False)
    return dict(
        lengths=[len(a), len(b)],
        edits=[
            [i + 1, list(a[i:j]), x + 1, list(b[x:y])]
            for tag, i, j, x, y in m.get_opcodes()
            if tag != "equal" and j - i != y - x
        ],
    )


def examine(at, old, saved, trail, parts):
    check = []
    for x, y in zip(trail, trail[1:]):
        exact = proofs(x, y, at, "words")
        near = {str(h): p for h in (-1, 1) if (p := proofs(x, y, at, "words", h))}
        keep = old["witnesses"][x + "-" + y]
        best = len({v[0] for v in exact})
        row = dict(
            pair=[x, y],
            prior=keep,
            recount=exact,
            near=near,
            unique=saved["steps"].get(x),
            both=bool(best >= 2 and y == saved["steps"].get(x)),
        )
        if not row["both"]:
            comp = {k: r for k in parts if k != x and (r := proofs(x, k, at, "words"))}
            row["choices"] = dict(
                Counter(len({s[0] for s in r}) for r in comp.values())
            )
            row["choices"] = {str(i): v for i, v in row["choices"].items()}
        check.append(row)
    return check


def main(src, folder, xhtml, ab, temp):
    exe = Path(temp).resolve() / "spacing-official"
    subprocess.run(
        ["c++", "-std=c++17", "-O3", str(HERE / "spacing_scan.cpp"), "-o", str(exe)],
        check=True,
    )
    D = documents(src, folder)
    focus, keep, details = substitutions(D, folder, xhtml)
    print(len(details), len(keep), sorted(focus.keys() & keep.keys()), flush=True)
    vv = (keys(999, 491930, True) @ BAGS.T).tolist()
    prior = load("divisions-traces.json.gz")
    raw = load("windows.json.gz")
    tab = {}
    feeds = loose(src, ab)
    saved = dict(pairs=details, attached=feeds)
    report = dict(
        substitutions=len(keep),
        considered=len(details),
        focus={k: differences(D[k], d) for k, d in focus.items()},
        conjunctions={k: len(v) for k, v in feeds.items()},
    )
    records = [k for k, d in D.items() if family(k) == k and not d.marked]
    pool = [[k] for k in records]
    for cat, repl in [("two", focus), ("all", keep)]:
        changed = D | repl
        base = {k: points(d) for k, d in changed.items()}
        for opt in ("unchanged", "ar"):
            docs, at, _ = change(
                changed, [prepare(changed, "ar")] if opt == "ar" else [], base
            )
            label = cat + "/" + opt
            item, st, scores = edges(label, "words", at, pool, exe, vv, True)
            orig = next(y for y in raw[opt + "/words"] if y["key"] == 0)
            t = orig["trail"]
            chk = examine(at, prior[opt]["graph"], st, t, records)
            print(label, [r["both"] for r in chk], flush=True)
            text = {}
            for side in (-1, 1):
                zs, stat = make(docs, st, side)
                text[str(side)] = {
                    name: obj
                    for name, obj in zs.items()
                    if name.startswith("multiple/")
                }
            report[label] = dict(
                totals=item,
                substituted_path_items=sorted(set(t) & set(repl)),
                check=chk,
                complete=all(v["both"] for v in chk),
            )
            tab[label] = dict(trials=scores.tolist(), graph=st, walks=text)
    save("published.json", report)
    save("published-traces.json.gz", dict(sources=saved, experiments=tab))


if __name__ == "__main__":
    main(*sys.argv[1:])
