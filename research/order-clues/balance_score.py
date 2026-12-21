"""Test the frozen calls at every attested exact 19-letter ending, with or without a paragraph break."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, chain
from pathlib import Path
import json, re, sys
from bisect import bisect_right
from stage import normalize
from circle_text import conjunctions, quran
from number_lookup import write
from next_prayers import OMIT, ref, bank_from
from next_score import LOCK as PAIR_LOCK, contiguous
from paired import C1, C2
from balance_calls import prediction, index, weight
from measure_random import fixed_sources
from boundaries import works

LOCK = "39af2326ee8986165c09662ff50f9bfcc4c2949a62cc9821a6a528d034cb3f29"
HERE = Path(__file__).resolve().parent
EXCLUDE = {C1, C2}


def openiti(folder):
    manifest = json.loads((HERE / "prayer-sources.json").read_text())
    for k, src in manifest.items():
        data = (Path(folder) / src["url"].rsplit("/", 1)[1]).read_bytes()
        assert sha256(data).hexdigest() == src["sha256"]
        t = data.decode("utf8").split("#META#Header#End#", 1)[1]
        # The first line beginning with # starts a new paragraph. Do not split ~~ lines.
        for i, raw in enumerate(re.split(r"(?m)^#+", t), 1):
            s = normalize(raw)
            if s:
                yield k, i, s


def get_calls(simple, path):
    q = quran(simple, "simple")
    bank = bank_from(q)
    address = {t: ref(x) for t, x in bank.items()}
    text = {r: t for t, r in address.items()}
    d = index(bank)
    direct = contiguous(q, bank)
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == LOCK
    calls = {}
    for r, total, p, goal, lst, near in json.loads(data)["rows"]:
        t = text[r]
        calls[t] = [text[s] for s in lst]
        assert total == weight(t) and goal == prediction(t) == total + 2 * p
        assert calls[t] == d.get(goal, [])
        assert [(r, b) in {(address[a], address[c]) for a, c in direct} for b in lst] == [
            b in near for b in lst
        ]
    assert set(calls) == set(address) and len(calls) == 1144
    return calls, address, text, d, direct


def earlier(path, calls, text):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == PAIR_LOCK
    matches = []
    counts = Counter()
    universe = set()
    for row in data.decode().splitlines():
        k, i, j, tags, p, total, a, b = row.split("\t")
        u, v = text[a], text[b]
        assert weight(u) + weight(v) == int(total)
        if v in calls[u]:
            assert weight(v) - weight(u) == 2 * int(p)
            matches.append(row.split("\t"))
            universe.add((a, b))
            counts.update(tags.split(","))
    return dict(inputs=len(matches), pairs=len(universe), tags=counts, refs=matches)


def hits(tape, starts, labels, bank, first):
    def locate(x):
        j = bisect_right(starts, x) - 1
        return labels[j], x - starts[j] + 1

    found = {}
    for j, w in enumerate(tape):
        if w not in first:
            continue
        n = 0
        for stop in range(j, len(tape)):
            n += len(tape[stop])
            if n >= 19:
                break
        if n == 19:
            s = " ".join(tape[j : stop + 1])
            if s in bank:
                found[j] = (stop + 1, s)
    for j, (e, t) in found.items():
        start, pos = locate(j)
        end = locate(e - 1)[0]
        nxt, u = found.get(e, (None, None))
        last = locate(nxt - 1)[0] if u else None
        yield t, u, [start, pos, end, last]


def search(rows, calls, address, d, direct, known):
    first = {s.split()[0] for s in calls}
    count = Counter()
    seen = defaultdict(Counter)
    attested = defaultdict(lambda: defaultdict(list))
    keys = set()
    for k, g in groupby(rows, key=lambda r: r[0]):
        if k in OMIT or k == "BB00032":
            continue
        assert k not in keys
        keys.add(k)
        tape, starts, labels = [], [], []
        for _, i, t in g:
            starts.append(len(tape))
            labels.append(i)
            tape.extend(conjunctions(t).split())
        a = k[:2]
        count[a] += len(tape)
        for t, u, loc in hits(tape, starts, labels, calls, first):
            seen[a][t] += 1
            if u:
                attested[a][t, u].append([k, *loc])

    def stats(a, inparagraph):
        scores = Counter()
        details = []
        for (t, u), places in sorted(attested[a].items()):
            if inparagraph:
                places = [r for r in places if r[1] == r[-1]]
            if not places:
                continue
            f = calls[t]
            alt = calls[u]
            flags = {
                "old": " ".join([t, u]) in known or " ".join([u, t]) in known,
                "direct": (t, u) in direct,
                "focal": t in EXCLUDE or u in EXCLUDE,
                "pair": (t, u) == (C1, C2),
                "reverse_pair": (u, t) == (C1, C2),
            }
            result = {
                "contact": True,
                "call": len(f) == 1,
                "right": f == [u],
                "ambiguous_right": len(f) > 1 and u in f,
                "reversal": alt == [t],
                "repeat": t == u,
                "minus_call": len(d.get(prediction(t, -1), ())) == 1,
                "plus_call": len(d.get(prediction(t, 1), ())) == 1,
                "minus": d.get(prediction(t, -1)) == [u],
                "plus": d.get(prediction(t, 1)) == [u],
            }
            allow = not any(flags.values())
            for cat, inc in (("all", True), ("unmarked", allow)):
                if inc:
                    scores.update({cat + "_" + s: int(v) for s, v in result.items()})
            details.append(
                dict(
                    refs=[address[t], address[u]],
                    values=[weight(t), weight(u)],
                    predicted=prediction(t),
                    n=len(f),
                    flags=[s for s, v in flags.items() if v],
                    counts=len(places),
                    first=places[0],
                )
            )
        return dict(counts=scores, details=details)

    result = {}
    for a, n in sorted(count.items()):
        candidates = set(seen[a]) - EXCLUDE
        single = {s for s in candidates if len(calls[s]) == 1}
        result[a] = dict(
            words=n,
            distinct=len(seen[a]),
            occurrences=sum(seen[a].values()),
            excluding_focal=len(candidates),
            unique_predictions=len(single),
            occurrences_unique=sum(seen[a][s] for s in single),
            same_paragraph=stats(a, True),
            with_breaks=stats(a, False),
        )
    return result


def main(cache, extra, simple, other, folder, cfile, previous):
    calls, address, text, d, direct = get_calls(simple, cfile)
    old = earlier(previous, calls, text)
    pairs, *_ = fixed_sources(cache, extra, simple, other)
    known = set().union(*pairs.values())
    assert len(known) == 114
    contacts = search(
        chain(works(cache, extra, other), openiti(folder)), calls, address, d, direct, known
    )
    return dict(lock=LOCK, previous_lock=PAIR_LOCK, previous=old, contacts=contacts)


if __name__ == "__main__":
    write(main(*sys.argv[1:8]), sys.argv[8])
