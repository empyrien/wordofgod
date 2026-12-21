"""A concordance for the attribute words of the Báb's six prayers."""

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import permutations, product, combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "when-four-hundred"))
import corpus as c  # noqa: E402

FAMILY = {
    r["pin"]: r["main"] for r in c.read(HERE.parent / "text-families/components.csv")
}
HEAD = "فرد حي قيوم حكم عدل قدوس".split()
START = [4, 16, 25, 32, 49, 75]
ATTR = "فردانيت ربانيت ديموميت حماديت ياقوتيت قدوسيت يمين وصافيت مجاديت حق كافوريت ملاكيت عظاميت ديانيت لاهوتيت قيوميت ديهوريت وحدانيت سبوحيت".split()
SECTIONS = [g for g, h in enumerate(HEAD, 1) for _ in h]
assert "".join(s[0] for s in ATTR) == "".join(HEAD)
WORK = "BB00038"
ACTIVE = tuple(i for i in range(1, 20) if i != 5)


def terms(stem):
    independent = [stem[:-1] + t for t in "ةه"] if stem.endswith("يت") else [stem]
    for a, b in product(("", "و", "ف"), ("", "ب")):
        for suffix in ("ك", "كم", "ه", "ها", "هم", "نا", "ي"):
            yield a + b + stem + suffix
        for article, word in product(("", "ال"), independent):
            yield a + b + article + word


def lookup(stems):
    d = defaultdict(list)
    for slot, stem in enumerate(stems, 1):
        for word in sorted(set(terms(stem))):
            d[word].append(slot)
    return dict(d)


def matches(ps, index):
    for p, s in enumerate(ps, 1):
        w = c.inv.normalize(s).split()
        if not any(token in index for token in w):
            continue
        for i, token in enumerate(w, 1):
            if token in index:
                yield p, i, token, index[token]


def summary(values, observed):
    freq = Counter(values)
    assert observed in freq
    better = sum(n for v, n in freq.items() if v > observed)
    return dict(
        score=observed,
        better=better,
        tied=freq[observed],
        at_least=better + freq[observed],
        total=freq.total(),
        distribution=dict(sorted(freq.items())),
    )


def arrangements(stems):
    d = defaultdict(list)
    for i in ACTIVE:
        d[stems[i - 1][0]].append(i)
    for assigned in product(*(list(permutations(v)) for v in d.values())):
        swapped = {}
        for slots, items in zip(d.values(), assigned):
            for slot, item in zip(slots, items):
                swapped[item] = SECTIONS[slot - 1]
        yield swapped


def evaluate(stems, places):
    def hits(home):
        return [slot for slot in ACTIVE if home[slot] in places[slot]]

    target = {slot: SECTIONS[slot - 1] for slot in ACTIVE}
    chosen = hits(target)
    alone = [s for s in chosen if len(places[s]) == 1]
    orders = list(arrangements(stems))
    groups = [
        {i: o[SECTIONS[i - 1] - 1] for i in ACTIVE} for o in permutations(range(1, 7))
    ]
    result = {
        "hits": chosen,
        "prayers": sorted({target[i] for i in chosen}),
        "unique": alone,
    }
    for key, options in [("initial", orders), ("chapter", groups)]:
        result[key] = summary((len(hits(d)) for d in options), len(chosen))
        result[key + "_only"] = summary(
            (sum(len(places[s]) == 1 for s in hits(d)) for d in options), len(alone)
        )
    first = result["initial"]
    result["qualifies"] = (
        len(chosen) >= 6
        and len(result["prayers"]) >= 4
        and len(alone) >= 3
        and first["at_least"] * 40 <= first["total"]
    )
    return result


def internal(ps, out):
    assert [c.inv.normalize(ps[p - 1]).split()[:3] for p in START] == [
        ["يا", h, "الدعاء"] for h in HEAD
    ]
    results = {}
    rows = []
    details = []
    for a, b in product(("حق", "عقل"), ("ديهوريت", "دهوريت")):
        stems = ATTR.copy()
        stems[9] = a
        stems[16] = b
        index = lookup(stems)
        for drop in (False, True):
            key = f"{a}-{b}" + ("-omit21" if drop else "")
            counts = defaultdict(Counter)
            for p, i, word, slots in matches(ps, index):
                if p < START[0] or p in START or p == 27 or (drop and p == 21):
                    continue
                g = bisect_right(START, p)
                for slot in slots:
                    counts[slot][g] += 1
                    if not drop and (
                        stems == ATTR or stems[slot - 1] != ATTR[slot - 1]
                    ):
                        details.append((p, i, g, word, slot, stems[slot - 1]))
            results[key] = evaluate(stems, counts)
            for slot, stem in enumerate(stems, 1):
                target = SECTIONS[slot - 1]
                rows.append(
                    dict(
                        run=key,
                        slot=slot,
                        initial=stem[0],
                        stem=stem,
                        prayer=target,
                        header=HEAD[target - 1],
                        **{f"p{g}": counts[slot][g] for g in range(1, 7)},
                        target_count=counts[slot][target],
                        unique=int(set(counts[slot]) == {target}),
                        scored=int(slot != 5),
                    )
                )
    c.write(out / "sections.csv", rows)
    c.write(
        out / "words.csv",
        [
            dict(zip("p i prayer token slot stem".split(), r))
            for r in sorted(set(details))
        ],
    )
    c.save(out / "internal.json", results)
    return results["حق-ديهوريت"]


def ordered(seq):
    # Keep one earliest realization for each possible last slot. One word cannot
    # supply two successive slots, including when a form has two analyses.
    ends = {0: ()}
    for j, (_, _, _, slots) in enumerate(seq):
        old = ends.copy()
        for k in slots:
            best = max((path for prior, path in old.items() if prior < k), key=len)
            new = best + ((j, k),)
            if k not in ends or len(new) > len(ends[k]):
                ends[k] = new
    return max(ends.values(), key=len)


def spans(seq):
    boundaries = [0] + [sum(map(len, HEAD[:t])) for t in range(1, 7)]
    for start, end in combinations(range(7), 2):
        n = boundaries[end] - boundaries[start]
        if end - start < 2 or n < 6:
            continue
        for j in range(len(seq) - n + 1):
            if all(
                k in seq[j + s][-1]
                for s, k in enumerate(range(boundaries[start] + 1, boundaries[end] + 1))
            ):
                yield (start + 1, end, j, n)


def coordinates(seq):
    return " ".join(
        f"{p}.{i}." + "/".join(str(s) for s in slots) for p, i, w, slots in seq
    )


def scan(base, out):
    index = lookup(ATTR)
    assert all(len(v) == 1 for v in index.values())
    top = {}
    all_rows = []
    hits = []
    source = None
    stats = {auth: Counter() for auth in ("BB", "BH")}
    for pin, _, raw in c.inv.records(base):
        if pin == WORK:
            source = c.inv.paragraphs(raw)
        if pin != FAMILY[pin] or pin == FAMILY[WORK]:
            continue
        ps = c.inv.paragraphs(raw)
        if not any(c.inv.normalize(s) for s in ps):
            continue
        seq = list(matches(ps, index))
        auth = pin[:2]
        by = stats[auth]
        by["nonempty"] += 1
        distinct = list(dict.fromkeys(s for _, _, _, slots in seq for s in slots))
        d = len(distinct)
        path = ordered(seq)
        ln = len(path)
        by[f"length_{ln}"] += 1
        by[f"distinct_{d}"] += 1
        by["six_types"] += int(d >= 6)
        by["complete"] += int(ln == 19)
        by["any"] += int(bool(seq))
        by["positions"] += len(seq)
        windows = list(spans(seq)) if d >= 6 else []
        by["short_works"] += int(bool(windows))
        by["windows"] += len(windows)
        for first, last, j, n in windows:
            hits.append(
                dict(
                    pin=pin,
                    first=first,
                    last=last,
                    hit_start=j + 1,
                    length=n,
                    coordinates=coordinates(seq[j : j + n]),
                )
            )
        if seq:
            all_rows.append(
                dict(
                    pin=pin,
                    distinct=d,
                    count=len(seq),
                    length=ln,
                    first=" ".join(map(str, distinct)),
                    ordered=coordinates([seq[j] for j, k in path]),
                    all_hits=coordinates(seq),
                )
            )
    all_rows.sort(key=lambda r: r["pin"])
    c.write(out / "concordance.csv", all_rows)
    c.write(
        out / "adjacent.csv",
        hits,
        "pin first last hit_start length coordinates".split(),
    )
    for auth in stats:
        subset = [r for r in all_rows if r["pin"].startswith(auth)]
        metrics = {}
        for k in ("distinct", "length"):
            best = max(r[k] for r in subset)
            metrics[k] = dict(
                best=best, works=[r["pin"] for r in subset if r[k] == best]
            )
        top[auth] = {"summary": dict(stats[auth]), **metrics}
    c.save(out / "both.json", top)
    assert source
    return source, top


def main(base, out):
    assert __debug__
    out.mkdir(exist_ok=True, parents=True)
    ps, top = scan(base, out)
    print(internal(ps, out))
    for author, data in top.items():
        print(
            author,
            data["summary"],
            [
                (k, data[k]["best"], len(data[k]["works"]))
                for k in ("distinct", "length")
            ],
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
