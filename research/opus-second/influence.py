"""Does removing another reference family change the scores? See readings/youth-plan.md.

Rebuild the family counts from the searched words. The score of every fixed
sequence is computed independently. Only the final, single-paragraph
optimization imports the original dynamic program.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import math

from printed import table, read, location, record
from verify import Audit, lexical, shape

THRESHOLD = 22_000_000
CHECK = "BB00003"
ITEMS = ("F07", "F11", "F14")


class Contribution:
    def __init__(self, audit, name):
        self.name = name
        self.words, self.pairs = audit.present(*audit.bygroup[name])
        self.single = sum(audit.support[w] == 1 for w in self.words)
        self.twice = {w for w in self.words if audit.support[w] == 2}
        self.out = Counter(x for x, _ in self.pairs)
        self.into = Counter(y for _, y in self.pairs)


class Minus:
    """Drop the family being read and optionally one additional family."""

    def __init__(self, audit, main, extra=None):
        assert extra is None or extra.name != main.name
        self.audit = audit
        self.cut = [main, extra] if extra is not None else [main]
        vocab = len(audit.support) - sum(q.single for q in self.cut)
        if extra is not None:
            vocab -= len(main.twice & extra.twice)
        total = audit.total - sum(len(q.pairs) for q in self.cut)
        self.denominator = total + .5 * vocab

    def families(self, w):
        return self.audit.support[w] - sum(w in q.words for q in self.cut)

    def pair_count(self, u, v):
        return self.audit.pairs[u, v] - sum((u, v) in q.pairs for q in self.cut)

    def score(self, u, v):
        n = self.pair_count(u, v)
        incoming = self.audit.incoming[v] - sum(q.into[v] for q in self.cut)
        outgoing = self.audit.outgoing[u] - sum(q.out[u] for q in self.cut)
        odds = (incoming + .5) / self.denominator
        raw = math.log((n + 5 * odds) / ((outgoing + 5) * odds))
        return min(3_000_000, max(-3_000_000, math.floor(raw * 1e6 + .5)))


def fixed(less, card, details=False):
    audit, offset = less.audit, card["first"]
    proposal = card["words"] + card["next"]["words"]
    old = audit.words[offset:offset + len(proposal)]
    changed = [a != b for a, b in zip(old, proposal)]
    assert changed == card["changed"] + card["next"]["changed"]
    size = len(card["words"])
    main_score = gain = 0
    minimum = [10**6, 10**6]
    trace = []
    distinct = set()
    for j, word in enumerate(proposal):
        future = j >= size
        eligible = less.families(word)
        if changed[j]:
            assert len(audit.names[word]) >= 3
            minimum[future] = min(minimum[future], eligible)
            if not future and lexical(audit.names[old[j]], audit.names[word]):
                distinct.add(word)
        points = None
        if j and (changed[j] or changed[j-1]):
            points = less.score(proposal[j-1], word)
            if future:
                gain += points
            else:
                main_score += points
        if details:
            trace.append([card["name"], less.cut[-1].name if len(less.cut) > 1 else "", j+1, int(future),
                          audit.names[old[j]], audit.names[word], eligible,
                          less.pair_count(proposal[j-1], word) if j else "", points,
                          int(lexical(audit.names[old[j]], audit.names[word])) if changed[j] else ""])
    assert len(distinct) >= 4
    return (main_score, gain, *minimum), trace


def search(less, card, verify_original=None):
    """Apply the original paragraph rule using independently assembled options and counts."""
    from rule import profile, extend
    if verify_original is None:
        verify_original = len(less.cut) == 1
    audit = less.audit
    p = card["paragraph"]
    a, b = audit.rows[p][:2]
    sequence = audit.words[a:b]
    buckets = defaultdict(list)
    for n, word in enumerate(audit.names):
        if len(word) >= 3 and less.families(n) >= 5:
            buckets[shape(word)].append(n)
    choices = []
    for w in sequence:
        source = audit.names[w]
        groups = ([], [])
        for v in buckets[shape(source)]:
            if w == v:
                continue
            kind = lexical(source, audit.names[v])
            groups[int(not kind)].append(v)
        choices.append((w, len(source) < 3, True, *groups))
    steps, best = profile(choices, less.score, audit.names)
    first = next((step for step in steps if step["score"] >= THRESHOLD), None)

    def spell(hit):
        if hit is None:
            return None
        return dict(start=audit.place(p, a + hit["start"])["word"],
                    end=audit.place(p, a + hit["end"])["word"], score=hit["score"],
                    normalized=" ".join(audit.names[x] for x in hit["words"]))
    result = {"first": spell(first), "best": spell(best)}
    if first:
        if verify_original:
            assert a + first["start"] == card["first"] and first["words"] == card["words"]
            assert first["score"] == card["score"] and first["changed"] == card["changed"]
        j = first["end"] + 1
        if len(choices) < j + 8:
            result["next"] = {"missing": "paragraph ends"}
        else:
            extra, last = extend(choices[j:j+8], first["words"][-1], less.score, audit.names)
            if extra is None:
                result["next"] = {"missing_at_word": last + 1}
            else:
                result["next"] = dict(gain=extra["score"], normalized=" ".join(audit.names[x] for x in extra["words"]))
                if verify_original:
                    assert extra["words"] == card["next"]["words"] and extra["score"] == card["next"]["gain"]
    if verify_original:
        assert first and result.get("next", {}).get("gain") == card["next"]["gain"]
    return result

def sites(audit, omitted, out):
    patterns = []
    for w in ("غلام", "علام"):
        for wordlist in [["الحق", w], [w, "الغيوب"], ["الحق", w, "الغيوب"]]:
            patterns.append(tuple(audit.idx[t] for t in wordlist))
    families, records, counts = defaultdict(set), defaultdict(set), Counter()
    rare, anchors = [], {t[0] for t in patterns}
    for p, (a, b, *_) in enumerate(audit.rows):
        label = record(audit, p)
        if label == omitted:
            continue
        for j in range(a, b-1):
            if audit.words[j] not in anchors:
                continue
            for i, seq in enumerate(patterns):
                if j + len(seq) <= b and tuple(audit.words[j:j+len(seq)]) == seq:
                    place = location(audit, p, j)
                    families[i].add(label)
                    records[i].add(place[0])
                    counts[i] += 1
                    if i < 3:
                        rare.append([i+1, label, *place, audit.place(p, j + len(seq) - 1)["word"]])
    table(out / "support.csv", "code words occurrences records families",
          ([i+1, " ".join(audit.names[t] for t in seq), counts[i], len(records[i]), len(families[i])]
           for i, seq in enumerate(patterns)))
    table(out / "rare.csv", "code family pin paragraph first last", rare)


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("assessment", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    audit = Audit(args.run)
    audit.check_pairs()
    cards = {q["name"]: q for q in read(args.assessment / "packet/key/sets.json") if q["name"] in ITEMS}
    assert set(cards) == set(ITEMS)
    original, endpoints, results, trace, rows = {}, {}, {}, [], []
    sites(audit, cards["F11"]["family"], out)
    for key in ITEMS:
        card = cards[key]
        main_part = Contribution(audit, card["family"])
        endpoints[key] = main_part
        base = Minus(audit, main_part)
        row, saved = fixed(base, card, True)
        assert row[:2] == (card["score"], card["next"]["gain"])
        assert min(row[2:]) >= 5
        original[key] = row
        trace.extend(saved)
        if key == "F11":
            results["original"] = search(base, card)
    comparisons = defaultdict(list)
    for family in audit.bygroup:
        dropped = Contribution(audit, family)
        for key in ITEMS:
            if dropped.name == endpoints[key].name:
                continue
            model = Minus(audit, endpoints[key], dropped)
            row, saved = fixed(model, cards[key], family == CHECK)
            trace.extend(saved)
            comparisons[key].append(row)
            scores = row[:2]
            loss, later = (ref - val for ref, val in zip(original[key], scores))
            rows.append([key, family, *row, loss, later, int(row[0] >= THRESHOLD and row[2] >= 5),
                         int(row[1] > 0 and min(row[2:]) >= 5)])
            if family == CHECK:
                results[key] = {"baseline": list(original[key]), "without": list(row)}
                if key == "F11":
                    results["recomputed"] = search(model, cards[key])
    for key in ITEMS:
        dist = comparisons[key]
        assert len(dist) == len(audit.bygroup) - 1
        x, y = results[key]["without"][:2]
        results[key].update(comparisons=len(dist), as_low=sum(r[0] <= x for r in dist),
                            next_as_low=sum(r[1] <= y for r in dist), min_score=min(r[0] for r in dist),
                            max_score=max(r[0] for r in dist), min_gain=min(r[1] for r in dist),
                            max_gain=max(r[1] for r in dist), ineligible=sum(min(r[2:]) < 5 for r in dist),
                            below=sum(r[0] < THRESHOLD for r in dist), nonpositive_gain=sum(r[1] <= 0 for r in dist))
    table(out / "transitions.csv",
          "set additional_omission index continuation source proposed word_families pair_families contribution lexical",
          trace)
    table(out / "leave-one.csv", "set family score gain least_word_support least_next_support loss gain_loss "
          "eligible_at_threshold eligible_positive_gain", rows)
    (out / "summary.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
