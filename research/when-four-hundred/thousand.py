"""The bracketed word, the price of alif and a separate test of the following 110."""

from collections import Counter, defaultdict
from corpus import HERE, read, write, position, save
from face import older, DROP
from horizon import V
from named import TABLE
from measure import signature
from hearing import mode, verify
from rain import panels, parse
from four_places import value
from freeze import windows, duplicates

EARLY = DROP | set(
    "BH08342 BB00004 BB00006 BB00067 BB00247 BB00365 BH00057 BH00098 BH01658 BH01739 BH03001 BH03138 BH04019 BH05429 BH06143 BH09350 BH09769".split()
)
HEADS = {
    p + w: letter
    for w, letter in TABLE.items()
    for p in ("", "ال", "ل", "بال", "وال", "و")
}
SUN, APP, ON = "شمس", "الظهور", "علي"
FORMS = set(V.values())
CUES = {"احرف", "حروف", "الحروف"}
SEEDS = {"BH00004", "BB00365"}
BLANK = "∅"


def signals(w, i):
    end = w[i + 1 : i + 6]
    for t in ("sun", "pair", "appearance"):
        if (
            (t == "sun" and SUN in end)
            or (t == "appearance" and (APP in end or "ظهور" in end))
            or (
                t == "pair" and any(a == SUN and b == APP for a, b in zip(end, end[1:]))
            )
        ):
            yield t


def probes(w):
    """Identify coordinates. Score any unavailable position as a miss unless an answer is explicitly required."""
    letters = False
    for i, x in enumerate(w):
        if x in CUES:
            letters = True
        if i and x in HEADS and w[i - 1] in ("حرف", "بحرف"):
            tag = "alif" if HEADS[x] == "ا" else "other"
            yield tag, i, (i - 5,), V["+"], ""
            yield tag + "_span", i, tuple(range(i - 5, i)), V["+"], ""
            for j in range(max(1, i - 5), i):
                if w[j - 1] == "قد":
                    yield tag + "_qad", i, (j,), V["+"], ""
        if x == "قد" and i and w[i - 1] == "التي":
            yield "relative", i, (i + 1,), V["+"], ""
            if letters:
                yield "prior_letters", i, (i + 1,), V["+"], ""
            if i >= 2 and w[i - 2] in ("احرف", "حروف"):
                yield "letters", i, (i + 1,), V["+"], ""
        if x in FORMS and i + 1 < len(w):
            yield "long" if x == V["+"] else "short", i, (i + 1,), ON, x
        if x == ON and i:
            for label in signals(w, i):
                yield "before_" + label, i, (i - 1,), V["+"], ""
        if x in (SUN, "نور") and i + 1 < len(w):
            y = w[i + 1]
            g = "sun" if x == SUN else "light"
            verb = V["+" if x == SUN else "-"]
            if y in (APP, "ظهور"):
                tag = g + ("_bare" if y == "ظهور" else "")
                yield tag, i, (i - 1,), verb, ""
                yield tag + "_on", i, (i - 2, i - 1), verb + " " + ON, ""
            elif y.startswith("ال") and len(y) >= 5:
                yield g + "_other", i, (i - 1,), verb, ""


def populations(g, k):
    if g in ("recorded", "unlisted", "exposed", "added"):
        return "BH"
    return g


def collect(a):
    excluded, touched, locations = older()
    for r in read(HERE / "face-guesses.csv"):
        touched.add((r["id"], int(r["at"].split(".")[0])))
    black = EARLY | excluded
    counts = defaultdict(Counter)
    stats = defaultdict(Counter)
    examples = []
    pending = []
    keys = set()
    outputs = []
    baseline = defaultdict(Counter)
    for g, k, ps, _ in panels(a):
        panel = populations(g, k)
        stats[panel]["works"] += 1
        for n, w in ps.items():
            stats[panel]["tokens"] += len(w)
            if a.reveal:
                for i, t in enumerate(w):
                    if value(t) == 1001:
                        counts[panel][t] += 1
                        if counts[panel][t] == 1:
                            examples.append(
                                dict(panel=panel, word=t, id=k, at=position(n, i))
                            )
                    if t in FORMS:
                        stats[panel][t] += 1
            for tag, i, js, guess, cue in probes(w):
                possible = [j for j in js if 0 <= j < len(w)]
                if panel == "BB" and k not in EARLY and cue:
                    baseline[cue][w[js[0]]] += 1
                bits = [windows(w, j) for j in possible] if panel == "BH" else []
                keys.update(b for b in bits if b)
                earlier = int(any((k, position(n, j)) in locations for j in possible))
                source = position(n, i)
                pos = " ".join(position(n, j) if 0 <= j < len(w) else BLANK for j in js)
                lo = max(0, min(i, min(js)) - 3)
                hi = max(i, max(js)) + 4
                masked = signature(
                    " ".join(
                        t if j not in js else "_" for j, t in enumerate(w[lo:hi], lo)
                    )
                )
                row = dict(
                    panel=panel,
                    group=g,
                    id=k,
                    source=source,
                    test=tag,
                    at=pos,
                    guess=guess,
                    cue=cue,
                    early=int(k in EARLY),
                    known=int(k in black),
                    earlier=earlier,
                    prior=int((k, n) in touched),
                    missing=int(len(possible) != len(js)),
                    masked=masked,
                )
                pending.append((row, bits))
                if a.reveal:
                    outputs.append((w, i, js))
    dup = duplicates(keys, a.volumes)
    modes = {t: mode(baseline[t]) for t in sorted(FORMS)}
    frozen = []
    for r, bits in pending:
        r["check"] = (
            "BRL"
            if any(b in dup for b in bits)
            else "short"
            if not bits or not all(bits)
            else "clear"
        )
        r["strict"] = int(
            r["group"] == "unlisted"
            and r["check"] == "clear"
            and not any(r[s] for s in ("known", "earlier", "prior", "missing"))
        )
        r["bb"] = modes.get(r["cue"], "")
        frozen.append(r)
    order = sorted(
        range(len(frozen)),
        key=lambda i: (
            frozen[i]["panel"],
            frozen[i]["id"],
            i,
            frozen[i]["test"],
            frozen[i]["at"],
        ),
    )
    return (
        [frozen[i] for i in order],
        ([outputs[i] for i in order] if outputs else []),
        counts,
        examples,
        dict(coverage=stats, bb_modes=modes),
    )


def main(a):
    table, output, counts, examples, info = collect(a)
    if not a.reveal:
        write(a.out / "thousand-guesses.csv", table)
        for panel in ("BH", "BB"):
            print(
                panel,
                Counter(
                    r["test"] for r in table if r["panel"] == panel and not r["early"]
                ),
            )
        return
    verify(table, HERE / "thousand-guesses.csv")
    from thousand_scores import compare

    data, metrics, vocab = compare(table, output, counts, examples)
    write(a.out / "thousand-answers.csv", data)
    write(a.out / "thousand-words.csv", vocab)
    save(a.out / "thousand.json", dict(**info, results=metrics))


if __name__ == "__main__":
    main(parse())
