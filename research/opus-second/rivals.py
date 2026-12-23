"""Verify the two ranked readings on the entire presented intervals.

This check is independent of rule.advance, rule.spans, two_paths and the
search's vocabulary tables. It separates paths still equal to the proposed
winner from all paths that have diverged. Only a single best path is needed
in the latter group. An equal or better prefix that has already used a
superset of the required words can take every suffix of the other prefix.
"""
from collections import defaultdict
import argparse
from pathlib import Path
import json

from neighbors import ALPHABET, table
from verify import Audit, lexical


def ranked_alternative(target, typed, names, options, gain):
    # State is (last token, was changed, unchanged long streak, diverged).
    # Cost consists of negative score, negative count and displayed spelling.
    start = (None, False, 0, False)
    states = {start: {frozenset(): (0, 0, ())}}
    for i, original in enumerate(typed):
        candidates = defaultdict(dict)
        for w in options[original]:
            different = original != w
            lex = different and lexical(names[original], names[w])
            if i in (0, len(typed) - 1) and not lex:
                continue
            longer = len(names[w]) > 2
            for (previous, changed, streak, diverged), routes in states.items():
                retained = 0 if different else streak + int(longer)
                if retained > 2:
                    continue
                term = gain(previous, w) if i and (changed or different) else 0
                key = w, different, retained, diverged or target[i] != w
                bucket = candidates[key]
                for used, (cost, count, words) in routes.items():
                    add = used
                    if lex and used is not None:
                        add = used.union((w,))
                        if len(add) == 4:
                            add = None
                    value = cost - term, count - different, words + (names[w],)
                    if add not in bucket or value < bucket[add]:
                        bucket[add] = value
        states = {}
        for key, bucket in candidates.items():
            kept = {}
            for used, value in sorted(bucket.items(), key=lambda x: x[1]):
                if None in kept:
                    break
                if used is not None and any(other >= used for other in kept):
                    continue
                kept[used] = value
            states[key] = kept
    best = min(costs[None] for key, costs in states.items() if not key[-1] and None in costs)
    rival = min((costs[None] for key, costs in states.items() if key[-1] and None in costs), default=None)
    assert rival is None or best < rival
    return best, rival


def reconcile(run, other=None):
    def source(name):
        return json.loads((run / name).read_text(encoding="utf-8"))
    audit = Audit(run)
    audit.check_pairs()
    shapes = [ALPHABET] + [m["image"] for m in source("maps/selected.json")["selected"]]
    cards = source("packet/key/sets.json")
    if other:
        assert (other / "packet/verdict.json").is_file()
        cards += json.loads((other / "packet/key/sets.json").read_text(encoding="utf-8"))
    verified = []
    for n in sorted({s["pairing"] for s in cards}):
        inner, final = table(shapes[n])

        def key(word):
            return word[:-1].translate(inner) + word[-1].translate(final)
        possible = defaultdict(list)
        for w, name in enumerate(audit.names):
            if len(name) >= 3 and audit.support[w] >= 5:
                possible[key(name)].append(w)
        for card in cards:
            if card["pairing"] != n or card["kind"] == "genuine":
                continue
            rec = audit.rows[card["paragraph"]][2]
            gain, established = audit.leave_out(audit.records[rec][1])
            i, target = card["first"], card["words"]
            typed = audit.words[i:i + len(target)]
            choices = {}
            for w in set(typed):
                choices[w] = [w] + [v for v in possible[key(audit.names[w])] if v != w and established(v)
                                   and (not card.get("restricted") or lexical(audit.names[w], audit.names[v]))]
            first, second = ranked_alternative(target, typed, audit.names, choices, gain)
            assert first[0] == -card["score"] and first[1] == -sum(card["changed"])
            assert " ".join(first[2]) == card["normalized"]
            assert ("next_best" in card) == (second is not None)
            if second is not None:
                other = card["next_best"]
                assert other["normalized"] == " ".join(second[2])
                assert other["score"] == -second[0] and other["gap"] == (second[0] - first[0]) / 1e6
            verified.append(dict(set=card["name"], length=len(target), score=-first[0],
                                 next_score=-second[0] if second else None))
    return sorted(verified, key=lambda r: r["set"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("--followup", type=Path)
    args = p.parse_args()
    if not __debug__ or not (args.run / "packet/verdict.json").exists():
        raise SystemExit("Run after the reader verdict, with assertions enabled.")
    print(json.dumps(reconcile(args.run, args.followup), indent=1, sort_keys=True))
