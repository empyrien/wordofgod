"""Count local links between four attributes and their endpoint words."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "petition-words"))
from directions import c, FAMILY, expand, forms  # noqa: E402

NAMES = "قيوميت قدوسيت ازليت ابديت".split()
STATES = "اوليت اخريت ظاهريت باطنيت".split()
HEADS = [
    "اول بدء بدايه بداية بدايات مبدأ مبدا",
    "اخر ختم نهايه نهاية نهايات منتهي منتهى",
    "ظاهر ظهور ظهورات",
    "باطن بطون بطونات",
]
EXAMPLES = {
    FAMILY[k]
    for k in "BB00005 BB00038 BB00070 BB00110 BB00485 BH00181 BH00267 BH00612 BH05800".split()
}
SUFFIXES = "كه"
ORDER = (1, 2, 3, 4)


def dictionary():
    targets = {}
    ends = defaultdict(lambda: defaultdict(set))
    for suf in SUFFIXES:
        for code, (name, state, heads) in enumerate(zip(NAMES, STATES, HEADS), 1):
            for t in expand(name + suf, False):
                assert t not in targets
                targets[t] = (suf, code)
            for term, article in [
                (state + suf, False),
                *((h, True) for h in heads.split()),
            ]:
                for word in expand(term, article):
                    ends[c.inv.normalize(word)][suf, code, int(not article)].add(term)
    return targets, ends


def relations(pin, p, original, words, targets, ends):
    display = None
    for j, form in enumerate(words):
        if form not in ends:
            continue
        for k in (j - 2, j - 1, j + 1, j + 2):
            if not 0 <= k < len(words):
                continue
            lo, hi = sorted([j, k])
            if hi - lo == 2 and words[lo + 1] != "في":
                continue
            other = words[k]
            for (suf, endpoint, narrow), parses in ends[form].items():
                if len(other) < 5 or not other.endswith("يت" + suf):
                    continue
                code = 0
                if other in targets:
                    ending, code = targets[other]
                    assert ending == suf
                if display is None:
                    display = forms(original)
                yield dict(
                    pin=pin,
                    known=int(pin in EXAMPLES),
                    p=p,
                    attribute_i=k + 1,
                    endpoint_i=j + 1,
                    suffix=suf,
                    attribute=code,
                    endpoint=endpoint,
                    narrow=narrow,
                    spellings=" ".join(sorted(parses)),
                    head_first=int(j < k),
                    distance=hi - lo,
                    text=" ".join(display[lo : hi + 1]),
                )


def study(base):
    targets, ends = dictionary()
    pop = Counter()
    hits = []
    for pin, meta, raw in c.inv.records(base):
        if pin != FAMILY[pin]:
            continue
        nonempty = False
        for p, para in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(para).split()
            nonempty |= bool(w)
            if w:
                hits.extend(relations(pin, p, para, w, targets, ends))
        if nonempty:
            pop[pin[:2] + ("_known" if pin in EXAMPLES else "_other")] += 1
    hits.sort(
        key=lambda r: (
            r["pin"],
            r["p"],
            r["attribute_i"],
            r["endpoint_i"],
            r["endpoint"],
        )
    )
    for n, r in enumerate(hits, 1):
        r["id"] = n
    return pop, hits


def code(r):
    return (r["attribute"], r["endpoint"])


def compact(seq):
    sites = {t for r in seq for t in (r["attribute_i"], r["endpoint_i"])}
    return len(sites) == len(seq) * 2 and max(sites) - min(sites) <= 19


def contexts(links):
    table = defaultdict(list)
    for r in links:
        table[r["pin"], r["p"], r["suffix"]].append(r)
    output = []
    for (pin, p, suf), rows in table.items():
        for n in (2, 4):
            for group in combinations(rows, n):
                if not compact(group):
                    continue
                if (
                    len({r["attribute"] for r in group}) < n
                    or len({r["endpoint"] for r in group}) < n
                ):
                    continue
                row_set = {code(r) for r in group}
                label = "other"
                for rows2, name in [
                    ((1, 2), "first-last"),
                    ((3, 4), "outward-inward"),
                    (ORDER, "all"),
                ]:
                    if row_set == set(zip(rows2, rows2)):
                        label = name
                    if (
                        n == 2
                        and row_set == set(zip(rows2, rows2[::-1]))
                        and len(rows2) == 2
                    ):
                        label = "crossed-" + name
                output.append(
                    dict(
                        pin=pin,
                        p=p,
                        suffix=suf,
                        known=group[0]["known"],
                        size=n,
                        narrow=int(all(r["narrow"] for r in group)),
                        kind=label,
                        codes=" ".join(f"{x}{y}" for x, y in map(code, group)),
                        ids=" ".join(str(r["id"]) for r in group),
                        reading=" | ".join(r["text"] for r in group),
                    )
                )
    return output


def grades(pool, examples, context):
    by_id = {r["id"]: r for r in pool if r["attribute"]}
    pairs = [list(map(int, r["ids"].split())) for r in examples if r["size"] == 2]
    values = []
    for assignment in permutations(ORDER):
        matched = {
            i
            for i, r in by_id.items()
            if assignment[r["attribute"] - 1] == r["endpoint"]
        }
        diagnostic = {(by_id[i]["pin"], by_id[i]["attribute"]) for i in matched}
        primary = {by_id[i]["pin"] for i, j in pairs if i in matched and j in matched}
        values.append(
            dict(
                **context,
                assignment="".join(map(str, assignment)),
                primary=len(primary),
                other=len(diagnostic),
                pins=" ".join(sorted(primary)),
                link_ids=" ".join(map(str, sorted(matched))),
            )
        )
    return values


def report(hits, examples):
    scores = []
    stats = {}
    for suf in SUFFIXES:
        for narrow in (1, 0):
            for known in (1, 0):
                context = dict(suffix=suf, narrow=narrow, known=known)

                def use(r):
                    return (
                        r["suffix"] == suf
                        and r["narrow"] >= narrow
                        and r["known"] == known
                    )

                pool = [r for r in hits if use(r)]
                subset = [r for r in examples if use(r)]
                values = grades(pool, subset, context)
                scores.extend(values)
                actual = [r for r in pool if r["attribute"]]
                summary = dict(
                    controls=len(pool),
                    additional_heads=sum(1 for r in pool if not r["narrow"]),
                    additional_head_first=sum(
                        r["head_first"] for r in pool if not r["narrow"]
                    ),
                    endpoint_first=sum(r["head_first"] for r in pool),
                    multi_parse=sum(" " in r["spellings"] for r in pool),
                    links=len(actual),
                    works=len({r["pin"] for r in actual}),
                    types=Counter(f"{a}{b}" for a, b in map(code, actual)),
                    joint=Counter(r["kind"] for r in subset),
                )
                for key in ("primary", "other"):
                    best = max(r[key] for r in values)
                    original = values[0][key]
                    summary[key] = dict(
                        original=original,
                        at_least=sum(r[key] >= original for r in values),
                        best=best,
                        winners=[v["assignment"] for v in values if v[key] == best],
                        counts=Counter(v[key] for v in values),
                    )
                stats[
                    f"{suf}_{'narrow' if narrow else 'broad'}_{'known' if known else 'other'}"
                ] = summary
    return scores, stats


def main(base, out):
    out.mkdir(exist_ok=True, parents=True)
    pop, hits = study(base)
    links = [r for r in hits if r["attribute"]]
    joint = contexts(links)
    grades, totals = report(hits, joint)
    c.write(out / "all-complements.csv", hits)
    c.write(out / "links.csv", links)
    c.write(out / "together.csv", joint)
    c.write(out / "assignments.csv", grades)
    c.save(out / "summary.json", dict(population=pop, results=totals))
    return pop, totals


if __name__ == "__main__":
    pop, tallies = main(*map(Path, sys.argv[1:]))
    print(pop)
    for key, r in tallies.items():
        print(
            key,
            r["controls"],
            r["endpoint_first"],
            r["links"],
            r["types"],
            r["joint"],
            r["primary"]["original"],
            r["other"]["original"],
        )
