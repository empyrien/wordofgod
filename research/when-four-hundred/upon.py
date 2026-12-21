"""Preserve the visible context and the two known passages separately."""

from collections import Counter, defaultdict
from corpus import HERE, read, write, save, position
from face import older
from rain import panels, parse
from hearing import mode, verify
from measure import signature
from thousand import populations, EARLY, BLANK

FIX = {"BB00006": (11, 7), "BB00067": (41, 13)}
PRE = {"", "و", "ب", "ف"}
NUM = {p + s for p in PRE for s in "حرف حروف الحروف احرف عدد عدة حساب ابجد".split()}
ONE = {p + s for p in PRE for s in ("الف", "الالف")}
DOMES = {p + a + s for p in ("", "و", "ب") for a in ("", "ال") for s in ("قبة", "قبه")}
X = {
    p + t: ("sun" if t.endswith("شمس") else "letters")
    for t in ("شمس", "احرف", "الشمس", "الاحرف", "حروف", "الحروف")
    for p in ("", "ب", "و")
}
REL = {"التي", "الذي"}
OTHERS = set("عيسي موسي يوسف ابراهيم احمد".split())
MUH = "محمد"
LONG = "اشرقت"
ON = "علي"


def patterns(w):
    for i, t in enumerate(w):
        if t == ON and i and i + 1 < len(w) and w[i + 1] in OTHERS | {MUH}:
            near = bool(
                set(w[max(0, i - 6) : i - 1]) & {"شمس", "الشمس", "احرف", "الحروف"}
            )
            yield (
                "muhammad" if w[i + 1] == MUH else "other",
                i,
                (i - 1,),
                LONG,
                "",
                False,
                near,
                w[i + 1],
            )
        if t not in REL or not i:
            continue
        qad = w[i + 1 : i + 2] == ["قد"]
        j = i + 1 + qad
        if w[i - 1] in X:
            source = w[i - 1]
            kind = X[source]
            visible = t + (" قد" if qad else "")
            exact = source in ("شمس", "احرف")
            if w[j + 2 : j + 3] == [MUH]:
                yield (
                    "two",
                    i,
                    (j, j + 1),
                    LONG + " " + ON,
                    visible,
                    exact,
                    False,
                    source,
                )
            guess = LONG + " " + ON + " " + MUH if kind == "sun" else LONG + " عليك"
            yield (
                kind,
                i,
                tuple(range(j, j + len(guess.split()))),
                guess,
                visible,
                exact,
                False,
                source,
            )


def anchors(w):
    for i, t in enumerate(w):
        if t == LONG:
            if i >= 2 and w[i - 2 : i] == ["التي", "قد"]:
                yield "linked", i
            if i >= 1 and w[i - 1] == "التي":
                yield "simple", i
            if w[i + 1 : i + 3] == [ON, MUH]:
                yield "upon", i
            for n, tag in [(3, "with_qad"), (2, "no_qad")]:
                if i < n:
                    continue
                if w[i - n + 1 : i] != (["التي", "قد"] if n == 3 else ["التي"]):
                    continue
                if w[i - n] == "شمس" and w[i + 1 : i + 3] == [ON, MUH]:
                    yield "sun_" + tag, i
                if w[i - n] == "احرف" and w[i + 1 : i + 2] == ["عليك"]:
                    yield "letters_" + tag, i
    if set(w) & DOMES and "قناديل" in w and "تسعة عشر" in (" ".join(w)):
        if any(w[i : i + 2] == ["تسعة", "عشر"] for i, t in enumerate(w) if t == "تسعة"):
            yield "dome", w.index("قناديل")


def fit(w, model):
    for i, x in enumerate(w):
        if x == ON and i and w[i + 1 : i + 2] == [MUH]:
            model["before", 1][w[i - 1]] += 1
        if x in REL:
            qad = w[i + 1 : i + 2] == ["قد"]
            j = i + 1 + qad
            for n in (2, 3):
                if j + n <= len(w):
                    model[x + (" قد" if qad else ""), n][" ".join(w[j : j + n])] += 1


def collect(a):
    known, seen, places = older()
    for name in ("face-guesses", "thousand-guesses"):
        for r in read(HERE / (name + ".csv")):
            if not r["id"].startswith("BH"):
                continue
            for coord in r["at"].split():
                if coord == BLANK:
                    continue
                seen.add((r["id"], int(coord.split(".")[0])))
                places.add((r["id"], coord))
    model = defaultdict(Counter)
    cases = []
    answers = []
    phrases = []
    contexts = []
    stats = Counter()
    flags = NUM | ONE
    for g, k, ps, _ in panels(a):
        group = populations(g, k)
        stats[group] += 1
        for n, w in ps.items():
            if group == "BB" and k not in FIX:
                fit(w, model)
            if not set(w) & (REL | {ON, LONG, "قناديل"}):
                continue
            if a.reveal:
                for tag, i in anchors(w):
                    snippet = w[max(0, i - 10) : i + 11]
                    phrases.append(
                        dict(
                            panel=group,
                            id=k,
                            at=position(n, i),
                            form=tag,
                            left=w[i - 1] if i else "",
                            right=w[i + 1] if i + 1 < len(w) else "",
                            digest=signature(" ".join(snippet)),
                        )
                    )
                    contexts.append((snippet, min(10, i)))
            flagcount = Counter(v for v in w if v in flags)
            for tag, i, js, word, rel, exact, near, term in patterns(w):
                words = [w[j] if j < len(w) else BLANK for j in js]
                markers = set(flagcount - Counter(words))
                mask = " ".join(
                    v if j not in js else "_"
                    for j, v in enumerate(w[max(0, i - 6) : i + 8], max(0, i - 6))
                )
                places_known = int(any((k, position(n, j)) in places for j in js))
                row = dict(
                    panel=group,
                    id=k,
                    group=g,
                    source=position(n, i),
                    test=tag,
                    at=" ".join(position(n, j) if j < len(w) else BLANK for j in js),
                    guess=word,
                    short=word.replace(LONG, "اشرق"),
                    rel=rel,
                    exact=int(exact),
                    near=int(near),
                    term=term,
                    early=int(k in EARLY),
                    prior=int((k, n) in seen),
                    earlier=places_known,
                    known=int(k in known),
                    numbers=int(bool(markers & NUM)),
                    alif=int(bool(markers & ONE)),
                    masked=signature(mask),
                )
                cases.append(row)
                answers.append(" ".join(words))
    modes = {k: mode(f) for k, f in model.items()}
    for r in cases:
        r["baseline"] = modes.get((r["rel"] or "before", len(r["guess"].split())), "—")
    return cases, answers, phrases, contexts, stats


def main(a):
    table, out, sites, contexts, stats = collect(a)
    if not a.reveal:
        write(a.out / "upon-guesses.csv", table)
        for g in ("BB", "BH"):
            print(
                g,
                Counter(r["test"] for r in table if r["panel"] == g and not r["early"]),
            )
        return
    verify(table, HERE / "upon-guesses.csv")
    from upon_scores import score

    data, measures = score(table, out, sites, contexts)
    write(a.out / "upon-answers.csv", data)
    write(a.out / "upon-phrases.csv", sites)
    save(a.out / "upon.json", dict(works=stats, results=measures))


if __name__ == "__main__":
    main(parse())
