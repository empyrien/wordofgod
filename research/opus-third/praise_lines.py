"""Repeat the words inside the marked intervals. See praise-copies-plan.md.
python3 -B praise_lines.py COLLECTION QURAN_JSON PRAYERS OUTPUT.json
"""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby
import json
import sys

from praise import ROOTS, pieces, streams, encoded, put, VN
from fifth_word import raw_words


def rewrite(words,old,new):
    root=ROOTS[old]
    return [w.replace(root,ROOTS[new]) if w.count(root)==1 else w for w in words]


def trial(terms,tokenlist,indices):
    first,second,third=indices
    assert first<second<third
    lhs=tokenlist[first+1:second]
    rhs=tokenlist[second+1:third]
    a,b=(t[3] for t in terms[:2])
    guesses={x:rewrite(lhs,a,x) for x in ROOTS}
    assert guesses[a]==lhs and a!=b
    hits=sorted(k for k,g in guesses.items() if g==rhs and lhs)
    return dict(left=lhs,right=rhs,forecast=guesses[b],terms=terms,delta=len(rhs)-len(lhs),
                changed=lhs!=guesses[b],right_for=hits,unchanged=a in hits,
                wins=hits==[b],matches=b in hits)


def pins(words):
    return {(n,j):k for k,(n,j,w) in enumerate(words)}


def where(idx,words,term):
    i=idx[tuple(term[:2])]
    token=words[i][2]
    assert token
    if token in ("و","ف"):
        i+=1
    return i


def windows(row,words):
    # The address of a tagged form can be the detached conjunction which
    # introduces it. That conjunction is **before** the verb in the written
    # analysis, and belongs to the verb after joining. Never drop it silently.
    idx=pins(words)
    values=[w for n,j,w in words]
    seq=[group[0] for group in row["bundle"]]
    found=[]
    for i in range(len(seq)-2):
        group=seq[i:i+3]
        order=[where(idx,words,t) for t in group]
        found.append(trial(group,values,order))
    return found


def build(collection,quran,prayers,dest):
    sheets=Path(__file__).parent/"trial/praise/cases.jsonl"
    cases=defaultdict(list)
    for row in map(json.loads,sheets.read_text().splitlines()):
        if row.get("kind")=="pair" and row["use"]&1 and row["tag"]!=VN:
            cases[row["pin"]].append(row)
    result=[]
    counts=Counter()
    for panel,pin,fam,pars in streams(collection,quran,prayers):
        if pin not in cases:
            continue
        text=list(pars)
        written=list(raw_words(text))
        joined=[[(w.par,w.word,w.norm) for w in seg] for seg in pieces(text)]
        for row in cases.pop(pin):
            assert (panel,fam)==(row["panel"],row["family"])
            g=row["segment"]-1
            label="source" if row["seen"] else panel+"_"+row["pair"]
            counts[label]+=1
            for view,seq in (("written",written),("joined",joined)):
                for trial_row in windows(row,seq[g]):
                    result.append(dict(pin=pin,family=fam,group=label,view=view,**trial_row))
    assert not cases
    result.sort(key=lambda r:(r["group"],r["view"],r["pin"],r["terms"][0][:2]))
    totals=[]
    for label,rows in groupby(result,lambda r:(r["group"],r["view"])):
        rows=list(rows)
        assert len({(r["pin"],tuple(r["terms"][0][:2])) for r in rows})==len(rows)
        compact=dict(label=list(label),n=len(rows),families=len(set(r["family"] for r in rows)),
                     equal=sum(not r["delta"] for r in rows),frames=len({tuple(r["left"]) for r in rows}),
                     nonempty=sum(bool(r["left"]) for r in rows))
        compact.update({k:sum(r[k] for r in rows) for k in ("changed","unchanged","wins","matches")})
        totals.append(compact)
        print(compact)
    put(dest,encoded(dict(pairs=counts,comparisons=result,totals=totals)))


def checks():
    seq=[[3,5,"تسبحون","S"],[3,7,"تقدسون","Q"],[3,9,"توحدون","W"]]
    def run(s):
        return trial(seq,s.split(),[0,2,4])
    assert run("تسبحون بسبحه تقدسون بقدسه توحدون")["wins"]
    assert run("تسبحون عنه تقدسون عنه توحدون")["matches"]
    assert not run("تسبحون عنه تقدسون عنه توحدون")["wins"]
    assert run("تسبحون بسبحه تقدسون بوحده توحدون")["right_for"]==["W"]
    assert not trial(seq,["تسبحون","تقدسون","توحدون"],[0,1,2])["matches"]
    z=trial(seq,"تسبحون بسبحه تقدسون بقدسه هنا توحدون".split(),[0,2,5])
    assert not z["matches"] and z["delta"]==1
    assert rewrite(["سبحسبح","سبح"],"S","Q")==["سبحسبح","قدس"]


if __name__=="__main__":
    checks()
    if len(sys.argv)>1:
        build(*map(Path,sys.argv[1:]))
