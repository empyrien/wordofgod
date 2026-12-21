"""Test a two-letter substitution and its proposed glosses, preserving the attached particles."""

from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, chain
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired-tens"))
from scan import c, corpora, VALUES, BAD  # noqa: E402

WORDS = dict(Y="ياقوت", N="ناسوت", I="ايقان", H="انسان", A="انعام")
GATES = [int(r["marker"]) for r in c.read(HERE.parent / "names-modes-rhyme/units.csv")]
NAMES = {
    r["pin"]: r["main"] for r in c.read(HERE.parent / "text-families/components.csv")
}
NAMED = {NAMES[x] for x in ("BH00004", "BH00007", "BH00648", "BB00003")}
FOUR = set("YNIH")
CROSSES = set(("IY", "HN", "HY", "IN"))
ARTICLES = tuple(
    (part + pre, part + ("ل" if pre == "لل" else pre[:-2]))
    for part in ("", "و", "ف")
    for pre in ("ال", "بال", "كال", "لل")
)


def value(word):
    return sum(VALUES[x] for x in word)


def dictionary():
    out = {}
    for symbol, root in WORDS.items():
        for pref, particle in ARTICLES:
            out[pref + root] = (
                symbol,
                "exact" if not particle else "attached",
                particle,
            )
        for prefix in ("", "و", "ف"):
            for prep in ("", "ب", "ك", "ل"):
                word = prefix + prep + root
                assert word not in out
                out[word] = (symbol, "bare", prefix + prep)
    return out


LOOK = dictionary()


@lru_cache(maxsize=200000)
def inspect(word):
    # Check the two seven-letter templates with every admitted prefix.
    found = []
    for a, _ in ARTICLES:
        if len(word) != len(a) + 5 or not word.startswith(a):
            continue
        t = word[len(a) :]
        if BAD.search(t):
            continue
        if t[1] == "ا" and t.endswith("وت"):
            found.append(("top", "ال" + t, t[0] + t[2]))
        if t[0] == "ا" and t.endswith("ان"):
            found.append(("bottom", "ال" + t, t[1:3]))
    # The broad letter search uses the single-conjunction rule.
    v = word[1:] if word.startswith(("وال", "فال")) else word
    search = (
        v
        if not BAD.search(v)
        and len(v) >= 4
        and (("ي" in v and "ق" in v) or ("ن" in v and "س" in v))
        else ""
    )
    return found, search


def candidates(v):
    for i, x in enumerate(v):
        if x != "ي":
            continue
        for j in range(i + 1, len(v)):
            if v[j] == "ق":
                yield i, j, v[:i] + "ن" + v[i + 1 : j] + "س" + v[j + 1 :]


def mappings(forms, ctxt):
    out = []
    for word in sorted(forms):
        for i, j, dest in candidates(word):
            if dest not in forms:
                continue
            assert value(word) == value(dest)
            out.append(
                dict(
                    author=ctxt,
                    source=word,
                    other=dest,
                    place1=i + 1,
                    place2=j + 1,
                    value=value(word),
                    source_count=forms[word],
                    other_count=forms[dest],
                )
            )
    return out


def targets(author, k, fam, p, w):
    for i, v in enumerate(w, 1):
        if v not in LOOK:
            continue
        code, kind, part = LOOK[v]
        yield dict(
            author=author,
            pin=k,
            main=int(k == fam),
            family=fam,
            seen=int(fam in NAMED),
            p=p,
            i=i,
            code=code,
            kind=kind,
            particle=part,
            token=v,
        )


def summary_unit(data, label, out):
    # Presence and relative order in a paragraph, or an independently marked gate.
    if len(data) < 2:
        return
    for mode in ("exact", "definite", "all"):
        a = [
            r
            for r in data
            if r["code"] in FOUR
            and (
                mode == "all"
                or (mode == "definite" and r["kind"] != "bare")
                or r["kind"] == "exact"
            )
        ]
        pattern = "".join(r["code"] for r in a)
        if len(set(pattern)) < 2:
            continue
        order = "".join(dict.fromkeys(pattern))
        i = -1
        for code in "HYI":
            i = pattern.find(code, i + 1)
            if i < 0:
                break
        shortest = None
        if not label and FOUR.issubset(pattern):
            for j in range(len(a)):
                end = max(pattern.find(t, j) for t in FOUR)
                if all(t in pattern[j:] for t in FOUR):
                    width = a[end]["i"] - a[j]["i"] + 1
                    if shortest is None or width < shortest:
                        shortest = width
        z = a[0]
        out.append(
            dict(
                author=z["author"],
                pin=z["pin"],
                main=z["main"],
                seen=z["seen"],
                p=label or z["p"],
                mode=mode,
                pattern=pattern,
                order=order,
                hy_i=int(i >= 0),
                four=int(FOUR.issubset(pattern)),
                width=shortest or "",
                within80=int(bool(shortest and shortest <= 80)),
            )
        )


def locs(data):
    for r, s in combinations(data, 2):
        pair = "".join(sorted((r["code"], s["code"])))
        if r["code"] == s["code"]:
            continue
        yield dict(
            author=r["author"],
            pin=r["pin"],
            main=r["main"],
            seen=r["seen"],
            p=r["p"],
            i=r["i"],
            j=s["i"],
            gap=s["i"] - r["i"],
            pair=pair,
            first=r["code"],
            exact=int(r["kind"] == s["kind"] == "exact"),
            definite=int("bare" not in (r["kind"], s["kind"])),
            local=int(s["i"] - r["i"] <= 19),
        )


def new_pairs(auth, k, p, at):
    for word, places in at.items():
        for ix, jx, other in candidates(word):
            if other in at:
                for i in places:
                    for j in at[other]:
                        yield dict(
                            author=auth,
                            pin=k,
                            p=p,
                            source=word,
                            other=other,
                            place1=ix + 1,
                            place2=jx + 1,
                            i=i,
                            j=j,
                            local=int(abs(i - j) <= 19),
                        )


def write(out, name, rows):
    c.write(out / (name + ".csv"), rows)


def main(base, school, history, library, out):
    out.mkdir(exist_ok=True, parents=True)
    a = []
    passages = []
    pairs = []
    hits = []
    recipe = defaultdict(list)
    terms = defaultdict(Counter)
    frames = Counter()
    samples = {}
    coverage = defaultdict(Counter)
    counts = defaultdict(set)
    lib = (("BRL", key, key, False, n, w) for key, n, w in c.library(library))
    for author, k, fam, _, p, w in chain(corpora(base, school, history), lib):
        if not w:
            continue
        records = list(targets(author, k, fam, p, w))
        if k == "BB00003" and p >= GATES[0]:
            recipe[GATES[bisect_right(GATES, p) - 1]].extend(records)
        a.extend(records)
        summary_unit(records, 0, passages)
        pairs.extend(locs(records))
        if k != fam:
            continue
        counts[author].add(k)
        coverage[author]["words"] += len(w)
        coverage[author]["units"] += 1
        at = defaultdict(list)
        for i, word in enumerate(w, 1):
            found, form = inspect(word)
            for where, noun, variable in found:
                key = (author, where, noun, variable)
                frames[key] += 1
                samples.setdefault(key, (k, p, i))
            if form:
                at[form].append(i)
                terms[author][form] += 1
        hits.extend(new_pairs(author, k, p, at))
    gates = []
    for marker, objects in sorted(recipe.items()):
        summary_unit(objects, marker, gates)
    choices = []
    for key, total in sorted(frames.items()):
        author, where, noun, variable = key
        k, p, i = samples[key]
        choices.append(
            dict(
                author=author,
                frame=where,
                noun=noun,
                letters=variable,
                changed=value(variable),
                total=value(noun),
                count=total,
                pin=k,
                p=p,
                i=i,
            )
        )
    options = []
    for auth, vs in sorted(terms.items()):
        options.extend(mappings(vs, auth))
    for name, rows in (
        ("nouns", a),
        ("passages", passages),
        ("in-paragraph", pairs),
        ("units", gates),
        ("templates", choices),
        ("vocabulary", options),
        ("substitutions", hits),
    ):
        write(out, name, rows)
    result = {}
    for auth in sorted(counts):
        ss = dict(**coverage[auth], works=len(counts[auth]))
        opt = [x for x in options if x["author"] == auth]
        ht = [x for x in hits if x["author"] == auth]
        for g, selected in (
            ("available", opt),
            ("in_paragraph", ht),
            ("local", [x for x in ht if x["local"]]),
        ):
            ss[g] = len({(x["source"], x["other"]) for x in selected})
        for m in ("exact", "definite", "all"):
            t = [
                x
                for x in passages
                if x["author"] == auth and x["main"] and x["mode"] == m
            ]
            u = [
                x
                for x in pairs
                if x["author"] == auth and x["main"] and (m == "all" or x[m])
            ]
            ss[m] = dict(
                four=sum(r["four"] for r in t),
                within80=sum(r["within80"] for r in t),
                human_ruby_certainty=sum(r["hy_i"] for r in t),
                links={},
            )
            for v in sorted(CROSSES | {"NY", "HI", "AH", "AI"}):
                rows = [r for r in u if r["pair"] == v]
                ss[m]["links"][v] = {
                    key: len({r["pin"] for r in rows if keep(r)})
                    for key, keep in (
                        ("any", lambda r: True),
                        ("local", lambda r: r["local"]),
                        ("outside", lambda r: r["local"] and not r["seen"]),
                    )
                }
        result[auth] = ss
        print(
            auth,
            {k: v for k, v in ss.items() if k not in ("all", "exact", "definite")},
            ss["all"],
        )
    c.save(out / "totals.json", result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
