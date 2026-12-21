"""Compare the four-word observation with searches having the same opportunities."""

from collections import Counter, defaultdict
import sys
from materials import save, load, documents, family, cache, tokens, holm
from divisions import change, prepare
from spacing import points, proofs
from language import nearby, packet
from interior import train, scramble

PHRASE = tuple("القلم المهيمن هو الامر".split())


def concordance(src, ab):
    refs = {}
    for i in range(2, 5):
        for j in range(5 - i):
            refs[PHRASE[j : j + i]] = []
    lengths = defaultdict(set)
    for g in refs:
        lengths[g[0]].add(len(g))
    for filename, flag in [(src, False), (ab, True)]:
        for k, p, t in cache(filename, flag):
            z = tokens(t)
            for i, w in enumerate(z):
                for n in lengths.get(w, ()):
                    clip = z[i : i + n]
                    if len(clip) == n and clip in refs:
                        refs[clip].append([k, p, i + 1])
    return {
        " ".join(k): dict(
            loci=hits,
            records=Counter(v[:2] for v in set(x[0] for x in hits)),
            families=Counter(t[:2] for t in set(family(x[0]) for x in hits)),
        )
        for k, hits in refs.items()
    }


def quality(words, models):
    triples = []
    for lang, m in models.items():
        q = [m.weight(a, b) for a, b in zip(words, words[1:])]
        triples.append([sum(q[i : i + 3]) for i in range(3)] + [sum(q)])
    four = [max(v) for v in zip(*triples)]
    shape = [
        i + 1
        for i in range(3)
        if words[i + 2] == "هو"
        and all(
            words[i + t].startswith("ال") and len(words[i + t]) > 2 for t in (0, 1, 3)
        )
    ]
    return dict(four=max(four[:3]), six=four[-1], scores=four, shape=shape)


def evaluate(info):
    result = {}
    for goal in ("four", "six"):
        values = [
            max((q[goal] for q in info[i].values()), default=None) for i in range(1000)
        ]
        measured = values[0]
        others = [v for v in values if v is not None]
        n = sum(x >= measured for x in others)
        result[goal] = dict(
            actual=measured,
            as_high=n,
            eligible=len(others),
            ties=others.count(measured),
            p=n / 1000,
            conditional=n / len(others),
            min=min(others),
            max=max(others),
        )
    result["shape"] = dict(
        count=sum(any(q["shape"] for q in codes.values()) for codes in info.values()),
        observed=any(q["shape"] for q in info[0].values()),
    )
    result["holm"] = holm({g: result[g]["p"] for g in ("four", "six")})
    return result


def main(src, folder, ab, temp):
    D = documents(src, folder)
    models, training = train(src, ab)
    raw = load("windows.json.gz")
    locs = {i: {} for i in range(1000)}
    sizes = {}
    actual = {}
    for label, records in raw.items():
        tested = Counter()
        for index, row in enumerate(records):
            for direction in ("before", "after"):
                position = row[direction]
                if not all(position):
                    continue
                k = row["key"]
                tested[k] += 1
                token = tuple(q[-1] for q in position)
                name = f"{label}/{index}/{direction}"
                q = quality(token, models)
                q.update(src=name, positions=position)
                locs[k][token] = locs[k].get(token, q)
                if k == 0:
                    actual[name] = q
        sizes[label] = dict(
            available=len(tested),
            n=sum(tested.values()),
            cases=len(records),
            keys=len(set(v["key"] for v in records)),
        )
    result = evaluate(locs)
    print(result, flush=True)
    out = []
    included = set()
    keyset = []
    detail = {}
    for k, opts in locs.items():
        if not opts:
            continue
        ranks = sorted(opts, key=lambda t: (-opts[t]["four"], opts[t]["src"]))
        for w in ranks if k == 0 else ranks[:1]:
            if w in included:
                continue
            included.add(w)
            path = str(k) + "/" + opts[w]["src"]
            detail[path] = opts[w]
            keyset.append(k)
        if len(set(keyset) - {0}) == 18:
            break
    assert len(set(keyset) - {0}) == 18
    puts = {"unchanged": D}
    base = {k: points(d) for k, d in D.items()}
    fa, ar = [prepare(D, label) for label in ["fa", "ar"]]
    ar_only = None
    for label, maps in [("fa", [fa]), ("ar", [ar]), ("both", [fa, ar])]:
        puts[label], new, _ = change(D, maps, base)
        if label == "ar":
            ar_only = new
    for k, q in detail.items():
        address = q["positions"]
        compare = nearby(puts[k.split("/")[1]], address, len(address))
        for kind, loci in [
            ("ordered", address),
            ("shuffled", scramble(address)),
            ("prose", compare),
        ]:
            out.append((k, kind, loci))
    split = packet(temp, "window", out, 491945)
    target = next(r for r in raw["ar/words"] if r["key"] == 0)
    joined = target["witnesses"]
    same = []
    for a, b in zip(joined, joined[1:]):
        same.append(
            sorted({(m[0], m[3], m[4]) for m in a} & {(m[0], m[1], m[2]) for m in b})
        )
    end = target["trail"][-1]
    last = {
        k: q
        for k, d in D.items()
        if k != end
        and family(k) == k
        and not d.marked
        and (q := proofs(end, k, ar_only, "words"))
    }
    peak = max((len({t[0] for t in p}) for p in last.values()), default=0)
    counts = Counter(len({t[0] for t in p}) for p in last.values())
    sizes["pooled"] = dict(
        streams=sum(map(len, locs.values())),
        eligible=sum(bool(q) for q in locs.values()),
    )
    merged = {str(k): list(v.values()) for k, v in locs.items()}
    con = concordance(src, ab)
    save("window-search.json.gz", dict(scores=merged, terminal=last, concordance=con))
    phrase = {
        q: dict(
            records=r["records"], families=r["families"], occurrences=len(r["loci"])
        )
        for q, r in con.items()
    }
    for k, q in phrase.items():
        print(k, q["occurrences"], q["records"])
    save(
        "window-audit.json",
        dict(
            training=training,
            tests=result,
            sizes=sizes,
            intersection=same,
            terminal=dict(
                k=end,
                eligible=len(last),
                top=peak,
                per_score={str(k): v for k, v in counts.items()},
            ),
            concordance=phrase,
            actual=actual,
            keys=keyset,
            blind=split,
        ),
    )
    print("masked", len(out), "last", counts, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
