"""External grammar controls. Hold out whole works for both empirical comparisons."""

from collections import Counter, defaultdict
from corpus import read, write, save, HERE, position
from face import suggest, DROP
from hearing import mode, verify
from measure import signature, total
from rain import panels, parse
from horizon import V
from four_places import saved_zip


def span_start(label):
    # hearing.xy records a start one place before a paragraph as "before1".
    # Its second slot is the first word. Return a one-based (possibly zero) start.
    return 1 - int(label[6:]) if label.startswith("before") else int(label)


def exposure(rows, originals):
    relevant = {
        (r["id"], r["at"]) for r in rows if r["panel"] == "BH" and r["end"] == "horizon"
    }
    tags = defaultdict(set)

    def touch(k, x, method):
        if (k, x) in relevant:
            tags[k, x].add(method)

    for name in (
        "predictions",
        "call-guesses",
        "five-guesses",
        "parallel-guesses",
        "rain-guesses",
        "lights-guesses",
        "witness-guesses",
        "praise-guesses",
        "dots-guesses",
        "horizon-guesses",
        "sixty-guesses",
    ):
        for t in read(HERE / (name + ".csv")):
            k = t["id"]
            label = name.split("-")[0]
            if k not in originals:
                continue
            for pos in (
                t.get("start" if name != "witness-guesses" else "target", "").split()
                + t.get("at", "").split()
            ):
                touch(k, pos, label)
                if label in ("call", "five", "rain", "predictions", "parallel"):
                    a, b = pos.split(".")
                    for j in range(1, len(t["forecast"].split())):
                        touch(
                            k,
                            position(a, span_start(b) + j - 1),
                            label + "_possible_span",
                        )
            if name == "horizon-guesses" and t["kind"] == "pair":
                touch(k, t["where"], label)
            if name == "sixty-guesses":
                for field in ("source", "end"):
                    if not t[field]:
                        continue
                    n, i = map(int, t[field].split("."))
                    for j in range(i - 1, i + 5):
                        touch(k, position(n, j), "sixty_possible_span")
    for t in saved_zip(HERE / "named-guesses.csv.gz"):
        touch(t["id"], t["target"], "named")
    for t in saved_zip(HERE / "ranks-guesses.csv.gz"):
        k = t["id"]
        if k not in originals:
            continue
        n, i = map(int, t["start"].split("."))
        # Coordinates for the sensitivity joining stand-alone conjunctions.
        mapping = (
            [z for z, v in enumerate(originals[k][n]) if v != "و"]
            if t["fmt"] == "joined"
            else range(len(originals[k][n]))
        )
        for d in range(1, 8) if t["spacing"] == "1" else [4]:
            if i + d - 1 < len(mapping):
                touch(
                    k,
                    position(n, mapping[i + d - 1]),
                    "ranks_" + ("main" if d == 4 else "spacing"),
                )
    return tags


def collect(a):
    index = set()
    small = set()
    originals = {}
    rows = []
    ans = []
    counts = Counter()
    for g, k, ps, _ in panels(a):
        panel = "BH" if g in ("unlisted", "recorded", "added", "exposed") else g
        counts[panel] += 1
        for n, w in ps.items():
            for i in range(2, len(w)):
                if w[i - 1] not in {"اذ", "اذا", "حين", "لما", "فلما", "قد", "كما"}:
                    continue
                for kind, z, y, s, nearest, end in suggest(w, i):
                    if kind not in ("short", "long"):
                        continue
                    full = signature(
                        " ".join(w[max(0, i - 5) : i] + ["_"] + w[i + 1 : i + 6])
                    )
                    spans = {
                        " ".join(w[start:i] + ["_"] + w[i + 1 : start + 5])
                        for start in range(max(0, i - 4), min(i + 1, len(w) - 4))
                    }
                    if panel in ("BH", "BB"):
                        index.add(full)
                        small.update(spans)
                    if k in DROP:
                        continue
                    if panel == "BH" and end == "horizon":
                        originals[k] = ps
                    rows.append(
                        dict(
                            panel=panel,
                            id=k,
                            at=position(n, i),
                            z=z,
                            inner=y,
                            marker=w[i - 1],
                            sign=s,
                            end=end,
                            guess=V[s],
                            near=V.get(nearest, ""),
                            literal=V["+" if total(z) == 400 else "-"],
                            sun=V["+" if z.endswith("شمس") else "-"],
                            masked=full,
                            full=int(panel not in ("BH", "BB") and full in index),
                            reuse=int(
                                panel not in ("BH", "BB") and bool(spans & small)
                            ),
                        )
                    )
                    ans.append(w[i])
    logged = exposure(rows, originals)
    for r in rows:
        r["ledger"] = " ".join(sorted(logged[r["id"], r["at"]]))
    return rows, ans, counts


def empirical(rows, ans):
    freq = defaultdict(Counter)
    own = defaultdict(Counter)
    entries = defaultdict(list)
    for i, (r, x) in enumerate(zip(rows, ans, strict=True)):
        p, k, z, c = r["panel"], r["id"], r["z"], r["marker"]
        if r["end"] == "wider":
            continue
        side = r["end"] == "horizon"
        group = (p, z, c, side)
        freq[group][x] += 1
        own[k, group][x] += 1
        if not side:
            entries[p, k, z].append((i, c, x))
    for i, (r, x) in enumerate(zip(rows, ans, strict=True)):
        p, k, z, c = r["panel"], r["id"], r["z"], r["marker"]
        alternatives = {}
        for label, flag in [("outside", False), ("inside", True)]:
            key = (p, z, c, flag)
            alternatives[label] = mode(freq[key] - own[k, key])
        if r["end"] == "horizon":
            for label, restrict in [("adjacent", True), ("relaxed", False)]:
                # Record order is source order, distance measured in eligible occurrences.
                available = [
                    (abs(i - j), j, y)
                    for j, t, y in entries[p, k, z]
                    if not restrict or t == c
                ]
                if available:
                    _, j, y = min(available)
                    alternatives[label] = rows[j]["at"]
                    alternatives[label + "_word"] = y
        yield dict(
            id=k,
            at=r["at"],
            panel=p,
            actual=x,
            hit=int(x == r["guess"]),
            **{
                f: alternatives.get(f, "")
                for f in (
                    "outside",
                    "inside",
                    "adjacent",
                    "adjacent_word",
                    "relaxed",
                    "relaxed_word",
                )
            },
        )


def main(a):
    rows, answers, counts = collect(a)
    if not a.reveal:
        write(a.out / "elsewhere-guesses.csv", rows)
        print(
            "Horizon sites", Counter(r["panel"] for r in rows if r["end"] == "horizon")
        )
        return
    verify(rows, HERE / "elsewhere-guesses.csv")
    scored = list(empirical(rows, answers))
    write(a.out / "elsewhere-answers.csv", scored)
    from other_scores import metrics

    save(
        a.out / "elsewhere.json",
        dict(
            records=counts,
            results=metrics([r | s for r, s in zip(rows, scored, strict=True)]),
        ),
    )


if __name__ == "__main__":
    main(parse())
