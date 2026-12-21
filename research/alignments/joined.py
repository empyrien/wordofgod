"""Look for the two short forms together and their longer forms in separate works."""

from collections import defaultdict
from itertools import combinations, product, pairwise
from pathlib import Path
import sys

from alif import quran, variations, only_letters
from sentences import normalize, save, get, tag, FILES, stable
from materials import cache, family
from two_scales import num
from number_words import all_original

KNOWN = ("علي", "بهي")
YEAR = (
    "ا ب اب د باب و ابد جاد بهاء حب بهاج جواب احد وهاب وداد بدي بهي ابهي واحد".split()
)


def detect(w, article=True):
    prefix = "ال" if article else ""
    for pos, word in enumerate(w):
        if len(word) != 3 + len(prefix) or not word.startswith(prefix):
            continue
        r = word[len(prefix) :]
        if not only_letters(r):
            continue
        last = prefix + "ا" + r
        if pos + 1 < len(w) and w[pos + 1] == last:
            yield pos, r, "pair", None
        if pos + 2 < len(w) and w[pos + 2] == last:
            mid = w[pos + 1]
            if mid == last:
                continue
            match = "other"
            if mid.startswith(prefix) and sorted(mid) == sorted(last):
                match = "anagram"
                for j, v in enumerate(variations(r)[1:], 1):
                    if prefix + v == mid:
                        match = f"slot{j}"
                        break
            yield pos, r, match, mid


def intro(w, i, width):
    if len(w) != i + width:
        return ""
    if i == 1 and w[0] == "هو":
        return "hu"
    if i == 2 and w[:2] == ["بسم", "الله"]:
        return "bism"
    return ""


def cooccurrences(k, n, w, hits):
    for a, b in combinations(hits, 2):
        i, r, x, _ = a
        j, s, y, _ = b
        if s == r or not {x, y} <= {"slot1", "pair"}:
            continue
        width = 2 if x == "pair" else 3
        between = w[i + width : j]
        if j < i + width:
            continue
        gap = len(between)
        wa = gap == 1 and between[0].startswith("و")
        free = gap == 2 and between[0] == "و"
        yield [k, n, i + 1, j + 1, r, s, x, y, gap, wa, free]


def collect(records, article=True):
    events = defaultdict(lambda: defaultdict(list))
    both = []
    exact = []
    for k, n, t in records:
        w = t.split()
        hits = list(detect(w, article))
        if not hits:
            continue
        for i, r, typ, mid in hits:
            pre = intro(w, i, 2 if typ == "pair" else 3)
            if pre:
                exact.append([k, n, r, typ, pre])
            events[typ][r].append([k, n, i + 1, mid, pre])
        both.extend(cooccurrences(k, n, w, hits))
    total = {}
    for name, d in sorted(events.items()):
        total[name] = dict(types=len(d), n=sum(map(len, d.values())))
    pairs = [a for a in both if a[6] == a[7] == "pair"]
    desc = {}
    for label, values in [("only_pairs", pairs), ("incl_filled", both)]:
        desc[label] = dict(
            any=len(values),
            paragraphs=len({tuple(z[:2]) for z in values}),
            gap1=sum(z[8] == 1 for z in values),
            wa=sum(z[9] for z in values),
            free=sum(z[10] for z in values),
            known=sum({z[4], z[5]} == set(KNOWN) for z in values),
        )
    return dict(
        total=total, events=events, complete=exact, connections=both, counts=desc
    )


def letters(r):
    return [r, variations(r)[1], variations(r)[0]]


def comparisons(a, b):
    src = set(a["events"].get("pair", {}))
    target = b["events"]
    out = {}
    for label, subset in [
        ("all", src),
        ("single", {r for r in src if "ا" not in r}),
        ("final_ya", {r for r in src if r[-1] == "ي"}),
        ("other", src - set(KNOWN)),
        ("other_final", {r for r in src - set(KNOWN) if r[-1] == "ي"}),
        ("complete", {r for k, n, r, typ, p in a["complete"] if typ == "pair"}),
    ]:
        row = {}
        for j in ["slot1", "slot2", "slot3", "anagram", "other"]:
            data = target.get(j, {})
            found = sorted(subset & data.keys())
            complete = sorted(r for r in found if any(v[-1] for v in data[r]))
            row[j] = dict(
                hits=found,
                complete=complete,
                occurrences=sum(len(data[r]) for r in found),
            )
        out[label] = dict(n=len(subset), bases=sorted(subset), result=row)
    return out


def library(folder):
    # Every original-script paragraph including front matter. Never span elements.
    for vol in FILES:
        for i, p in enumerate((q for q in get(folder, vol).iter() if tag(q) == "p"), 1):
            anchor = p.find("./{*}a[@class='sf']")
            key = anchor.get("id") if anchor is not None else f"p{i}"
            yield vol, key, normalize("".join(p.itertext()))


def series(source):
    r = sorted(source["events"]["pair"])
    x = {"bases": {v: num(v) for v in r}}
    x["differences"] = [
        [i, j] for i, j in combinations(r, 2) if abs(num(i) - num(j)) == 93
    ]
    x["either"] = [i for i in r if num(i) in [110, 17]]
    x["linked"] = [e for e in source["connections"] if abs(num(e[4]) - num(e[5])) == 93]
    return x


def calendar():
    assert list(map(num, YEAR)) == list(range(1, 20))
    pairs = []
    for i, (s, t) in enumerate(pairwise(YEAR), 1):
        if only_letters(s) and t == "ا" + s:
            pairs.append([i, s, variations(s)[1], t, i + 1])
    assert pairs == [[17, "بهي", "باهي", "ابهي", 18]]
    return dict(labels=YEAR, forms=pairs)


def verdict(first, second):
    a, b = first, second

    def scores(x, y):
        return dict(
            same=sum(u == r for u, r in zip(x, y)),
            offset=sum(u - r == 93 for u, r in zip(x, y)),
        )

    rows = {}
    for lab, func in [
        ("letters", len),
        ("value", num),
        ("initial", lambda w: num(w[0])),
        ("terminal", lambda w: num(w[-1])),
    ]:
        x = list(map(func, a))
        y = list(map(func, b))
        dist = [scores(x, y[i:] + y[:i]) for i in range(19)]
        complete = [int(y[i] in (x[i], x[i] - 93)) for i in range(19)]
        rows[lab] = dict(
            first=x,
            second=y,
            observed=dist[0],
            shifts=dist,
            top={v: sum(c[v] >= dist[0][v] for c in dist) for v in ("same", "offset")},
            aligned=sum(complete),
        )
    for lab, pos in [("initial", 0), ("terminal", -1)]:
        matches = [
            sum(u[pos] == v[pos] for u, v in zip(a, b[i:] + b[:i])) for i in range(19)
        ]
        rows[lab]["written_identity"] = dict(observed=matches[0], shifts=matches)
    return rows


def bodies(data, source):
    catalog = defaultdict(list)
    for k, n, r, t, pre in source["complete"]:
        if t == "slot1" and r in KNOWN:
            catalog[r].append((k, n))
    keep = {k: n for cat in catalog.values() for k, n in cat}
    words = defaultdict(list)
    for k, n, t in cache(data):
        if k in keep and n > keep[k]:
            words[k].extend((p, n, j) for j, p in enumerate(t.split(), 1))
    ledger = {
        k: dict(
            invocation=n,
            family=family(k),
            count=len(words[k]),
            blocks=[
                dict(
                    start=row[0][1:],
                    stop=row[-1][1:],
                    digest=stable(" ".join(p for p, i, j in row)),
                    n=len(row),
                )
                for row in (words[k][:19], words[k][19:38])
                if row
            ],
        )
        for k, n in keep.items()
    }
    scores = []
    for (k, i), (q, j) in product(*[catalog[r] for r in KNOWN]):
        row = []
        for start in [0, 19]:
            x, y = ([u[0] for u in words[b][start : start + 19]] for b in (k, q))
            row.append(verdict(x, y) if len(x) == len(y) == 19 else None)
        scores.append(dict(keys=[k, q], blocks=row))
    return dict(sites=ledger, comparisons=scores)


def validate():
    a = "القدر الاقدر"
    b = "القدر القادر الاقدر"
    c = "العلم الاعلم"
    d = "العلم العالم الاعلم"
    left = collect([("T", 1, a + " وذكرك " + c), ("U", 1, a + " و ذكرك " + c)])
    assert left["counts"]["only_pairs"] == dict(
        any=2, paragraphs=2, gap1=1, wa=1, free=1, known=0
    )
    trials = collect(
        [
            ("T", 2, "هو " + b),
            ("T", 3, "بسم الله " + d),
            ("T", 4, b.replace("القادر", "القاهر")),
        ]
    )
    row = comparisons(left, trials)["all"]["result"]
    assert row["slot1"]["hits"] == sorted(["قدر", "علم"])
    assert row["slot1"]["occurrences"] == 2 and row["other"]["occurrences"] == 1
    assert len(trials["complete"]) == 2


def run(folder, original, related, path, collection):
    validate()
    sources = {
        "BB": [],
        "BH": [],
        "AB": list(cache(related, True)),
        "Q": list(quran(path)),
        "BRL": list(library(folder)),
    }
    for k, n, t in cache(original):
        sources[k[:2]].append((k, n, t))
    shared = {}
    for key, article in [("articles", True), ("bare", False)]:
        tables = {lab: collect(rows, article) for lab, rows in sources.items()}
        links = {
            u + "-" + v: comparisons(a, b)
            for u, a in tables.items()
            for v, b in tables.items()
        }
        shared[key] = dict(tables=tables, links=links)
    data = shared["articles"]["tables"]
    duos = data["BB"]["connections"]
    assert any(e[:6] == ["BB00052", 11, 7, 10, *KNOWN] for e in duos)
    detail = {
        r: dict(
            words=letters(r),
            totals=[num(w) for w in letters(r)],
            articles=[num("ال" + w) for w in letters(r)],
        )
        for r in KNOWN
    }
    loc = {}
    for k, i, t in all_original(Path(collection)):
        if (k, i) == ("BB00052", 11):
            assert (
                normalize(t).split()[5:11]
                == "اسمك العلي الاعلي وذكرك البهي الابهي".split()
            )
            loc[k] = " ".join(t.split()[5:11])
        if k in ["BH00232", "BH00512", "BH00746", "BH11652"] and i == {
            "BH00746": 3
        }.get(k, 1):
            loc[k] = t
    assert len(loc) == 5
    return dict(
        sets=shared,
        known=detail,
        forms=loc,
        years=calendar(),
        difference={k: series(d) for k, d in data.items()},
        continuation=bodies(original, data["BH"]),
    )


if __name__ == "__main__":
    save(Path(sys.argv[6]) / "joined.json.gz", run(*sys.argv[1:6]))
