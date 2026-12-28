"""Read Persian object + later predicate, with both directions of the join.
python3 -B persian.py RAW OUT PRIVATE
"""

import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from strips import PIN, panels, records, source_map, tag, write

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fragments"))
from sample import lang


def lexicon(raw):
    lookup = {
        w: int(i)
        for i, _, w in (s.split() for s in (raw / "forms-index.tsv").read_text().splitlines())
    }
    verbs = {
        r["form"]
        for r in csv.DictReader((HERE.parent / "verb-objects/data/forms.csv").open())
        if r["language"] == "fa" and r["included"] == "1"
    }
    extra = set()
    for s in (HERE / "persian-forms.txt").read_text().splitlines():
        if not s or s.startswith("#"):
            continue
        if s.startswith("@"):
            pron = set(s.split()[1:])
        else:
            extra.update(s.split())
    vs = {lookup[t] for t in verbs | extra if t in lookup}
    return (
        {v: k for k, v in lookup.items()},
        vs,
        {lookup[t] for t in pron if t in lookup},
        lookup["را"],
        lookup["و"],
        lookup["كه"],
    )


def segments(w, stops, params):
    words, verbs, pron, ra, and_, ke = params
    delimiters = verbs | {and_, ke}
    a = 0
    for b in stops:
        if b > a and lang([words[i] for i in w[a:b]]) == "fa":
            last = a
            for j in range(a + 1, b - 1):
                if w[j] != ra:
                    continue
                start = j
                while start > a and w[start - 1] not in delimiters and j - start <= 4:
                    start -= 1
                if (
                    start < last
                    or not (1 <= j - start <= 4)
                    or ra in w[start:j]
                    or set(w[start:j]) <= pron
                ):
                    continue
                for i in range(j + 1, min(b, j + 6)):
                    if w[i] in (ke, ra):
                        break
                    if w[i] in verbs:
                        last = i + 1
                        yield tuple(range(start, j + 1)), tuple(range(j + 1, i + 1))
                        break
        a = b


def verbatim(raw, strings):
    # Lookup by first three words. A composite always contains at least three.
    index = defaultdict(set)
    for v in strings:
        index[v[:3]].add(len(v))
    found = set()
    for p, _, _, _, w in records(raw):
        for i, triple in enumerate(zip(w, w[1:], w[2:])):
            for n in index.get(triple, ()):
                v = w[i : i + n]
                if len(v) == n and v in strings:
                    found.add(v)
    return found


def join(rec, kind):
    (l, r), (a, b) = rec
    return {"forward": l + b, "reverse": a + r, "original": l + r}[kind]


def collect(raw, params):
    cases = {}
    strings = set()
    for p, f, langcode, stops, w in records(raw, ("BB", "BH")):
        units = list(segments(w, stops, params))
        pairs = []
        for left, right in zip(units[::2], units[1::2]):
            both = (left, right)
            versions = [tuple(w[i] for i in join(both, t)) for t in ("forward", "reverse")]
            strings.update(versions)
            pairs.append((both, *versions))
        cases[p] = (f, len(units), pairs)
    found = verbatim(raw, strings)
    retained = {}
    stats = defaultdict(Counter)
    detail = []
    for p, (f, n, ps) in sorted(cases.items()):
        s = stats[p[:2]]
        s["works"] += 1
        s["units"] += n
        s["pairs"] += len(ps)
        usable = []
        for i, (both, a, b) in enumerate(ps, 1):
            match = a in found or b in found
            if match:
                s["known"] += 1
            else:
                usable.append(both)
            detail.append(
                [
                    p,
                    f,
                    i,
                    *[x[0] + 1 for z in both for x in z],
                    both[-1][-1][-1] + 1,
                    int(a in found),
                    int(b in found),
                    0 if match else len(usable),
                ]
            )
        for k in (1, 4, 6):
            s[str(k)] += int(len(usable) >= k)
        if len(usable) >= 4:
            retained[p] = (f, usable)
    return retained, stats, detail


def selection(retained):
    selected = {}

    def key(u):
        return tag("ra-order/" + retained[u][0]), u

    for ap in ("BB", "BH"):
        count = 0
        for p in sorted(retained, key=key):
            f, us = retained[p]
            if p.startswith(ap) and len(us) >= 6 and f not in selected:
                selected[f] = p
                count += 1
                if count == 8:
                    break
    if len(selected) < 4:
        for p in sorted(retained, key=key):
            f, us = retained[p]
            if f not in selected and len(us) < 6:
                selected[f] = p
            if len(selected) >= 8:
                break
    return selected


def main(raw, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    for name, digest in PIN.items():
        assert sha256((raw / name).read_bytes()).hexdigest() == digest
    assert (
        sha256((raw / "forms-index.tsv").read_bytes()).hexdigest()
        == "d478db1865cf2487ab338ea490c4dc0f12c21919a032b38d723e7366c51e46bb"
    )
    rec, stats, rows = collect(raw, lexicon(raw))
    chosen = selection(rec)
    write(
        out,
        "ra-segments",
        "work family pair first_object first_predicate second_object second_predicate last forward_attested reverse_attested retained_pair",
        rows,
    )
    src = source_map(raw, set(chosen.values()))
    start = []
    later = []
    presentation = []
    for f, p in chosen.items():
        _, pairs = rec[p]
        stops, w, rawtext = src[p]
        for kind in ("forward", "reverse", "original"):
            spans = [join(x, kind) for x in pairs[:6]]
            ix = sum(spans[:4], ())
            presentation.append([p, f, kind, len(pairs), " ".join(str(len(k)) for k in spans)])
            start.append((p, kind, p, ix, [rawtext[t] for t in ix]))
            if kind == "forward":
                mix = sorted(ix, key=lambda t: tag(f"ra-words/{p}/{t}"))
                start.append((p, "words", p, mix, [rawtext[t] for t in mix]))
            if len(spans) == 6:
                ix = sum(spans, ())
                later.append((p, kind, p, ix, [rawtext[t] for t in ix]))
    panels(start, "persian", 4, priv, out)
    panels(later, "extra", 3, priv, out)
    write(out, "ra-split", "work family kind retained lengths", presentation)
    report = []
    for prefix, s in sorted(stats.items()):
        report.append(
            [
                prefix,
                *[s[k] for k in ("works", "units", "pairs", "known", "1", "4", "6")],
                len({f for pin, (f, us) in rec.items() if pin.startswith(prefix) and len(us) >= 6}),
                sum(p.startswith(prefix) for p in chosen.values()),
            ]
        )
    write(
        out,
        "ra-summary",
        "author works units pairs attested one four six six_families reviewed",
        report,
    )
    print(report)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
