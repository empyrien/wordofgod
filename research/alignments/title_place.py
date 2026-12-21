"""Sensitivity to formula boundaries and a test of the ordinary ends of phrases."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

from omissions import clean, observed, evaluate, smaller, digest, EXPOSED, HOLD
from greatest import SIX
from mean import SOURCE
from chart import BY_WORD
from materials import family, cache
from nineteen_titles import STOP
from sentences import save

END = STOP | {"الله"}
LEX = set(SOURCE.read_text().split())
MODES = ["stop", "listed", "chart", "wa"]
FINAL = SIX[-2:]


def test_set(k):
    return int(sha256(("places-18/" + family(k)).encode()).hexdigest()[:8], 16) % 5 == 0


def split(w, mode):
    stop = 0
    seq = []
    for i, v in enumerate((*w, "")):
        use = (
            (v in BY_WORD)
            if mode == "chart"
            else (v.startswith("ال") and len(v) > 2 and v not in END)
        )
        if use:
            seq.append(v)
            continue
        if len(seq) >= 3 and (mode != "listed" or all(x in LEX for x in seq)):
            yield stop, tuple(seq)
        if mode == "wa" and len(v) > 3 and v.startswith("وال") and v[1:] not in END:
            stop = i
            seq = [v[1:]]
        else:
            stop = i + 1
            seq = []


def gather(raw):
    by = {m: defaultdict(list) for m in MODES}
    for k, n, t in raw:
        if "ال" not in t:
            continue
        w = t.split()
        for mode in MODES:
            for i, seq in split(w, mode):
                by[mode][seq].append((k, n, i + 1))
    return by


def endpoint(left):
    # A deletion that still has at least three words may take any position.
    tallies = {name: defaultdict(Counter) for name in ("all", "unique")}
    amna = []
    details = []
    for t, loc in left.items():
        n = len(t)
        if n < 4:
            continue
        options = []
        for j in range(n):
            shorter = t[:j] + t[j + 1 :]
            if shorter in left and any(
                a[0] != b[0] for a, b in product(loc, left[shorter])
            ):
                options.append(j)
        for j in options:
            short = t[:j] + t[j + 1 :]
            special = t[j] == "الامنع"
            tallies["all"][n][j + 1] += 1
            if len(options) == 1:
                tallies["unique"][n][j + 1] += 1
            if special or t[-2:] == FINAL:
                info = dict(
                    long=loc,
                    short=left[short],
                    n=n,
                    j=j + 1,
                    choices=len(options),
                    last=t[-2:] == FINAL,
                    removed=t[j],
                )
                if special:
                    amna.append(info)
                if t[-2:] == FINAL:
                    details.append(info)
    return dict(tally=tallies, amn=amna, final=details)


def filter_records(rows, hold):
    return {
        words: p
        for words, loc in rows.items()
        if (p := [v for v in loc if v[0].startswith("BH") and test_set(v[0]) == hold])
    }


def choices(rows, training):
    train = filter_records(training, False)
    test = filter_records(rows, True)
    assert not {family(p[0]) for v in train.values() for p in v} & {
        family(p[0]) for v in test.values() for p in v
    }
    counts = {k: Counter() for k in ["end", "start", "end_occ", "start_occ"]}
    for t, uses in train.items():
        for k, v in (("start", t[:2]), ("end", t[-2:])):
            counts[k][v] += 1
            counts[k + "_occ"][v] += len(uses)
    groups = defaultdict(list)
    for row in observed({w: v for w, v in test.items() if len(w) == 4}, test):
        groups[row["key"]].append(row)
    by_key = {digest(t): t for t in test}
    out = []
    for ky, candidates in groups.items():
        if len(candidates) != 1:
            continue
        m = candidates[0]
        t = by_key[ky]
        two = [smaller(t, j) for j in (2, 3)]
        votes = {}
        for tag, c in counts.items():
            v = [c[r[:2] if tag.startswith("start") else r[-2:]] for r in two]
            predicted = None if v[0] == v[1] else 2 + int(v[0] < v[1])
            votes[tag] = dict(counts=v, choice=predicted)
        out.append(
            dict(
                key=ky,
                answer=m["position"],
                long=m["long"],
                short=m["short"],
                fresh=not any(r in train for r in two),
                voting=votes,
            )
        )
    totals = {}
    for name, x in (("new", [z for z in out if z["fresh"]]), ("all", out)):
        result = {}
        for key in counts:
            called = [z for z in x if z["voting"][key]["choice"] is not None]
            result[key] = dict(
                n=len(x),
                calls=len(called),
                correct=sum(z["answer"] == z["voting"][key]["choice"] for z in called),
                fixed_calls=sum(z["answer"] == 2 for z in called),
                fixed_all=sum(z["answer"] == 2 for z in x),
            )
        totals[name] = dict(
            result=result, works=len({a[0] for z in x for a in z["long"]})
        )
    return dict(trained=len(train), held=len(test), data=out, results=totals)


def windows(rows):
    summary = {}
    for n in (6, 7):
        found = Counter()
        for seq, loc in rows.items():
            for j in range(len(seq) - n + 1):
                t = seq[j : j + n]
                if len(set(t)) == len(t) and frozenset(t) not in EXPOSED:
                    found[t] += len(loc)
        summary[n] = dict(
            types=len(found),
            occurrences=sum(found.values()),
            full=sum(t in rows for t in found),
        )
    return summary


def validate():
    line = "بسم الله الاقدس الاعز الارفع الاعلي الابهي".split()
    assert list(split(line, "stop")) == [(2, tuple(line[2:]))]
    t = "والمقتدر القديم القدير قال".split()
    assert list(split(t, "wa")) == [(0, ("المقتدر", "القديم", "القدير"))]
    assert not list(split(t, "stop"))
    line2 = "الاقدس الاعز الارفع الاعلي الابهي".split()
    assert list(split(line2, "chart")) == [(0, tuple(line2))]
    u = {tuple(line2): [("A", 1, 3)], tuple(line2[1:]): [("B", 3, 4)]}
    assert endpoint(u)["tally"]["unique"][5][1] == 1


def run(original):
    validate()
    data = gather(cache(original))
    output = {}
    for lab, raw in data.items():
        rows = clean(raw)
        any_length = {
            t: use
            for t, loc in raw.items()
            if frozenset(t) not in EXPOSED
            and (use := [v for v in loc if family(v[0]) not in HOLD])
        }
        links = observed(rows, rows)
        out = dict(
            distinct=len(rows), interior=evaluate(links), all_positions=endpoint(rows)
        )
        if lab == "stop":
            out["closing"] = choices(rows, any_length)
            out["closing_distinct"] = choices(rows, rows)
        if lab == "chart":
            out["coverage"] = windows(any_length)
        out["locations"] = [
            (q["long"][0], q["short"][0], q["length"], q["position"], q["predict"])
            for q in links
            if q["chart"] or q["predict"]["penult"]
        ]
        output[lab] = out
    return output


if __name__ == "__main__":
    save(Path(sys.argv[2]) / "title-place.json.gz", run(sys.argv[1]))
