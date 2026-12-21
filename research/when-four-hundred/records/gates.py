"""Prospective gate, noun and voice comparisons with the earlier targets flagged."""

from collections import Counter, defaultdict
from mirror import BH, BASE, OTHER, KNOWN
from sunset import (
    args,
    panels,
    position,
    signature,
    sites,
    flags,
    save,
    save_zip,
    saved_zip,
    mode,
    value,
    SUN,
    T,
    EMPTY,
)
from measure import VERBS

OPEN, FULL = "فتح", "فتحت"
ONE, MANY = "باب", "ابواب"
GATE = {ONE: OPEN, MANY: FULL}
HEADS = {a + w: p for a in ("", "ال") for w, p in GATE.items()}
MEAN = "المعاني"
VOICE = {
    p + a: flag
    for flag, items in [(1, "اني انا انني انت انك"), (-1, "هو انه الذي الله")]
    for a in items.split()
    for p in ("", "و", "ف", "ب")
}
FIRST = {p + x: j for x, j in [("اني", 1), ("انه", -1)] for p in ("", "و", "ف", "ب")}
FOLLOW = {v: (1 if v == b else -1) for v, (a, b) in VERBS.items()}
EXTRA = KNOWN | {"BH00420", "BH02084", "BH02532"}
FAMILY = {"sun": {SUN}, "gate": set(GATE), "meaning": {MEAN}}


def edge(x, letter, up):
    initial = letter == "ا"
    has = x.startswith(letter) if initial else x.endswith(letter)
    if up:
        return EMPTY if has else (letter + x if initial else x + letter)
    if not has or len(x) < 3:
        return EMPTY
    return x[1:] if initial else x[:-1]


def marker(w, target, extended):
    for j in range(target - 1, max(-1, target - 9), -1):
        if w[j] in VOICE:
            return j, VOICE[w[j]]
        if extended and w[j] in FOLLOW:
            return j, FOLLOW[w[j]]
    return -1, 0


def closest(w, i, dont, family):
    for d in range(1, 41):
        for j in (i - d, i + d):
            if j != dont and 0 <= j < len(w) and w[j] in FAMILY[family]:
                return j
    return -1


def morph(d):
    return OPEN if d < 0 else FULL if d > 0 else ""


def relative(j, i):
    return "" if j < 0 else j - i


def positional(j, i, first, second):
    return "" if j < 0 else first if j < i else second


def format_key(particle, first):
    return ("with:" if particle else "without:") + str(first)


def base(test, i, j, trigger, category, stem=""):
    return dict(
        test=test,
        anchor=i,
        answer=j,
        cue=trigger,
        kind=category,
        stem=stem,
        near="",
        model="",
        explicit="",
        previous="",
        solar="",
        relative="",
        sun_delta="",
        other_delta="",
        by_verb="",
        tight=0,
        add1="",
        add400="",
        orientation=0,
    )


def pair_flags(w, i, hidden):
    for j in range(max(1, i - 40), min(i + 41, len(w))):
        if (
            j != hidden
            and j - 1 != hidden
            and w[j - 1] == "و"
            and w[j] in (BASE, OTHER)
        ):
            return 1
    return 0


def generate(w):
    n = len(w)
    pre = []
    for i, x in enumerate(w):
        if x in HEADS and i:
            j = i - 1
            next_word = w[i + 1] if i + 1 < n else ""
            r = base(
                "gate" if x in GATE else "article",
                i,
                j,
                x,
                "science"
                if next_word == "علم"
                else "definite"
                if next_word.startswith("ال")
                else "other",
            )
            r["near"] = next_word
            r["model"] = HEADS[x]
            for name, ext in [("explicit", False), ("previous", True)]:
                _, sign = marker(w, j, ext)
                r[name] = morph(sign)
            u = closest(w, i, j, "sun")
            m = closest(w, i, j, "meaning")
            r.update(
                solar=positional(u, i, OPEN, FULL),
                relative=positional(m, i, OPEN, FULL),
                sun_delta=relative(u, i),
                other_delta=relative(m, i),
                tight=int(u >= 0 and m >= 0 and pair_flags(w, i, j)),
            )
            yield r, x
        if x == MEAN and i + 2 < n and w[i + 1] == "و":
            j = i + 2
            u = closest(w, i, j, "sun")
            h = closest(w, i, j, "gate")
            v = w[h - 1] if h > 0 and h - 1 != j else ""
            r = base(
                "noun",
                i,
                j,
                x,
                "before" if u >= 0 and u < i else "after" if u > i else "none",
            )
            r.update(
                solar=positional(u, i, OTHER, BASE),
                relative=positional(h, i, BASE, OTHER),
                sun_delta=relative(u, i),
                other_delta=relative(h, i),
                by_verb={OPEN: OTHER, FULL: BASE}.get(v, ""),
                tight=int(u >= 0 and h >= 0),
            )
            yield r, MEAN
        if x in FIRST:
            if i + 1 < n:
                for q in reversed(pre):
                    if i - q > 20:
                        break
                    if FIRST[w[q]] == FIRST[x]:
                        continue
                    for ma in (0, 1):
                        a = q + 1 + ma
                        target = i + 1 + ma
                        if target >= n or a >= i or len(w[a]) < 3:
                            continue
                        if ma and (w[q + 1] != "ما" or w[i + 1] != "ما"):
                            continue
                        # In the plain version a visible ما has only two letters
                        # and thus cannot supply the first three-letter form.
                        y = w[a]
                        sign = FIRST[x]
                        r = base(
                            "speaker",
                            q,
                            target,
                            w[q] + " " + x,
                            "ma" if ma else "plain",
                            y,
                        )
                        r.update(
                            add1=edge(y, "ا", sign > 0),
                            add400=edge(y, T, sign > 0),
                            orientation=sign,
                            other_delta=i - q,
                        )
                        yield r, format_key(ma, sign)
            pre.append(i)


def training(w):
    for i, x in enumerate(w):
        if i and x in HEADS:
            yield x, w[i - 1]
        if x == MEAN and i + 2 < len(w) and w[i + 1] == "و":
            yield x, w[i + 2]
        if x in FIRST and i + 1 < len(w):
            yield format_key(0, FIRST[x]), w[i + 1]
            if w[i + 1] == "ما" and i + 2 < len(w):
                yield format_key(1, FIRST[x]), w[i + 2]


def previous(out):
    exclusions = set(EXTRA)
    targets = defaultdict(set)
    para = defaultdict(set)
    for r in saved_zip(out / "mirror-guesses.csv.gz"):
        k = r["id"]
        if r["panel"] != "BH":
            continue
        if r["known"] or r["test"] == "narrow":
            exclusions.add(k)
        targets[k].update(r["at"].split())
        para[k].add(r["at"].split(".")[0])
    return exclusions, targets, para


def rows(g, k, ps, lang, exclude):
    label = "BH" if g in BH else g
    for no, (n, w) in enumerate(ps.items(), 1):
        for r, bench in generate(w):
            i, j = r.pop("anchor"), r.pop("answer")
            sig = " ".join(
                "_" if d == j else w[d]
                for d in range(max(j - 5, 0), min(len(w), j + 6))
            )
            yield dict(
                panel=label,
                id=k,
                group=g,
                lang=lang,
                known=int(k in exclude),
                no=no,
                start=position(n, i),
                at=position(n, j),
                **r,
                ordinary=bench,
                mask=signature(sig),
                earlier="",
                para="",
                work="",
                library="",
                strict=0,
                five="",
            )


def collect(opt):
    exclude, targ, para = previous(opt.out)
    table = []
    per = defaultdict(Counter)
    all0 = defaultdict(Counter)
    original = {}
    counts = Counter()
    points = defaultdict(set)
    for g, k, ps, lang in panels(opt):
        label = "BH" if g in BH else g
        counts[label] += 1
        if label == "BB":
            for w in ps.values():
                for name, reply in training(w):
                    all0[name][reply] += 1
                    per[k, name][reply] += 1
        current = list(rows(g, k, ps, lang, exclude))
        if current and label == "BH":
            original[k] = ps
            for _, n, fmt, _, a, _, j in sites(ps):
                points[k].add(position(n, j))
                para[k].add(str(n))
                if a.test == "sun" and a.length == 19 and fmt == "written":
                    points[k].update(position(n, d) for d in range(j - 4, j))
        table.extend(current)
    flags(table, original, opt.volumes)
    cache = {}
    for r in table:
        del r["five"]
        k = r["id"]
        name = r["ordinary"]
        code = k if r["panel"] == "BB" else "", name
        if code not in cache:
            d = all0[name]
            if code in per:
                d = d - per[code]
            cache[code] = mode(d)
        r["ordinary"] = cache[code]
        if r["panel"] == "BH":
            if r["at"] in targ[k]:
                r["earlier"] = (r["earlier"] + " mirror").strip()
            if r["at"] in points[k]:
                r["earlier"] = (r["earlier"] + " sunset").strip()
            if r["at"].split(".")[0] in para[k]:
                r["para"] = 1
            if r["para"] or r["known"]:
                r["strict"] = 0
    return table, dict(
        counts=counts,
        excluded=sorted(exclude),
        modes={q: mode(v) for q, v in all0.items()},
    )


def checks():
    assert value(FULL) == 888 and value(OPEN) == 488
    for w in [
        "انك اذا فتحت باب علم الحروف",
        "انه هو الذي به اضاء فجر المعاني و التبيان و فتح باب اللقاء",
        "ارسلت لكل واحد منهم لوحا و فيه فتحت ابواب المعاني و البيان و اشرقت من افقه شمس الحقيقة و التبيان",
    ]:
        w = w.split()
        r = next(r for r, _ in generate(w) if r["test"] == "gate")
        assert r["previous"] == w[r["answer"]]
        if r["relative"]:
            assert r["relative"] == r["model"] == w[r["answer"]]
        if "شمس" in w:
            assert r["tight"] and r["solar"] == FULL
        w[r["answer"]] = "س"
        assert next(s for s, _ in generate(w) if s["test"] == "gate") == r
    assert marker(["انه"] + ["س"] * 7, 8, False) == (0, -1)
    assert marker(["انه"] + ["س"] * 8, 9, False) == (-1, 0)
    for w in [
        "انه ما نطق الا بذكري و ثنائي و اني ما انطق",
        "انه شهد لنفسي و اني اشهد لنفسه",
        "اني اشهد لنفسه و انه شهد لنفسي",
    ]:
        w = w.split()
        r = next(r for r, _ in generate(w) if r["test"] == "speaker")
        assert r["add1"] == w[r["answer"]]
    assert edge("اشهد", "ا", True) == edge("شهد", "ت", False) == EMPTY
    assert edge("شهد", T, True) == "شهدت"
    assert not list(generate(["باب"]))
    assert closest(["شمس", "س", "شمس"], 1, -1, "sun") == 0
    assert closest(["شمس", "س", "شمس"], 1, 0, "sun") == 2
    assert (
        next(generate("شمس التبيان عن افق المعاني و البيان".split()))[0]["solar"]
        == OTHER
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    opt = args()
    table, meta = collect(opt)
    save_zip(opt.out / "gate-guesses.csv.gz", table)
    save(opt.out / "gate-sources.json", meta)
    print(len(table), "locations")
    print(
        Counter(
            (r["test"], r["strict"])
            for r in table
            if r["panel"] == "BH" and not r["known"]
        )
    )
