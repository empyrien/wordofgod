"""Seven values vs adjacency for withheld middle names outside BH00870."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import sys

sys.dont_write_bytecode = True
from rhyme import describe
from counts import abjad, ADDRESSES, records, normalize, paragraphs, SNAPSHOT


def triples(words):
    for i, first in enumerate(words):
        if first == "بك" and words[i+1:i+2] == ["يا"]:
            step = 3
        elif first == "يا":
            step = 2
        else:
            continue
        if i+3*step > len(words):
            continue
        if all(words[i+j*step:i+(j+1)*step-1] == words[i:i+step-1] for j in (1,2)):
            names = tuple(words[i+step-1:i+3*step:step])
            if not {"يا", "بك"}.intersection(names):
                yield i+1, step, names


def ending(a, c):
    return next((a[-k:] for k in (2, 1) if a[-k:] == c[-k:]), "")


def predict(a, c, vocab, seven, before, after):
    suffix = ending(a, c)
    opts = {w for w in vocab if w.endswith(suffix)}
    return {"ending":opts, "seven":opts & seven, "reverse":opts & (before[a] | after[c]),
            "forward":opts & (after[a] | before[c])}


def run(folder, benchmark):
    excluded = {tuple(t["triple"]) for t in benchmark["rows"]}
    locations = defaultdict(list)
    for pin, meta, raw in records(folder, "BH"):
        if pin == "BH00870":
            continue
        for i, p in enumerate(paragraphs(raw), 1):
            for j, step, key in triples(normalize(p).split()):
                locations[key].append([pin, i, j, step])
    seen = sorted(set(locations) & excluded)
    for t in seen:
        del locations[t]
    outer = {w for a, _, c in locations for w in (a,c)}
    before, after = defaultdict(set), defaultdict(set)
    vocab = set()
    for pin, meta, raw in records(folder, "BB"):
        for p in paragraphs(raw):
            words = normalize(p).split()
            vocab.update(w for w in words if abjad(w) is not None)
            for a,b in zip(words, words[1:]):
                if b in outer:
                    before[b].add(a)
                if a in outer:
                    after[a].add(b)
    assert len(vocab) == benchmark["BB_types"]
    seven = {w for w in vocab if abjad(w) in ADDRESSES[:7]}
    summary = {k:Counter() for k in ("ending", "seven", "reverse", "forward", "intersection")}
    rows = []
    for a,b,c in sorted(locations):
        groups = predict(a, c, vocab, seven, before, after)
        groups["intersection"] = groups["seven"] & groups["reverse"]
        result = {}
        for method, words in groups.items():
            result[method] = describe(words, b)
            outcome = ("correct" if b in words else "wrong") if len(words)==1 else ("multiple" if words else "empty")
            summary[method][outcome] += 1
            summary[method]["contains_answer"] += b in words
        rows.append(dict(triple=[a,b,c], ending=ending(a,c), locations=sorted(locations[a,b,c]),
                         predictions=result))
    return dict(commit=SNAPSHOT["commit"], excluded=seen, unique=len(rows), seven_types=len(seven),
                total=sum(map(len,locations.values())), records=len({p[0] for loc in locations.values() for p in loc}),
                summary=summary, rows=rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    benchmark = json.loads(Path(__file__).with_name("rhyme.json").read_text(encoding="utf8"))
    args.out.write_text(json.dumps(run(args.collection, benchmark), ensure_ascii=False,
                                   separators=(",",":"))+"\n",encoding="utf8")
