"""Parallel verbs. All forward trials are independent of the spelling at the right.
All reverse trials are independent of the word at the left. Trials overlap.
"""

from collections import defaultdict, Counter
from bounty import (
    FOLDER,
    mark,
    value,
    mode,
    position,
    save_zip,
    saved_zip,
    signature,
    save,
)
from sunset import panels, args
from gates import BH

CONNECT = {"ما", "كما", "بما"}
PRAY = {"ان", "بان", "وان"}
FIRST = {"الا", "عليك"}
NAME = set("اقدر احصي اعلم اثني اشهد".split())
SECOND = {"تقدر": "لمحمد", "تكتب": "لهم", "تصلي": "عليهم"}
NONE = "—"


def frames(w):
    for i, bridge in enumerate(w[:-1]):
        if bridge not in CONNECT:
            continue
        for gap in range(1, min(i, 11) + 1):
            j = i - gap
            x = w[j]
            # The most specific trial is also a member of the broad frame.
            short = gap == 2 and bridge != "كما" and w[j + 1] in FIRST
            if gap <= 3:
                for add in (
                    (0, 1) if short and w[i + 1] == "قد" and i + 2 < len(w) else (0,)
                ):
                    k = i + 1 + add
                    label = "after_qad" if add else "direct" if short else "broad"
                    # Nothing after i is used in the branch add==0 to form the prediction.
                    if x.startswith("ا") and len(x) == 4:
                        full = x + "ت"
                        less = x[1:] + "ت"
                        y = full if x.endswith("ي") else less
                        yield j, k, "alif", label, gap, i, y, full, less, 0
                    end = w[k]
                    if end.endswith("ت") and (
                        len(end) == 4 or (len(end) == 5 and end[0] == "ا")
                    ):
                        t = end[:-1]
                        y = t if len(t) == 4 else "ا" + t
                        yield k, j, "undo", label, gap, i, y, t, "ا" + t, 0
            if j == 0 or w[j - 1] not in PRAY or bridge == "بما":
                continue
            k = i + 1
            if x.startswith("ت") and 3 <= len(x) <= 6:
                y = x[1:] + "ت"
                label = "simple" if len(x) == 4 else "extended"
                yield j, k, "ask", label, gap, i, y, y + "ه", y + "ها", 0
                if x in SECOND and k + 1 < len(w):
                    yield (
                        j,
                        k,
                        "two",
                        "simple",
                        gap,
                        i,
                        y + " " + SECOND[x],
                        NONE,
                        NONE,
                        0,
                    )
            # No condition on x at j for this forecast.
            end = w[k]
            for m, suffix in enumerate(["", "ه", "ها"]):
                if len(end) == 4 + len(suffix) and end.endswith("ت" + suffix):
                    yield (
                        k,
                        j,
                        "restore",
                        "simple",
                        gap,
                        i,
                        "ت" + end[:3],
                        NONE,
                        NONE,
                        m,
                    )


def seq(g, k, ps, lang):
    for n, w in ps.items():
        for a, b, task, kind, gap, i, guess, c1, c2, obj in frames(w):
            size = len(guess.split())
            context = w[max(0, b - 5) : b] + ["_"] + w[b + size : b + size + 5]
            val = value(w[a])
            diff = value(guess) - val if size == 1 and val is not None else ""
            direction = int(a < b)
            aux = w[i - 1] if gap == 2 and task in ("alif", "undo") else ""
            yield dict(
                panel="BH" if g in BH else g,
                id=k,
                group=g,
                lang=lang,
                test=task,
                kind=kind,
                start=position(n, a),
                at=" ".join(position(n, b + d) for d in range(size)),
                gap=gap,
                bridge=w[i],
                inner=aux,
                pronoun=obj,
                forward=direction,
                x=w[a],
                guess=guess,
                alternative1=c1,
                alternative2=c2,
                shift=diff,
                adjacent=w[b - 1] if direction else w[b + 1],
                mask=signature(" ".join(context)),
                bb="",
                earlier="",
                para=0,
                work=0,
                lookback=0,
                library="",
                known=0,
                strict=0,
                five="",
            )


def learn(keys, ps, counts, own=None):
    for w in ps.values():
        for j, u in enumerate(w):
            for forward, size in keys.get(u, ()):
                if forward:
                    if j + size >= len(w):
                        continue
                    answer = " ".join(w[j + 1 : j + 1 + size])
                else:
                    if j < size:
                        continue
                    answer = " ".join(w[j - size : j])
                key = (forward, u, size)
                counts[key][answer] += 1
                if own is not None:
                    own[key][answer] += 1


def key(x):
    return int(x["forward"]), x["adjacent"], len(x["guess"].split())


def prompts(rows):
    keys = defaultdict(set)
    for r in rows:
        a, b, c = key(r)
        keys[b].add((a, c))
    return keys


def extra(rows, out):
    earlier = defaultdict(set)
    paragraphs = defaultdict(set)
    for r in saved_zip(out / "bounty-guesses.csv.gz"):
        k = r["id"]
        earlier[k].update(r["at"].split())
        paragraphs[k].add(r["at"].split(".")[0])
    exclusions = set((FOLDER / "reckon-seen.txt").read_text().split())
    for r in rows:
        if r["panel"] != "BH":
            del r["five"]
            continue
        k = r["id"]
        if k in exclusions:
            r["known"] = 1
        if earlier[k].intersection(r["at"].split()):
            r["earlier"] = (r["earlier"] + " bounty").strip()
        if r["at"].split(".")[0] in paragraphs[k]:
            r["para"] = 1
        if r["para"] or r["known"] or r["earlier"]:
            r["strict"] = 0
    return exclusions


def collect(opt):
    table = []
    selected = {}
    examples = {}
    count = Counter()
    for g, k, ps, lang in panels(opt):
        count["BH" if g in BH else g] += 1
        more = list(seq(g, k, ps, lang))
        table.extend(more)
        if g in BH and more:
            selected[k] = ps
        if g == "BB":
            examples[k] = ps
    bh = [r for r in table if r["panel"] == "BH"]
    ex = mark(bh, selected, opt.out, opt.volumes)
    ex.update(extra(table, opt.out))
    keys = prompts(table)
    total = defaultdict(Counter)
    by = defaultdict(list)
    for r in table:
        by[r["id"]].append(r)
    for ps in examples.values():
        learn(keys, ps, total)
    usual = {k: mode(v) for k, v in total.items()}
    for k, rr in by.items():
        if k in examples:
            own = defaultdict(Counter)
            learn(keys, examples[k], own)
            for x in rr:
                x["bb"] = mode(total[key(x)] - own[key(x)])
        else:
            for x in rr:
                x["bb"] = usual.get(key(x), NONE)
    save_zip(opt.out / "reckon-guesses.csv.gz", table)
    save(opt.out / "reckon-sources.json", dict(excluded=sorted(ex), size=count))
    print(len(table), "predictions")
    print(Counter((r["test"], r["kind"], r["strict"]) for r in bh if not r["known"]))


def checks():
    for a, b, delta in (
        ("احصي", "احصيت", 400),
        ("اعلم", "علمت", 399),
        ("اقدر", "قدرت", 399),
        ("اثني", "اثنيت", 400),
    ):
        for hidden in ["انا", b, "قد", ""]:
            z = list(frames([a, "الا", "ما", hidden]))
            assert any(f[2:4] == ("alif", "direct") and f[6] == b for f in z)
            z = list(frames([hidden, "الا", "ما", b]))
            assert any(f[2:4] == ("undo", "direct") and f[6] == a for f in z)
        assert value(b) - value(a) == delta
    for x, z in SECOND.items():
        for op in ("ما", "كما"):
            y = x[1:] + "ت"
            assert value(y) == value(x)
            assert any(
                f[2] == "two" and f[6] == y + " " + z
                for f in frames(["ان", x, "لي", op, "ا", "ب"])
            )
            assert any(
                f[2] == "restore" and f[6] == x
                for f in frames(["ان", "ا", "لي", op, y + "ه"])
            )
    assert not list(frames(["ان", "تحفظ", "لا"]))
    assert not list(frames(["ان", "اعلم", "الا", "ما"]))


if __name__ == "__main__":
    checks()
    collect(args())
