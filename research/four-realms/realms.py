"""Trace the four noun slots and the words placed beside them, always within paragraphs."""

from collections import Counter, defaultdict
from itertools import permutations
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "when-four-hundred"))
import corpus as c  # noqa: E402

REALMS = "لاهوت جبروت ملكوت ناسوت".split()
IMAGES = "افتاب شمس بدر نجم".split()
SEED = IMAGES[:2] + ["بذر", IMAGES[3]]
AFTER = "تابان رخشان سطعان لمعان".split()
ORIGIN = "BH00648"
AUTHORS = ("BB", "BH")


def words(terms):
    return {
        con + pre + t: t
        for t in terms
        for con in ("", "ف", "و")
        for pre in ("", "ال", "ل", "ب", "ك", "لل", "لال", "بال", "كال")
    }


WORLDS = words(REALMS)
BODIES = words(set(IMAGES + SEED))
CONTEXT = {**BODIES, **words(["بهر", "به"])}


def investigate(w):
    marks = [(i, WORLDS[t]) for i, t in enumerate(w) if t in WORLDS]
    for j in range(len(marks) - 3):
        m = marks[j : j + 4]
        s = m[0][0]
        e = m[-1][0]
        order = [x for h, x in m]
        if len(set(order)) != 4 or e - s >= 80:
            continue
        left = marks[j - 1][0] if j else -1
        images = {}
        post = {}
        locations = []
        for pos, realm in m:
            indices = range(pos - 1, max(left, pos - 13), -1)
            ix = next((h for h in indices if w[h] in BODIES), None)
            images[realm] = BODIES[w[ix]] if ix is not None else "-"
            locations.append(str(ix + 1) if ix is not None else "-")
            post[realm] = w[pos + 1] if pos + 1 < len(w) else "-"
            left = pos
        actual = [images[k] for k in REALMS]
        after = [post[k] for k in REALMS]
        yield dict(
            start=s + 1,
            end=e + 1,
            order=" ".join(order),
            predicted_order=int(order == REALMS),
            positions=" ".join(str(i + 1) for i, _ in m),
            image_positions=" ".join(locations),
            images=" ".join(images[k] for k in order),
            following=" ".join(post[k] for k in order),
            by_realm=" ".join(actual),
            moon=fit(actual, IMAGES),
            seed=fit(actual, SEED),
            post=fit(after, AFTER),
            full=int(order == REALMS and actual == IMAGES),
            seed_full=int(order == REALMS and actual == SEED),
        )


def fit(actual, assigned):
    return sum(x == y for x, y in zip(actual, assigned, strict=True))


def context(w):
    # The comparison permits bound particles or an article as in the main task.
    # Additional rows show exact bare strings, without the allowance.
    suns = []
    for i, t in enumerate(w):
        mid = CONTEXT.get(t)
        if not mid:
            continue
        if mid == "شمس":
            suns.append(i)
        if mid == "به" and w[i + 1 : i + 2] == ["هر"]:
            mid = "به هر"
        if mid not in {"بذر", "بدر", "بهر", "به هر"}:
            continue
        length = len(mid.split())
        a = i + length
        for form in ["marked", "exact"] if w[i:a] == mid.split() else ["marked"]:
            yield (mid, form, "alone", i + 1)
            if w[a : a + 1] == ["ظهور"]:
                yield (mid, form, "appearance", i + 1)
                if w[a + 1 : a + 2] == ["تجلي"]:
                    yield (mid, form, "appearance-radiance", i + 1)
            if mid not in {"بذر", "بدر"}:
                continue
            for s in reversed(suns):
                if i - s >= 39:
                    break
                if form == "exact" and w[s] != "شمس":
                    continue
                if any(
                    (u == "نجم" if form == "exact" else BODIES.get(u) == "نجم")
                    for u in w[i + 1 : s + 40]
                ):
                    yield (mid, form, "sun-to-star", i + 1)
                    break


def scan(collection):
    fam = {
        x["pin"]: x["main"]
        for x in c.read(HERE.parent / "text-families/components.csv")
    }
    lang = {
        x["pin"]: x["catalogue_language"]
        for x in c.read(HERE.parent / "partial-inventory/coverage.csv")
    }
    freq = Counter()
    members = defaultdict(set)
    firsts = []
    allrows = []
    spans = {}
    examples = []
    for pin, _, raw in c.inv.records(collection):
        rep = fam[pin] == pin
        seed = fam[pin] == fam[ORIGIN]
        keep = rep and not seed
        seen = False
        for p, para in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(para).split()
            if keep:
                for mid, form, test, pos in context(w):
                    label = (pin[:2], mid, form, test)
                    freq[label] += 1
                    members[label].add(pin)
                    if test != "alone" and form == "marked":
                        examples.append(
                            dict(
                                pin=pin,
                                paragraph=p,
                                position=pos,
                                word=mid,
                                pattern=test,
                            )
                        )
            for m in investigate(w):
                first = int(keep and not seen)
                row = dict(
                    pin=pin,
                    paragraph=p,
                    language=lang[pin],
                    family=fam[pin],
                    discovery=int(seed),
                    main=int(rep),
                    primary=first,
                    **m,
                )
                allrows.append(row)
                if first:
                    firsts.append(row)
                    left = m["start"] - 1
                    right = m["end"]
                    spans[pin] = w[left:right]
                seen = True
    summary = []
    for a in AUTHORS:
        for term in ("بدر", "بذر", "بهر", "به هر"):
            for form in ("exact", "marked"):
                for test in (
                    "alone",
                    "appearance",
                    "appearance-radiance",
                    "sun-to-star",
                ):
                    if test == "sun-to-star" and term not in ("بدر", "بذر"):
                        continue
                    label = (a, term, form, test)
                    summary.append(
                        dict(
                            author=a,
                            term=term,
                            form=form,
                            pattern=test,
                            families=len(members[label]),
                            positions=freq[label],
                        )
                    )

    def coord(r):
        return (r["pin"], r["paragraph"], r["start"])

    assert set(lang) == set(fam)
    assert len({r["pin"] for r in firsts}) == len(firsts)
    assert any(
        r["pin"] == ORIGIN
        and r["paragraph"] == 2
        and r["seed_full"] == 1
        and r["post"] == 4
        for r in allrows
    )
    return (
        sorted(allrows, key=coord),
        sorted(firsts, key=coord),
        summary,
        sorted(
            examples,
            key=lambda r: (r["pin"], r["paragraph"], r["position"], r["pattern"]),
        ),
        spans,
    )


def fisher(h, n, b, m):
    # Greater proportion in the BH sample, margins fixed.
    success = h + b
    numerator = sum(
        comb(n, k) * comb(m, success - k) for k in range(h, min(n, success) + 1)
    )
    return numerator / comb(n + m, success)


def compare(group, anyhit=None):
    info = {}
    for name in AUTHORS:
        g = [r for r in group if r["pin"][:2] == name]
        hits = sum(
            (r["pin"] in anyhit) if anyhit is not None else r["predicted_order"]
            for r in g
        )
        info[name] = dict(n=len(g), hits=hits)
    h, b = info["BH"], info["BB"]
    info["eligible"] = min(h["n"], b["n"]) >= 8
    info["one_sided"] = fisher(h["hits"], h["n"], b["hits"], b["n"])
    return info


def analyze(rows, primary):
    out = {}
    ranks = []
    anyhit = {r["family"] for r in rows if r["predicted_order"] and not r["discovery"]}
    for language in ("all", "Ara", "Per", "mixed"):
        chosen = [r for r in primary if language == "all" or r["language"] == language]
        out[language] = dict(
            leading=compare(chosen), any_member=compare(chosen, anyhit)
        )
    # A second alternative includes families whose retained main copy lacks a qualifying window.
    any_rows = [
        dict(pin=k, predicted_order=int(k in anyhit))
        for k in sorted({r["family"] for r in rows if not r["discovery"]})
    ]
    out["all_families_any_copy"] = compare(any_rows)
    for a in AUTHORS:
        g = [r for r in primary if r["pin"].startswith(a)]
        out[a] = dict(
            orders=Counter(r["order"] for r in g),
            scores={
                k: Counter(str(r[k]) for r in g)
                for k in ("moon", "seed", "post", "full", "seed_full")
            },
        )
        for version, terms in [("moon", IMAGES), ("seed", SEED)]:
            for perm in permutations(terms):
                scores = [fit(r["by_realm"].split(), perm) for r in g]
                ranks.append(
                    dict(
                        author=a,
                        hypothesis=version,
                        assignment=" ".join(perm),
                        specified=int(list(perm) == terms),
                        slots=sum(scores),
                        full=sum(n == 4 for n in scores),
                    )
                )
    return out, ranks


def main(collection, out):
    out.mkdir(exist_ok=True, parents=True)
    rows, primary, summary, examples, spans = scan(collection)
    results, ranks = analyze(rows, primary)
    c.write(out / "windows.csv", rows)
    c.write(out / "contexts.csv", summary)
    c.write(out / "parallels.csv", examples)
    c.write(out / "permutations.csv", ranks)
    c.save(out / "results.json", results)
    print(len(rows), "windows,", len(primary), "primary")
    for key in ("all", "Ara", "Per", "mixed", "all_families_any_copy"):
        print(key, results[key])
    for a in AUTHORS:
        print(a, results[a])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
