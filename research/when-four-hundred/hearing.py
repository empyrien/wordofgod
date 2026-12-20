"""Speaker and addressee, forecast first, with a held-out split (call-plan.md)."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from corpus import HERE, corpora, position, read, save, write
from measure import STEMS, total, signature

CALL = {"ندائك": "your", "نداءك": "your", "ندائي": "my"}
LISTEN = "سمع"
HEARD = "سمعت"
DIRECT = "سمعت ندائي"
FORMS = {s: (s, "ا" + s, s + "ت", "ا" + s + "ت") for s in sorted(STEMS)}
STEMS_OF = defaultdict(list)
for root, variants in FORMS.items():
    for i, x in enumerate(variants):
        STEMS_OF[x].append((root, i))


def first_study():
    pred = read(HERE / "predictions.csv")
    ans = read(HERE / "answers.csv")
    train = {"BH01847", "BH04053"}
    screened = set()
    for p, a in zip(pred, ans, strict=True):
        if p["test"] == "paired_stem" and p["group"] in ("recorded", "unlisted"):
            train.add(p["id"])
        words = set(" ".join([p["forecast"], p["provided"], a["actual"]]).split())
        if words & {LISTEN, HEARD, "اسمع"}:
            screened.add(p["id"])
    return train, screened


def split(k):
    return (
        "calibrate"
        if sha256(("call/" + k).encode("ascii")).hexdigest()[0] < "8"
        else "evaluate"
    )


def piece(ps, n, i, length):
    return " ".join(
        ps[n][j] if 0 <= j < len(ps[n]) else "∅" for j in range(i, i + length)
    )


def mask(ps, targets):
    hidden = {(n, j) for n, i, length in targets for j in range(i, i + length)}

    def sample(n, i, length):
        return " ".join(
            "_" if (n, j) in hidden else ps[n][j]
            for j in range(max(i - 5, 0), min(i + length + 5, len(ps[n])))
        )

    return signature(" | ".join(sample(*tr) for tr in targets))


def xy(site):
    n, i, h = site
    return position(n, i) if i >= 0 else f"{n}.before{-i}"


def mode(d):
    return min(d, key=lambda k: (-d[k], k)) if d else "—"


def prior(w, i):
    if w[i] != LISTEN:
        return False
    if w[i + 1 : i + 2] in (["نداء"], ["النداء"]):
        return True
    return i + 2 < len(w) and w[i + 1] == "المظلوم" and CALL.get(w[i + 2]) == "your"


def collect(ps):
    """Sites are found without constraining the requested gap to be a verb."""
    events = []

    def add(test, loc, forecast, cue="", tag="", root="", pattern=""):
        row = dict(
            test=test,
            start=" ".join(map(xy, loc)),
            cue=cue,
            tag=tag,
            root=root,
            forecast=forecast,
            masked=mask(ps, loc),
        )
        events.append((row, " ".join(piece(ps, *t) for t in loc), pattern))

    past = []
    forms = defaultdict(list)
    prev = None
    offset = 0
    for n, w in ps.items():
        for i, t in enumerate(w):
            pos = position(n, i)
            if prior(w, i):
                past.append(pos)
            if t == "انك" and w[i + 1 : i + 2] == ["اذا"]:
                cue = past[0] if past else ""
                j = next(
                    (v for v in range(i + 3, min(len(w), i + 11)) if w[v] == "و"), None
                )
                if j is not None:
                    slot = [(n, j + 1, 2)]
                    add("phrase", slot, DIRECT, pos, "after" if cue else "without")
                    if past:
                        add("echo", slot, DIRECT, cue, pos)
                        add("echo_word", [(n, j + 1, 1)], HEARD, cue, pos)
                elif past:
                    # A prior trigger consumes this first conditional even when
                    # no usable gap exists. Never pass forward to a better one.
                    add("no_conjunction", [(n, i, 1)], "—", cue, pos)
                add(
                    "immediate",
                    [(n, i + 2, 1)],
                    HEARD,
                    pos,
                    "after" if cue else "without",
                )
                past.clear()
            if t in CALL:
                key = CALL[t]
                length = 1 if key == "my" else 2
                loc = (n, i - length, length)
                guess = HEARD if key == "my" else "سمع المظلوم"
                add(key, [loc], guess, pos)
                if prev:
                    before, dist, gap, label, proposal = prev
                    if (
                        before != key
                        and offset + i - dist <= 120
                        and (n != gap[0] or offset + i - dist > length)
                    ):
                        add(
                            "both",
                            [gap, loc],
                            proposal + " " + guess,
                            label + " " + pos,
                            "+" if key == "my" else "-",
                        )
                prev = (key, offset + i, loc, pos, guess)
            for root, index in STEMS_OF.get(t, ()):
                forms[root].append((offset + i, n, i, index))
        offset += len(w)
    triplets = []
    for root, items in forms.items():
        for a, b, c in zip(items, items[1:], items[2:]):
            if a[3] == 1:
                triplets.append((a[0], root, a, b, c))
    for _, root, a, b, c in sorted(triplets):
        add(
            "trio",
            [(b[1], b[2], 1), (c[1], c[2], 1)],
            root + " " + root + "ت",
            position(a[1], a[2]),
            "19" if (total(root) + 1) % 19 == 0 else "ordinary",
            root,
            str(b[3]) + str(c[3]),
        )
    return events


def baseline(row, common):
    task = row["test"]
    if task == "trio":
        pattern = common.get("trio", "")
        return " ".join(FORMS[row["root"]][int(i)] for i in pattern) or "—"
    if task == "both":
        order = ("your", "my") if row["tag"] == "+" else ("my", "your")
        return " ".join(common.get(k, "—") for k in order)
    if task in ("echo", "echo_word"):
        g = common.get("phrase", "—")
        return g.split()[0] if task == "echo_word" else g
    return common.get(task, "—")


def data(source):
    excluded, screened = first_study()
    full = []
    cuts = Counter()
    fit = defaultdict(Counter)
    for g, k, ps, lang in source:
        if g == "BB":
            continue
        if k in excluded:
            cuts["discovery"] += 1
            continue
        panel = "added" if g == "added" else ("solar" if g == "exposed" else "base")
        known = int(k in screened)
        part = split(k)
        cuts[f"{panel}.{part}." + ("prior" if known else "no_prior")] += 1
        marked = set()
        for e, actual, pattern in collect(ps):
            test = e["test"]
            row = dict(
                group=g,
                panel=panel,
                id=k,
                part=part,
                prior=known,
                first=int(test not in marked),
                **e,
            )
            if (
                not known
                and part == "calibrate"
                and row["first"]
                and test != "no_conjunction"
            ):
                fit[test][pattern or actual] += 1
            marked.add(test)
            full.append((row, actual, pattern))
    best = {k: mode(d) for k, d in fit.items()}
    pred = []
    ans = []
    for row, y, pattern in sorted(full, key=lambda v: (v[0]["test"], v[0]["id"])):
        row["baseline"] = baseline(row, best)
        pred.append(row)
        ans.append(
            dict(
                test=row["test"],
                id=row["id"],
                start=row["start"],
                actual=y,
                pattern=pattern,
                right=int(y == row["forecast"]),
                base=int(y == row["baseline"]),
            )
        )
    return pred, ans, dict(sources=dict(cuts), modes=best)


def verify(guesses, path):
    reference = read(path)
    assert len(reference) == len(guesses)
    for x, y in zip(guesses, reference, strict=True):
        assert {k: str(v) for k, v in x.items()} == y, (x, y)


def arguments():
    parser = argparse.ArgumentParser()
    for k in ("base", "update"):
        parser.add_argument(k, type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--reveal", action="store_true")
    return parser.parse_args()


def main(a):
    pred, ans, scope = data(corpora(a.base, a.update))
    if a.reveal:
        verify(pred, HERE / "call-guesses.csv")
        write(a.out / "call-answers.csv", ans)
        print("All saved proposals agree", len(ans))
    else:
        write(a.out / "call-guesses.csv", pred)
        save(a.out / "call-scope.json", scope)
        print("Forecasts", len(pred))
        print(
            Counter(
                r["test"]
                for r in pred
                if r["part"] == "evaluate" and r["first"] and not r["prior"]
            )
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions.")
    main(arguments())
