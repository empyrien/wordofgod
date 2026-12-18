"""Work-size and quotation sensitivity. See boundaries-plan.md."""

from dataclasses import replace
from pathlib import Path
import re
import sys
from itertools import combinations
from materials import documents, Doc, Run, START, LEX, load, save, family, catalog
from continuation import signature
from ratios import (
    scan,
    slots,
    identical,
    changed,
    substitutions,
    VALUES,
    evidence,
    WID,
    reading,
)
from language import packet
from official_openings import parse


def targets(paras):
    out = []
    for p, items in paras.items():
        w = [x[0] for x in items]
        for a, t in enumerate(w):
            if t not in START:
                continue
            b = a + 1
            while b < len(w) and w[b] in LEX:
                b += 1
            if b - a >= 3:
                out.append(Run(p, a, b, t, tuple(w[a + 1 : b])))
    return out


def official(path):
    D = {}
    seen = set()
    for ids, pw in parse(path):
        text = tuple(v for paragraph in pw for v in paragraph)
        if text in seen:
            continue
        seen.add(text)
        paras = {
            p: [(t, i, i) for i, t in enumerate(row, 1)] for p, row in enumerate(pw, 1)
        }
        k = "DA-" + ids[0]
        assert k not in D
        D[k] = Doc(
            k,
            "pooled",
            "edition",
            paras,
            targets(paras),
            "",
            ",".join(ids),
            len(text),
            sum(map(len, text)),
            False,
        )
    return D


def breakpoints(d):
    levels = {}
    count = 0
    starts = {}
    for i, r in enumerate(d.runs):
        starts[r.p, r.a] = i
    for p, w in d.paragraphs.items():
        for j, t in enumerate(w):
            if (p, j) in starts:
                levels[starts[p, j]] = count
            count += t[0] == "انتهي"
    return count, [levels[j] for j in range(len(d.runs))]


def segment(d, no_header=False):
    first = min(d.paragraphs)
    para = {}
    for p, w in d.paragraphs.items():
        h = next((j for j, t in enumerate(w) if t[0] == "انتهي"), None)
        skip = (
            no_header
            and p == first
            and len(w) <= 12
            and (w[0][0] == "هو" or w[0][0].startswith("بسم"))
        )
        if not skip and h != 0:
            para[p] = w[:h]
        if h is not None:
            break
    return replace(d, paragraphs=para, runs=targets(para))


def valid(e, seq, rule, between):
    x, y, p, q = e
    hits = evidence(seq, e, rule)
    for a, b in combinations(hits, 2):
        if a[2] == b[2] or a[3] == b[3]:
            continue
        if rule == "hybrid" and (a[2] == a[3]) == (b[2] == b[3]):
            continue
        if all(
            between[k][1][seq[k][1][a[i] - 1]] == between[k][1][seq[k][1][b[i] - 1]]
            for i, k in enumerate([x, y])
        ):
            return True
    return False


def check(D, label, seed, between, ledger, cases):
    data = {
        k: (d.code, tuple(tuple(WID[w] for w in r.titles) for r in d.runs))
        for k, d in sorted(D.items())
        if d.runs
    }
    idx, _, seq = slots(data, extra=True)
    out = dict(works=len(D), with_runs=len(data))
    disk = {}
    for rule, edges in [
        ("two", identical(idx)),
        ("hybrid", changed(idx, substitutions(VALUES))),
    ]:
        if between is not None:
            edges = {e for e in edges if valid(e, seq, rule, between)}
        s, components = scan(edges, True)
        stages = []
        choices = []
        for z in components:
            if z["status"] == "ordered" and z["n"] >= 6:
                result, q = reading(D, seq, rule, z, sorted(edges), label + "/" + rule)
                choices.extend(q)
                stages.append(result)
        if choices:
            cases.extend(min(choices)[2])
        s["readings"] = stages
        s["remain"] = [e for e in sorted(edges) if e[0] in seed and e[1] in seed]
        disk[rule] = dict(edges=sorted(edges), components=components)
        out[rule] = s
    ledger[label] = disk
    print(
        label,
        len(D),
        len(data),
        *[out[k]["longest"] for k in ["two", "hybrid"]],
        len(out["hybrid"]["remain"]),
        len(cases),
        flush=True,
    )
    return out


def main(src, folder, brl, work):
    D = documents(src, folder)
    meta = catalog(Path(folder))
    seed = load("ratios.json")["reserve/main"]["hybrid"]["cases"][0]["works"]
    base = {k: d for k, d in D.items() if family(k) == k and not d.marked}
    between = {k: breakpoints(d) for k, d in base.items()}
    flags = {k: bool(n or signature(base[k])) for k, (n, z) in between.items()}
    primary = {}
    for k in seed:
        d = D[k]
        scale = load("ratios.json")["reserve/main"]["hybrid"]["cases"][0][
            "integer_scale"
        ][k]
        primary[k] = dict(
            date=meta[k]["Date"],
            code=d.code,
            scale=scale,
            signature=signature(d),
            n=between[k][0],
            slots=[
                [i + 1, r.p, r.pron, r.titles, between[k][1][i]]
                for i, r in enumerate(d.runs)
                if sum(len(t.titles) for t in d.runs[:i]) < 11
            ],
        )
    sums = {}
    ledger = {}
    cases = []
    for name, mode in [
        ("unmarked", "exclude"),
        ("first", "first"),
        ("body", "body"),
        ("same_segment", "local"),
    ]:
        if mode == "exclude":
            dd = {k: d for k, d in base.items() if not flags[k]}
        elif mode == "local":
            dd = base
        else:
            dd = {k: segment(d, mode == "body") for k, d in base.items()}
        for part in ["explore", "reserve", "full", "others"]:
            subset = {
                k: d
                for k, d in dd.items()
                if (
                    part == "full"
                    or (part == "others" and k not in seed)
                    or part == d.part
                )
            }
            tag = name + "/" + part
            sums[tag] = check(
                subset, tag, seed, between if mode == "local" else None, ledger, cases
            )
    pub = {
        k: d
        for k, d in base.items()
        if any(
            "BRL_" in q and not q.strip().endswith("x")
            for q in re.sub("<[^>]+>", "", meta[k]["Publications"]).split(",")
        )
    }
    sums["published"] = check(pub, "published", seed, None, ledger, cases)
    sums["edition"] = check(official(brl), "edition", seed, None, ledger, cases)
    save(
        "boundaries.json",
        dict(
            seed=primary,
            summary=sums,
            blind=packet(Path(work), "nested", cases, 819120),
        ),
    )
    save("boundaries-ledger.json.gz", ledger)


if __name__ == "__main__":
    main(*sys.argv[1:])
