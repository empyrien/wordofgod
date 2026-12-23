"""Diagnostics for the first comparison. Only the original tests can support it.

See diagnostics.md. Use assigned/fold-X/opened/test1 from study.py locally.
No source text in public output. Omitted from the primary gates.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import argparse
import json
from math import comb, isclose
from pathlib import Path
import random

from study import PARTS, TESTED, digest, frozen_rows, load_json, look, collection, first_test


def tally_sign(sums):
    """One independent random sign per component. Include the observed sign and ties."""
    weights=Counter(abs(v) for v in sums if v)
    tally={0:1}
    for w,n in weights.items():
        update=Counter()
        local=[(w*(n-2*j),comb(n,j)) for j in range(n+1)]
        for v,m in tally.items():
            for value,k in local:
                update[v+value]+=k*m
        tally=update
    cases=2**sum(weights.values())
    assert sum(tally.values())==cases
    assert all(tally[-v]==count for v,count in tally.items())
    bound=sum(sums)
    ties=tally[bound]
    inclusive=sum(cnt for k,cnt in tally.items() if k>=bound)
    return {"units":len(sums),"zero":len(sums)-sum(weights.values()),
            "difference":bound, "tie_probability":ties/cases,
            "p":inclusive/cases if sums else None}


def margins(a,n,b,m):
    if not n or not m:
        return None
    return float(Fraction(sum(comb(n,x)*comb(m,a+b-x) for x in range(a,min(n,a+b)+1)),comb(n+m,a+b)))


def assign_first(rows):
    """Assignment in only one fold, independent of what would have been excluded in later folds."""
    return [dict(row,group=row["id"],round=0,texts=[row[t]["pin"] for t in ("left","right")],
                 text_families=[row[t]["family"] for t in ("left","right")],
                 families=sorted({s[1] for s in row["support"] if not s[5]}))
            for row in rows if row["kind"] in TESTED]


def identity(row):
    # The span is the four words, the overlap, and the four after it.
    assert len(row["words"])==row["overlap"]+8
    name=digest(" ".join(row["words"]))
    assert row["id"]==name
    return name


def features(row):
    yield from (("family",family) for family in row["text_families"])
    w=row["words"]
    for i in range(len(w)-6):
        yield "phrase",tuple(w[i:i+7])


def connected(records,pairs):
    """Union-find on training data alone, before seeing outcomes."""
    parent=list(range(len(pairs)))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    seen={}
    for i,(a,b,*_) in enumerate(pairs):
        for key in (a,b):
            for label in features(records[key]):
                x,y=root(seen.setdefault(label,i)),root(i)
                if x!=y:
                    parent[max(x,y)]=min(x,y)
    by=defaultdict(list)
    for i in range(len(pairs)):
        by[root(i)].append(i)
    return list(by.values())


def matched(records,pairs,outcome):
    """Pairs in order of new ID. No choice within a tie uses either outcome."""
    pairs=sorted(pairs)
    linked=connected(records,pairs)
    assert len({a for a,b,*_ in pairs})==len(pairs)
    distinct={}
    diff=[]
    cell=Counter()
    distance=Counter()
    for a,b,d,delta,*_ in pairs:
        assert records[a]["round"]==records[b]["round"]
        assert (records[a]["kind"],records[b]["kind"])==("new","false")
        x,y=int(outcome[a]),int(outcome[b])
        v=x-y
        diff.append(v)
        cell[str(x)+str(y)]+=1
        distinct.setdefault(b,v)
        distance[d]+=1
    return {"pairs":len(pairs),"different_controls":len(distinct),
            "new_by_control":{s:cell[s] for s in ("00","01","10","11")},
            "distances":dict(sorted(distance.items())),
            "sizes":dict(sorted(Counter(len(z) for z in linked).items())),
            "individual":tally_sign(diff),"first_of_control":tally_sign(list(distinct.values())),
            "joint":tally_sign([sum(diff[i] for i in z) for z in linked])}


def exposure(counts):
    return {"distinct":len(counts),"uses":sum(counts.values()),
            "largest":max(counts.values(),default=0),
            "top_families":[[k,v] for k,v in sorted(counts.items(),key=lambda t:(-t[1],t[0]))[:10]]}


def review(rows,opened,test):
    by={identity(r):r for r in rows if not r["exposed"]}
    assert len(by)==sum(not r["exposed"] for r in rows)
    found={r["id"] for r in opened if r["found"]}
    counts={kind:[sum(key in found for key,r in by.items() if r["kind"]==kind),
                   sum(r["kind"]==kind for r in by.values())] for kind in TESTED}
    assert counts==test["found of all"]
    p=margins(*counts["new"],*counts["false"])
    if p is not None:
        assert isclose(test["p"],p,rel_tol=1e-7,abs_tol=1e-12),(test["p"],p)
    summary=matched(by,test["matched"]["pairs"],{key:key in found for key in by})
    assert summary["new_by_control"]["10"]==test["matched"]["only the new one found"]
    assert summary["new_by_control"]["01"]==test["matched"]["only the false one found"]
    held={q["id"]:q["texts"] for q in opened}
    counts_by_group=defaultdict(Counter)
    concentration={}
    for kind in TESTED:
        wings=Counter()
        witnesses=Counter()
        shared=Counter()
        for name,r in by.items():
            if r["kind"]!=kind:
                continue
            a,b=r["text_families"]
            assert a in r["families"] and b in r["families"],(name,kind,a,b)
            assert a!=b
            wings.update({a,b})
            holders={w["family"] for w in held[name]}
            assert not (holders & set(r["families"]))
            witnesses.update(holders)
            shared.update(r["families"])
            group=counts_by_group[(kind,r["round"]," + ".join(r["authors"]))]
            group.update({"n":1,"positive":int(bool(holders)),"identical_keys":int(any(
                 x["exact"] for x in held[name]))})
        concentration[kind]=dict(wings=exposure(wings),positive=exposure(witnesses),all_overlap=exposure(shared))
    check={k:[sum(v["identical_keys"] for t,v in counts_by_group.items() if t[0]==k),counts[k][1]]
           for k in TESTED}
    assert check==test["found with all words in a row, anywhere in a text"]
    return dict(counts=counts, exact_counts=check, exact_fisher=p, paired=summary, use_by_family=concentration,
                by_round_and_authors=[dict(kind=k,held_out=h,authors=a,**v)
                                      for (k,h,a),v in sorted(counts_by_group.items())])


def audit(folder,source,reader=collection):
    f=folder
    rows=list(frozen_rows(f,"assigned"))
    opened=list(frozen_rows(f,"opened"))
    test=load_json(f/"test1.json")
    result=review(rows,opened,test)
    first=assign_first(frozen_rows(f,"fold-0"))
    if first:
        db=reader(source,{0})
        fresh=look(db,first)
        del db
        by_id={t["id"]:t for t in fresh}
        rounds={r["id"]:r["round"] for r in rows}
        assert all(by_id[t["id"]]==t for t in opened if t["id"] in by_id and
                   rounds[t["id"]]==0)
        result["only_round_zero"]=review(first,fresh,first_test(first,fresh))
    groups=Counter()
    arose=defaultdict(dict)
    equal=Counter()
    for turn in range(PARTS):
        pool=list(frozen_rows(f,f"fold-{turn}"))
        for r in pool:
            if r["kind"] not in TESTED:
                continue
            key=identity(r)
            assert turn not in arose[key]
            arose[key][turn]=r["kind"]
    assert set(arose)=={r["id"] for r in rows}
    for r in rows:
        k=r["id"]
        all_turns=arose[k]
        assert all_turns=={int(t):v for t,v in r["rounds"].items()}
        priority=min(all_turns,key=lambda x:digest(f"opus-third/round/{k}/{x}"))
        assert priority==r["round"] and r["kind"]==all_turns[priority]
        groups[" ".join(f"{t}:{v}" for t,v in sorted(all_turns.items()))]+=1
        equal[len(all_turns)]+=1
    result["assignment"]={"multiplicity":dict(sorted(equal.items())),
                          "combinations":dict(sorted(groups.items())),
                          "changes_kind":sum(len(set(d.values()))>1 for d in arose.values()),
                          "tie_policy":"lower SHA-256 of opus-third/round/<ID>/<round> wins"}
    return result


def selftest():
    rng=random.Random(519361)
    for length in range(1,10):
        for _ in range(25):
            v=[rng.randint(-3,3) for i in range(length)]
            expected=sum(sum(s*y for s,y in zip(sign,v))>=sum(v)
                         for sign in product((-1,1),repeat=len(v)))/2**len(v)
            assert tally_sign(v)["p"]==expected
    for a,b in ((2,0),(3,4),(0,3),(6,5)):
        ways=list(combinations(range(13),a+b))
        assert sum(sum(i<6 for i in choice)>=a for choice in ways)/len(ways)==margins(a,6,b,7)
    assert margins(0,0,3,9) is None
    rows={q:{"text_families":[f"f{2*q}",f"f{2*q+1}"],"words":[f"w{q}.{n}" for n in range(15)]} for q in range(8)}
    pairs=[(0,1),(2,3),(4,5),(6,7)]
    assert connected(rows,pairs)==[[0],[1],[2],[3]]
    rows[2]["text_families"][1]=rows[6]["text_families"][0]
    rows[5]["words"][-6:]=rows[7]["words"][:6]
    assert connected(rows,pairs)==[[0],[1,3],[2]]
    rows[5]["words"][-7:]=rows[7]["words"][:7]
    assert connected(rows,pairs)==[[0],[1,2,3]]
    print("Checked 225 sign distributions, Fisher margins, and transitive links of six versus seven words.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path,nargs="?")
    parser.add_argument("collection",type=Path,nargs="?")
    parser.add_argument("result",type=Path,nargs="?")
    args=parser.parse_args()
    selftest()
    if args.folder is not None:
        result=audit(args.folder,args.collection)
        with args.result.open("x",encoding="utf8") as fp:
            fp.write(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
