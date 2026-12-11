"""Test conservation and every positional map of the Báb's worked question."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from math import factorial, prod
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent / name) for name in ("fourteen", "abjad-weights")]
from counts import abjad, SNAPSHOT, records, paragraphs, normalize
from questions import read_questions
from predict import EDITIONS


def source(folder):
    _, _, raw = next(records(folder, "BB00506"))
    p = paragraphs(raw)[10]
    q = p.split("بتلک العبارة ", 1)[1].split(" فجآء", 1)[0]
    a = p.split("من الجفر", 1)[1].split(" خذ", 1)[0]
    left, right = ("".join(s.split()) for s in (q, a))
    assert len(left) == len(right) == 15 and Counter(left) == Counter(right)
    groups = {c: [i for i, x in enumerate(left) if x == c] for c in sorted(set(left))}
    maps = []
    for assignments in product(*(permutations(g) for g in groups.values())):
        positions = {c: iter(v) for c, v in zip(groups, assignments)}
        order = tuple(next(positions[c]) for c in right)
        assert "".join(left[i] for i in order) == right
        maps.append(order)
    multiplicity = prod(factorial(len(v)) for v in groups.values())
    assert len(maps) == len(set(maps)) == multiplicity
    keys = [normalize(s).replace(" ", "") for s in (q, a)]
    assert len(set(map(abjad, keys))) == 1
    return dict(question=q, answer=a, letters=Counter(left), arrangements=factorial(15)//multiplicity,
                maps=len(maps), abjad=abjad(keys[0]), last_words=abjad(normalize(a.split(" ",1)[1]).replace(" ",""))), maps


def spans(words, size):
    for i in range(len(words)):
        n = 0
        for j in range(i, len(words)):
            n += len(words[j])
            if n >= size:
                if n == size:
                    yield i, words[i:j+1]
                break


def key(s):
    return "".join(sorted(s))


def window_test(pairs, whole):
    sizes = {len("".join(q)) for _, q, a in pairs} if whole else {15}
    index = defaultdict(list)
    for i, q, a in pairs:
        for n in sizes:
            for j, words in spans(a, n):
                index[key("".join(words))].append((i, j, words))
    results = []
    eligible = Counter()
    for i, q, a in pairs:
        n = len("".join(q)) if whole else 15
        queries = list(spans(q, n))
        eligible["questions"] += bool(queries)
        eligible["question_windows"] += len(queries)
        count = sum(1 for _ in spans(a, n))
        eligible["answers"] += bool(count)
        eligible["both"] += bool(count and queries)
        eligible["own_comparisons"] += count*len(queries)
        for j, w in queries:
            for other, start, phrase in index[key("".join(w))]:
                results.append(dict(q=i, a=other, q_start=j+1, a_start=start+1, length=n,
                                    changed="".join(phrase)!="".join(w), disjoint=set(w).isdisjoint(phrase)))
    tests = Counter()
    for i, q, a in pairs:
        n = len("".join(q)) if whole else 15
        tests[n] += sum(1 for _ in spans(q, n))
    sizes_total = Counter()
    for k, matches in index.items():
        sizes_total[len(k)] += len(matches)
    eligible["other_comparisons"] = sum(tests[n]*sizes_total[n] for n in sizes)-eligible["own_comparisons"]
    return dict(counts=eligible, matches=results)


def run(folder, xhtml):
    digest = sha256(xhtml.read_bytes()).hexdigest()
    assert digest == EDITIONS["kitab-i-aqdas"][0]
    calibration, maps = source(folder)
    pairs = [(t.id, normalize(t.question).split(), normalize(t.answer).split()) for t in read_questions(xhtml)]
    rows = []
    score = [[0]*15 for _ in range(15)]
    hits = Counter()
    for i, q, a in pairs:
        x, y = "".join(q), "".join(a)
        row = dict(id=i, q=len(x), a=len(y), equal_length=len(x)==len(y), equal_bag=key(x)==key(y))
        hits["equal_length"] += row["equal_length"]
        hits["equal_bag"] += row["equal_bag"]
        if min(len(x), len(y)) >= 15:
            hits["eligible"] += 1
            x, y = x[:15], y[:15]
            equal = key(x)==key(y)
            exact = [j+1 for j, order in enumerate(maps) if "".join(x[k] for k in order)==y]
            hits["opening_bag"] += equal
            hits["opening_any_map"] += bool(exact)
            hits["opening_first_map"] += 1 in exact
            row.update(opening_bag=equal, exact_maps=exact,
                       first_score=sum(x[k]==y[j] for j, k in enumerate(maps[0])))
            for j, c in enumerate(y):
                for k, d in enumerate(x):
                    score[j][k] += c==d
        rows.append(row)

    def evaluate(order):
        return sum(score[j][k] for j,k in enumerate(order))

    scores = [evaluate(order) for order in maps]
    rng = Random(506)
    control = [evaluate(rng.sample(range(15), 15)) for _ in range(9999)]
    rank = sum(t>=scores[0] for t in scores)
    return dict(commit=SNAPSHOT["commit"], edition_sha256=digest, source=calibration, counts=hits, rows=rows,
                orders=[dict(positions=[n+1 for n in order], score=s) for order,s in zip(maps,scores)],
                positional=dict(actual=scores[0], at_least=rank, best=max(scores), worst=min(scores),
                                identity=evaluate(range(15)), random_mean=sum(control)/len(control),
                                random_tail=(1+sum(t>=scores[0] for t in control))/10000,
                                distribution=Counter(control)),
                whole_in_answer=window_test(pairs, True), fifteen=window_test(pairs, False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("xhtml", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    result = run(args.collection, args.xhtml)
    args.out.write_text(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2)+"\n",encoding="utf8")
