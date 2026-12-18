"""Equal-sum word alternatives. See inverse-plan.md. Run with the pinned PI cache."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import json
from states import HASHES, read, family, val


def alternatives():
    names = {
        s
        for x in json.loads(Path("between.json").read_text())["lines"]
        for s in x["words"]
    }
    names.update(
        s for x in json.loads(Path("fifth.json").read_text())["pi"] for s in x["names"]
    )
    out = set()
    for s in names | {"علم", "عمل"}:
        if " " in s:
            continue
        for i in range(1, len(s)):
            t = s[: i - 1] + s[i] + s[i - 1] + s[i + 1 :]
            if t != s:
                out.add(tuple(sorted([s, t])))
    return sorted(out)


def gather(path, pairs):
    assert sha256(Path(path).read_bytes()).hexdigest() == HASHES[0]
    forms = {prefix + s for pair in pairs for s in pair for prefix in ("", "ال")}
    focus = {
        "علمك": "انفذه",
        "عملك": "انفذه",
        "العلم": "الانفذ",
        "العمل": "الانفذ",
        "علم": "انفذ",
        "عمل": "انفذ",
    }
    counts = defaultdict(Counter)
    examples = defaultdict(list)
    occ = defaultdict(list)
    freq = defaultdict(set)
    for k, n, t in read(path):
        if k != family(k):
            continue
        a = k[:2]
        w = t.split()
        for j, s in enumerate(w):
            if s in focus:
                tag = a + " " + s
                left = w[j - 2 : j] == ["مشيتك", "امضاها"]
                joined = w[j - 3 : j] == ["مشيتك", "امضاها", "وكل"]
                right = w[j + 1 : j + 2] == [focus[s]]
                for test, ok in zip(
                    (
                        "all",
                        "left",
                        "right",
                        "both",
                        "with_wakull",
                        "with_wakull_and_right",
                    ),
                    (True, left, right, left and right, joined, joined and right),
                ):
                    if ok:
                        counts[tag][test] += 1
                if left or right or joined:
                    examples[tag].append(
                        [k, n, j + 1, " ".join(w[max(j - 3, 0) : j + 2])]
                    )
            if s not in forms:
                continue
            freq[a, s].add(k)
            if 3 <= j < len(w) - 3:
                occ[a, s].append(
                    (
                        k,
                        n,
                        j + 1,
                        (w[j - 1], w[j + 1]),
                        tuple(w[j - 3 : j - 1]),
                        tuple(w[j + 2 : j + 4]),
                    )
                )
    return freq, occ, dict(counts=counts, examples=examples)


def tally(votes):
    if votes[0] == votes[1]:
        return None
    return int(votes[1] > votes[0])


def summarize(rows):
    total = Counter()
    direction = defaultdict(Counter)
    for s, idx, k, pred, base in rows:
        for c in (total, direction[s]):
            c["eligible"] += 1
            if pred is None:
                continue
            c["predicted"] += 1
            c["right"] += int(pred == idx)
            c["base_right"] += int(base == idx)
            c["base_tie"] += int(base is None)
    return dict(total=total, directions=direction)


def main(path):
    pairs = alternatives()
    freq, occ, adj = gather(path, pairs)
    pairs_ok = [
        p
        for p in pairs
        if all(freq[a, s] or freq[a, "ال" + s] for s in p for a in ("BB", "BH"))
    ]
    samples = []
    breakdown = {}
    details = []
    for pair in pairs_ok:
        assert val(pair[0]) == val(pair[1])
        for prefix in ("", "ال"):
            forms = [prefix + s for s in pair]
            key = " ".join(forms)
            majority = [len(freq["BB", s]) for s in forms]
            local = defaultdict(list)
            for i, s in enumerate(forms):
                for k, n, j, context, u, v in occ["BB", s]:
                    local[context].append((i, k, u, v))
            trials = []
            for i, s in enumerate(forms):
                for k, n, j, context, u, v in occ["BH", s]:
                    votes = defaultdict(set)
                    filtered = 0
                    for h, f, x, y in local.get(context, ()):
                        if x == u or y == v:
                            filtered += 1
                            continue
                        votes[f].add(h)
                    ballots = [
                        sum(vote == {h} for vote in votes.values()) for h in range(2)
                    ]
                    pred = tally(ballots)
                    row = (s, i, k, pred, tally(majority))
                    samples.append((key, context, row))
                    trials.append(row)
                    if pred is not None:
                        details.append(
                            [key, k, n, j, context, s, forms[pred], ballots, filtered]
                        )
            breakdown[key] = dict(
                bb_families=majority,
                bh_families=[len(freq["BH", s]) for s in forms],
                **summarize(trials),
            )
    ctx = defaultdict(list)
    for key, flank, row in samples:
        ctx[key, flank].append(row)

    # Do not choose among competing targets in a common frame. Average occurrences
    # within a frame first, including abstentions, then give frames equal weight.
    def collapse(groups):
        totals = Counter()
        for g in groups.values():
            c = summarize(g)["total"]
            for stat in ("eligible", "predicted", "right", "base_right", "base_tie"):
                totals[stat] += c[stat] / len(g)
        return {k: round(v, 6) for k, v in totals.items()}

    by_center = defaultdict(list)
    for key, flank, row in samples:
        by_center[key, flank, row[0]].append(row)

    def diagnostic(data):
        c = summarize(data)["total"]
        return dict(
            c,
            base_loses=sum(
                pred == idx and base == 1 - idx for _, idx, _, pred, base in data
            ),
            base_wins=sum(
                pred == 1 - idx and base == idx for _, idx, _, pred, base in data
            ),
        )

    difficult = {k: v for k, v in ctx.items() if len({row[1] for row in v}) == 2}
    return dict(
        exact=adj,
        pairs_tested=len(pairs),
        retained=pairs_ok,
        by_pair=breakdown,
        occurrences=summarize([x[2] for x in samples]),
        families=len({x[2][2] for x in samples}),
        attempted_families=len({x[2][2] for x in samples if x[2][3] is not None}),
        contexts=collapse(ctx),
        contexts_center=collapse(by_center),
        ambiguous_contexts=len(by_center) - len(ctx),
        decisions_sha256=sha256(
            json.dumps(details, ensure_ascii=False).encode()
        ).hexdigest(),
        excluding_common=diagnostic([r for _, f, r in samples if f != ("لا", "الا")]),
        difficult=diagnostic([r for rs in difficult.values() for r in rs]),
        contexts_with_a_vote=sum(
            any(r[3] is not None for r in rows) for rows in ctx.values()
        ),
        centers_with_a_vote=sum(
            any(r[3] is not None for r in rows) for rows in by_center.values()
        ),
        difficult_by_center=collapse(
            {k: v for k, v in by_center.items() if k[:2] in difficult}
        ),
        examples=details[:3],
    )


if __name__ == "__main__":
    Path("inverse-words.json").write_text(
        json.dumps(main(sys.argv[1]), ensure_ascii=False, indent=1) + "\n"
    )
