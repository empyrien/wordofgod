"""Score the apparent manuscript alternative independently. See readings/dot-plan.md.

All changes are in memory. The original reading, positions, key and judgments
are never modified. Family-weighted counts are rebuilt in both conditions.
"""
import argparse
from collections import Counter
from pathlib import Path
import json
import math

from influence import CHECK, ITEMS, THRESHOLD, fixed, search
from printed import read, table, location
from verify import Audit


class Library:
    """Directly count word and pair support in just the retained reference groups."""

    def __init__(self, audit, drops):
        self.audit = audit
        self.count = Counter()
        self.pairs = Counter()
        for name, a, b in audit.groups():
            if name in drops:
                continue
            words, pairs = set(), set()
            for first, end, *_ in audit.rows[a:b]:
                seq = list(audit.words[first:end])
                words.update(seq)
                pairs.update(zip(seq, seq[1:]))
            self.count.update(words)
            self.pairs.update(pairs)
        out, inn = Counter(), Counter()
        for (x, y), n in self.pairs.items():
            out[x] += n
            inn[y] += n
        self.inn, self.out = inn, out
        self.scale = sum(out.values()) + .5 * len(self.count)
        assert sum(inn.values()) == sum(out.values())

    def families(self, i):
        return self.count[i]

    def pair_count(self, x, y):
        return self.pairs[x, y]

    def score(self, x, y):
        ratio = self.scale / (self.inn[y] + .5)
        z = math.log(5 + self.pairs[x, y] * ratio) - math.log(5 + self.out[x])
        return min(3_000_000, max(-3_000_000, math.floor(z * 1_000_000 + .5)))


def changed(audit):
    p = audit.locate[CHECK, 1037]
    first, last, r, *_ = audit.rows[p]
    assert audit.records[r][1] == CHECK
    i, = (j for j in range(first, last) if audit.place(p, j)["word"] == 20)
    assert [audit.names[w] for w in audit.words[i-1:i+2]] == ["الحق", "غلام", "الغيوب"]
    before, after = audit.words[i], audit.idx["علام"]
    left, right = audit.words[i-1], audit.words[i+1]
    _, a, b = next(q for q in audit.groups() if q[0] == CHECK)
    snapshot = audit.present(a, b)
    audit.words[i] = after
    revision = audit.present(a, b)
    rows = []
    for kind, (untouched, revised) in enumerate(zip(snapshot, revision)):
        allowed = {before, after} if not kind else {(left, v) for v in (before, after)} | {
            (v, right) for v in (before, after)}
        assert untouched ^ revised <= allowed
        for term in sorted(untouched ^ revised):
            new = term in revised
            words = term if kind else [term]
            rows.append(["pair" if kind else "word", " ".join(audit.names[w] for w in words), 1 if new else -1])
    return rows


def check_reference(audit, card, prior, later):
    proposed = card["words"] + card["next"]["words"]
    n = len(card["words"])
    changes = card["changed"] + card["next"]["changed"]
    marked = {}
    report = []
    for i, (x, y) in enumerate(zip(proposed, proposed[1:])):
        if not (changes[i] or changes[i+1]):
            continue
        original = prior.score(x, y)
        minus = later.score(x, y)
        if prior.pair_count(x, y) > later.pair_count(x, y):
            marked[x, y] = i + 1
        report.append([i + 1, int(i+1 >= n), audit.names[x], audit.names[y],
                       prior.pair_count(x, y), later.pair_count(x, y), original, minus, original - minus])
    loci = []
    for name, a, b in audit.groups():
        if name != "BH00310":
            continue
        for p in range(a, b):
            start, end = audit.rows[p][:2]
            for i in range(start, end - 1):
                x, y = audit.words[i:i+2]
                if (x, y) in marked:
                    loci.append([marked[x, y], *location(audit, p, i), audit.names[x], audit.names[y]])
    assert set(x[0] for x in loci) == set(marked.values())
    return report, loci


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("assessment", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    dest = args.out
    dest.mkdir(parents=True, exist_ok=False)
    audit = Audit(args.run)
    cards = {q["name"]: q for q in read(args.assessment / "packet/key/sets.json") if q["name"] in ITEMS}
    assert set(ITEMS) == set(cards)
    expected = read(Path(__file__).resolve().parent / "readings/influence/summary.json")
    results, traces = {}, []
    for variant in (False, True):
        if variant:
            diff = changed(audit)
            table(dest / "support-delta.csv", "kind terms delta", diff)
        for key in ("F11", "F07", "F14"):
            card = cards[key]
            group = card["family"]
            ref = Library(audit, {group})
            label = "alternative" if variant else "baseline"
            ref.cut = [label]
            row, trace = fixed(ref, card, True)
            for data in trace:
                data[1] = label
            traces.extend(trace)
            summary = results.setdefault(key, {})
            summary[label] = list(row)
            if not variant:
                assert list(row) == expected[key]["baseline"]
            if key == "F11":
                choice = search(ref, card, verify_original=not variant)
                summary[label + "_optimized"] = choice
                if not variant:
                    assert choice == expected["original"]
                    extra = Library(audit, {group, CHECK})
                    extra.cut = ["-BB00003"]
                    assert list(fixed(extra, card)[0]) == expected[key]["without"]
                    assert search(extra, card, verify_original=False) == expected["recomputed"]
                    del extra
                    extra = Library(audit, {group, "BH00310"})
                    extra.cut = ["-BH00310"]
                    assert fixed(extra, card)[0][0] == expected[key]["min_score"]
                    compare, pos = check_reference(audit, card, ref, extra)
                    table(dest / "BH00310.csv", "pair_start continuation first second count_with count_without "
                          "score_with score_without loss", compare)
                    table(dest / "BH00310-positions.csv", "pair_start pin paragraph word first second", pos)
                    del extra
            del ref
    for key in ITEMS:
        new = results[key]["alternative"]
        results[key]["prediction_met"] = (min(new[2:]) >= 5 and new[0] >= THRESHOLD
                                           and ((new[1] > 0) == (key == "F14")))
    table(dest / "detail.csv", "set spelling index continuation source proposed word_families pair_families "
          "contribution lexical", traces)
    (dest / "summary.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
