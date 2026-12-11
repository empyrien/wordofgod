"""Retrospective check after seeing BB00067 paragraphs 21 and 40 and the prayer."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from counts import abjad, HERE, records, normalize, paragraphs, SNAPSHOT
from other import ending
from rhyme import describe


def run(folder):
    sources = []
    names = defaultdict(set)
    for pin,meta,raw in records(folder, "BB"):
        for i,t in enumerate(paragraphs(raw), 1):
            words = normalize(t).split()
            stripped = [w.removeprefix("ال") for w in words]
            if "قيوم" in stripped and "ديموم" in stripped:
                a = [j+1 for j,w in enumerate(stripped) if w=="قيوم"]
                b = [j+1 for j,w in enumerate(stripped) if w=="ديموم"]
                sources.append(dict(pin=pin, paragraph=i, qayyum=a, daymum=b))
            if pin=="BB00067" and i==21:
                assert "الديموم و حرفه القاف" in " ".join(words)
            for word in words:
                if abjad(word) is not None:
                    names[abjad(word)].add(word)
    result = dict(commit=SNAPSHOT["commit"], cooccurrences=sources)
    for key in ("rhyme", "other"):
        rows = json.loads((HERE/(key+".json")).read_text(encoding="utf8"))["rows"]
        details = []
        summary = Counter()
        for row in rows:
            a,b,c = row["triple"]
            value = abjad(a[0])
            suffix = ending(a,c)
            assert suffix==row["ending"]
            options = {w for w in names[value] if w.endswith(suffix)}
            summary["rows"] += 1
            summary["initial_value_equal"] += value==abjad(b)
            outcome = ("right" if b in options else "wrong") if len(options)==1 else ("empty" if not options else "ambiguous")
            summary[outcome] += 1
            details.append(dict(triple=[a,b,c],initial=a[0],value=value,ending=suffix,
                                observed=abjad(b), result=describe(options,b)))
        result[key]=dict(summary=summary,rows=details)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.write_text(json.dumps(run(a.collection), ensure_ascii=False, indent=2)+"\n", encoding="utf8")
