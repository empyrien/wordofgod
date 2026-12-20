"""Open word positions around a recipient and in parallel speech clauses."""

from collections import defaultdict, Counter
from gates import (
    ONE,
    MANY,
    OPEN,
    FULL,
    HEADS,
    FIRST,
    EXTRA,
    MEAN,
    edge,
    T,
    previous,
    BH,
)
from sunset import (
    args,
    flags,
    sites,
    panels,
    save,
    save_zip,
    saved_zip,
    position,
    value,
    mode,
    signature,
)

UPON = "علي"
GOD = "الله"
OPENS = "يفتح"
WORDS = {OPENS, OPEN, FULL, "ليفتح"}
NEW = EXTRA | {
    "BH03371",
    "BH08450",
    "BH02386",
    "BH01640",
    "BH01241",
    "BH02736",
    "BH07783",
}


def swap(x, letter):
    remove = x.startswith(letter) if letter == "ا" else x.endswith(letter)
    return edge(x, letter, not remove), (-1 if remove else 1)


def cases(w):
    speech = []
    n = len(w)
    for i, t in enumerate(w):
        if t in (ONE, MANY):
            j = next(
                (i - h for h in range(2, 5) if i >= h + 1 and w[i - h] == UPON), -1
            )
            if j >= 1:
                yield "before", j, j - 1, t, i - j - 1, ""
                if j >= 2:
                    yield "space", j, j - 2, t, i - j - 1, ""
                    if w[j - 1] == GOD:
                        yield "god", j, j - 2, t, i - j - 1, ""
        if t == UPON and i:
            j = i - 2 if w[i - 1] == GOD else i - 1
            if j >= 0 and w[j] in WORDS:
                for h in range(1, 4):
                    if i + h + 1 < n:
                        yield (
                            "after",
                            i,
                            i + h + 1,
                            w[j],
                            h,
                            "god" if j == i - 2 else "plain",
                        )
        if t == "ما" and i + 2 < n and w[i + 2] == "الا":
            for j in reversed(speech):
                if i - j > 20:
                    break
                if i - j >= 3:
                    a = FIRST.get(w[j - 1]) if j else None
                    b = FIRST.get(w[i - 1])
                    cue = (
                        "up"
                        if (a, b) == (-1, 1)
                        else "down"
                        if (a, b) == (1, -1)
                        else ""
                    )
                    yield "speech", j, i + 1, w[j + 1], i - j, cue
            if len(w[i + 1]) >= 3:
                speech.append(i)


def bench(test, x, h, cue):
    if test == "speech":
        return "speech"
    if test == "after":
        return (test, x, h, cue)
    return test, x, h


def table(g, k, ps, lang, exclude):
    panel = "BH" if g in BH else g
    for no, (n, w) in enumerate(ps.items(), 1):
        for test, i, j, x, h, cue in cases(w):
            model = alt = ""
            amt = amt2 = ""
            if test == "speech":
                model, s = swap(x, "ا")
                alt, b = swap(x, T)
                if (v := value(x)) is not None:
                    amt, amt2 = v + s, v + 400 * b
            elif test == "after":
                model, alt = MANY, ONE
                amt, amt2 = value(model), value(alt)
            else:
                model, alt = OPENS, "تفتح"
                amt, amt2 = value(model), value(alt)
            mask = signature(
                " ".join(
                    "_" if q == j else w[q]
                    for q in range(max(0, j - 4), min(j + 5, len(w)))
                )
            )
            yield dict(
                panel=panel,
                id=k,
                group=g,
                lang=lang,
                no=no,
                known=int(k in exclude),
                test=test,
                anchor=position(n, i),
                at=position(n, j),
                cue=x,
                gap=h,
                kind=cue,
                guess=model,
                other=alt,
                target=amt,
                alternative=amt2,
                ordinary=bench(test, x, h, cue),
                mask=mask,
                earlier="",
                para="",
                work="",
                library="",
                strict=0,
                five="",
            )


def gates(out):
    excluded, targets, para = previous(out)
    used = defaultdict(set)
    cues = defaultdict(set)
    for r in saved_zip(out / "gate-guesses.csv.gz"):
        if r["panel"] != "BH":
            continue
        k = r["id"]
        used[k].add(r["at"])
        para[k].add(r["at"].split(".")[0])
        n, i = map(int, r["start"].split("."))
        cues[k].add(r["start"])
        if r["test"] == "speaker":
            cues[k].add(position(n, i + int(r["kind"] == "ma")))
            cues[k].add(position(n, i + int(r["other_delta"]) - 1))
        else:
            cues[k].add(position(n, i))
            for column in ("sun_delta", "other_delta"):
                if r[column]:
                    cues[k].add(position(n, i + int(r[column]) - 1))
            if r["test"] == "noun" and r["by_verb"]:
                cues[k].add(position(n, i + int(r["other_delta"]) - 2))
    return excluded | NEW, targets, used, cues, para


def get(opt):
    excluded, targets, used, cues, para = gates(opt.out)
    solar = defaultdict(set)
    select = {}
    rows = []
    learned = defaultdict(Counter)
    own = defaultdict(Counter)
    sizes = Counter()
    for g, k, ps, lang in panels(opt):
        sizes["BH" if g in BH else g] += 1
        if g == "BB":
            for w in ps.values():
                for test, i, j, x, h, cue in cases(w):
                    if test != "speech":
                        key = bench(test, x, h, cue)
                        learned[key][w[j]] += 1
                        own[k, key][w[j]] += 1
                for a, b, c in zip(w, w[1:], w[2:]):
                    if a == "ما" and c == "الا":
                        learned["speech"][b] += 1
                        own[k, "speech"][b] += 1
        added = list(table(g, k, ps, lang, excluded))
        if added and g in BH:
            select[k] = ps
            for _, n, fmt, _, a, _, j in sites(ps):
                solar[k].add(position(n, j))
                para[k].add(str(n))
                if a.test == "sun" and a.length == 19 and fmt == "written":
                    solar[k].update(position(n, d) for d in range(j - 4, j))
            for n, w in ps.items():
                for i, x in enumerate(w):
                    if x in HEADS and i:
                        # Guard every possible look-back site for a gate forecast.
                        cues[k].update(
                            position(n, j) for j in range(max(0, i - 9), i - 1)
                        )
                    if x == MEAN and i + 2 < len(w) and w[i + 1] == "و":
                        cues[k].add(position(n, i + 1))
        rows.extend(added)
    flags(rows, select, opt.volumes)
    cache = {}
    for r in rows:
        del r["five"]
        k = r["id"]
        name = r["ordinary"]
        code = k if r["panel"] == "BB" else "", name
        if code not in cache:
            d = learned[name]
            if code in own:
                d = d - own[code]
            cache[code] = mode(d)
        r["ordinary"] = cache[code]
        if r["panel"] == "BH":
            for label, db in [("sunset", solar), ("mirror", targets), ("gate", used)]:
                if r["at"] in db[k]:
                    r["earlier"] = (r["earlier"] + " " + label).strip()
            r["gate_cue"] = int(r["at"] in cues[k])
            if r["at"].split(".")[0] in para[k]:
                r["para"] = 1
            if r["known"] or r["para"] or r["gate_cue"]:
                r["strict"] = 0
        else:
            r["gate_cue"] = ""
    return rows, dict(excluded=sorted(excluded), sizes=sizes)


def checks():
    assert [
        value(x) - value(OPEN) for x in (OPENS, OPEN, FULL, "ليفتح", "تفتح", "افتح")
    ] == [10, 0, 400, 40, 400, 1]
    for n, x in enumerate(
        [
            "يفتح علي قلب ابواب",
            "يفتح الله علي قلب من ابواب",
            "يفتح الله علي قلب من يشاء ابواب",
        ],
        1,
    ):
        w = x.split()
        rules = {c[0]: c for c in cases(w) if c[4] == n}
        assert rules["after"][2] == len(w) - 1
        assert rules["before"][2] == int(n > 1)
        if n > 1:
            assert rules["god"][2] == 0
    assert list(cases("ما نطق الا بثنائي و اني ما انطق الا بذكره".split()))[0][2] == 7
    assert list(cases("ما نطق الا ما ا الا".split()))[0][2] == 4
    assert list(cases("علي قوم ابواب".split())) == []
    assert not list(cases("س علي من بيده امر كل باب".split()))
    assert swap("اتكلم", "ا") == ("تكلم", -1)
    assert swap("فتحت", T) == (OPEN, -1)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    opts = args()
    rows, src = get(opts)
    save_zip(opts.out / "middle-guesses.csv.gz", rows)
    save(opts.out / "middle-sources.json", src)
    print(
        len(rows),
        Counter(r["test"] for r in rows if not r["known"] and r["panel"] == "BH"),
    )
