"""Recount repeated wording in the supplementary reading. See readings/join-plan.md."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from printed import read, table, location, record
from verify import Audit, lexical

ORIGINAL = "لا يعزب عن علمه من شيء يفعل ما يشاء يحكم ما يريد".split()
GENERATED = "لا يغرب عن علمه من شيء تفعل ما تشاء تحكم ما يزيد".split()
POSITIVE = ("F07", "F11", "F14")


def common(a, b):
    """All starts of the longest common contiguous string, including every tie."""
    pairs, top = set(), 0
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            if u != v:
                continue
            length = 1
            while i + length < len(a) and j + length < len(b) and a[i + length] == b[j + length]:
                length += 1
            if length > top:
                pairs, top = set(), length
            if length == top:
                pairs.add((i + 1, j + 1))
    return top, sorted(pairs)


def pairwise(collection):
    for a, b in combinations(collection, 2):
        if a["kind"] != b["kind"]:
            continue
        old, starts = common(a["typed"].split(), b["typed"].split())
        new, changed = common(a["words"], b["words"])
        def show(loci):
            return " ".join(f"{i}/{j}" for i, j in loci)
        yield (a["kind"], a["name"], b["name"], old, show(starts), new, show(changed),
               int(bool(set(starts) & set(changed))) if old and new else "")


def occurrences(audit, destination):
    phrases = {"source": ORIGINAL, "experimental": GENERATED,
               "knower": "علام الغيوب".split(), "youth": "غلام الغيوب".split()}
    for kind in ("source", "experimental"):
        for i in range(9):
            phrases[kind + str(i + 1)] = phrases[kind][i:i + 4]
    probes = defaultdict(list)
    for k, words in phrases.items():
        phrase = tuple(audit.idx.get(w, -1) for w in words)
        probes[phrase[:2]].append((k, phrase))
    hits, families, records, totals = [], defaultdict(set), defaultdict(set), Counter()
    for p, (first, last, *_) in enumerate(audit.rows):
        words = audit.words[first:last]
        label = record(audit, p)
        for j, pair in enumerate(zip(words, words[1:])):
            for k, target in probes.get(pair, ()):
                if tuple(words[j:j + len(target)]) == target:
                    loc = location(audit, p, first + j)
                    f = audit.flags[first + j:first + j + len(target)]
                    hits.append([k, label, *loc, audit.place(p, first + j + len(target) - 1)["word"],
                                 sum(bool(b & 1) for b in f), sum(b >> 1 for b in f)])
                    families[k].add(label)
                    records[k].add(loc[0])
                    totals[k] += 1
    table(destination / "instances.csv", "string family pin paragraph first last split separate_waw", hits)
    table(destination / "strings.csv", "string words positions records families",
          ([k, " ".join(v), totals[k], len(records[k]), len(families[k])] for k, v in phrases.items()))


def joins(audit, cards, destination):
    audit.check_pairs()
    tokens, decomposition = [], []
    for card in cards:
        key = card["name"]
        if key not in POSITIVE:
            continue
        p, first = card["paragraph"], card["first"]
        score, _ = audit.leave_out(record(audit, p))
        n = len(card["words"])
        proposed = card["words"] + card["next"]["words"]
        source = audit.words[first:first + len(proposed)]
        altered = [u != v for u, v in zip(source, proposed)]
        assert len(source) == n + 8
        assert altered == card["changed"] + card["next"]["changed"]
        original = [audit.names[w] for w in source]
        new = [audit.names[w] for w in proposed]
        if key in ("F07", "F11"):
            length, loci = common(original[:n], ORIGINAL)
            assert length == len(ORIGINAL) == 12 and len(loci) == 1
            start = loci[0][0] - 1
            assert new[start:start+12] == GENERATED
            shared = set(range(start, start + 12))
        else:
            shared = set()
        counts = Counter()
        for j, (u, v) in enumerate(zip(source, proposed)):
            k, value = "", None
            if j:
                k = ("continuation" if j >= n else "inside" if j in shared and j-1 in shared
                     else "boundary" if j in shared or j-1 in shared else "elsewhere")
                if altered[j-1] or altered[j]:
                    value = score(proposed[j-1], v)
                    counts[k] += value
            flag = audit.flags[first+j]
            tokens.append([key, j + 1, *location(audit, p, first + j), int(j in shared),
                           int(j >= n), int(bool(flag & 1)), flag >> 1, original[j], new[j],
                           ("lexical" if lexical(original[j], new[j]) else "grammatical") if u != v else "",
                           k, value])
        assert counts["continuation"] == card["next"]["gain"]
        assert card["score"] == counts["inside"] + counts["boundary"] + counts["elsewhere"]
        decomposition.append([key, card["score"], counts["inside"], counts["boundary"],
                              counts["elsewhere"], card["score"] - counts["inside"], counts["continuation"],
                              sum(altered[n:n+2]), sum(altered[n:])])
    assert len(decomposition) == 3
    table(destination / "tokens.csv",
          "set index pin paragraph word shared continuation split conjunctions_before source proposed "
          "substitution incoming contribution", tokens)
    table(destination / "joins.csv",
          "set score inside boundary elsewhere excluding_internal next_gain changes_first_two changes_all_eight",
          decomposition)


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("assessed", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    folder = args.assessed / "packet"
    cards = read(folder / "key/sets.json")
    verdict = read(folder / "verdict.json")
    assert {k for k, v in verdict["sets"].items() if v["kind"] != "genuine" and v["goes_on"]} == set(POSITIVE)
    assert {q["name"] for q in cards} == set(verdict["sets"])
    args.output.mkdir(parents=True, exist_ok=False)
    table(args.output / "overlaps.csv", "group a b source_length source_loci tested_length tested_loci common_locus",
          pairwise(cards))
    audit = Audit(args.run)
    occurrences(audit, args.output)
    joins(audit, cards, args.output)


if __name__ == "__main__":
    main()
