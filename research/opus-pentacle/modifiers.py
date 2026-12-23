"""Compare descriptions of the three attributes. Limits from fifty-five-plan.md."""
import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import re

from precedents import read_sources, txt, mark_list
from orders import ORDERS

PREFIX = r"[وف]?(?:ال)?"
SUFFIX = r"[هكي]?"
HEAD = {
    "C": re.compile(PREFIX + "امر" + SUFFIX),
    "K": re.compile(PREFIX + "علم" + SUFFIX),
    "P": re.compile(PREFIX + "قدر(?:ة|ه|ت[هكي])")
}
MOD = {
    "C": re.compile(PREFIX + "مستولي?[هة]?"),
    "K": re.compile(PREFIX + "نافذ[هة]?"),
    "P": re.compile(PREFIX + "مستطيل[هة]?")
}
LEX = ("نافذ", "مستول", "مستطيل")


def pairs(words):
    """All pairs in either direction, including an intervening word."""
    for j,w in enumerate(words):
        if not any(term in w for term in LEX):
            continue
        for t,pat in MOD.items():
            if pat.fullmatch(w):
                for i in range(max(0,j-2), min(len(words),j+3)):
                    if i != j and HEAD[t].fullmatch(words[i]):
                        yield i, j, t


def nearby(words, i, j):
    """Return every all-things marker with its start within four of either word.

    Allow the end of the marker to fall two positions further, e.g. شي ء.
    """
    lo = max(0, min(i,j)-4)
    hi = max(i,j)+5
    return [lo+m for m,_,_ in mark_list(words[lo:hi+2], True) if lo+m < hi]


def spans(ids):
    q = sorted(ids)
    for n, first in enumerate(q):
        a = first[0]
        for r in range(n+1,len(q)):
            second = q[r]
            if second[0]-a > 20:
                break
            if first[2] == second[2]:
                continue
            yield (first,second)
            for t in range(r+1,len(q)):
                third = q[t]
                if third[0]-a > 20:
                    break
                if third[2] not in (first[2],second[2]):
                    yield (first,second,third)


def ordered(marks):
    return any(all(a < b for a,b in zip(q,q[1:])) for q in product(*marks))


def trial():
    w = "امرك مستولي علي كلشيء وعلمك نافذ فوق كلشيء وقدرتك مستطيلة علي كلشيء".split()
    row = list(pairs(w))
    assert row == [(0,1,"C"),(4,5,"K"),(8,9,"P")]
    assert ordered([nearby(w,i,j) for i,j,_ in row])
    assert not ordered([[2],[2],[4]])
    assert not ordered([[5],[4],[1]])
    assert len(list(spans(row))) == 4
    assert list(pairs("والقدرة المستطيلة علي كل شيء والعلم النافذ في كل شيء".split())) == [
        (0,1,"P"),(5,6,"K")]
    assert list(pairs("علمك انت الان نافذ قدرتك وحدك هي مستطيلة".split())) == []


def main(a):
    trial()
    counts, single, combinations = {}, [], []
    for group,x in read_sources(a):
        w = x.w
        stats = counts.setdefault(group,Counter())
        stats["words"] += len(w)
        seq = list(pairs(w))
        marks = {(i,j):nearby(w,i,j) for i,j,_ in seq}
        for i,j,t in seq:
            stats[t] += 1
            stats[t+"A"] += bool(marks[i,j])
            single.append([group,x.key,x.loc(i),x.loc(j),t,w[i],w[j],x.refs(marks[i,j])])
        for run in spans(seq):
            order = "".join(t for i,j,t in run)
            mm = [marks[i,j] for i,j,t in run]
            ok = ordered(mm)
            stats[order] += 1
            stats[order+"A"] += int(ok)
            heads, modifiers = zip(*((i,j) for i,j,t in run))
            combinations.append([group,x.key,order,x.refs(heads),x.refs(modifiers),
                                 "|".join(x.refs(v) for v in mm),int(ok)])
            if a.contexts:
                print(order, x.key,x.loc(heads[0]),int(ok),
                      " ".join(w[max(0,heads[0]-12):heads[-1]+13]))
    a.out.mkdir(parents=True,exist_ok=True)
    txt(single,a.out,"modifier-words.csv","panel pin head descriptor kind noun adjective markers")
    txt(combinations,a.out,"modifier-groups.csv","panel pin order heads adjectives markers assigned")
    columns = ["words"] + [z+q for z in ["C","K","P","CK","KC","CP","PC","KP","PK",*ORDERS] for q in ["","A"]]
    txt([[g,*[c[k] for k in columns]] for g,c in sorted(counts.items())],
        a.out,"modifier-counts.csv","panel " + " ".join(columns))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("collection","plates","prayers","history","school","out"):
        parser.add_argument(key,type=Path)
    parser.add_argument("--contexts",action="store_true")
    main(parser.parse_args())
