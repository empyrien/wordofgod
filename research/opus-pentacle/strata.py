"""Controls holding prayer form fixed. See rubric-plan.md.

Use only the two websites, with the supplied whole addresses. 'full' means
ten invocations all containing the candidate expression anywhere. 'opens' is
the more stringent test of the first address of a ten-address block starting
throughout يا من كل شيء. The two indicators are not independent.
"""
from collections import Counter,defaultdict
import argparse
import json
from math import isqrt
from pathlib import Path
from random import Random

from invocation import EDITIONS, B, SEED, addresses, expressions, numeric, sections
from mim import normalize, txt
from protection import BIDI

SCHEMES=("free","keep_preambles","also_first","also_all_and_length","units")
MODES=("supplied","grouped")
FORMS=("literal","expanded")


def form(raw,blocks):
    result=[]
    for (s,entry),lines in zip(raw.items(),blocks):
        text=normalize(entry.translate(BIDI))
        special=any(mark in text for mark in ("اللهم اني اسالك باسمك","اللهم اني اسئلك باسمك"))
        kind=tuple(int(w[:2]==["يا","من"]) for w in lines)
        result.append((special,kind))
    return result


def strata(info,name):
    sets=defaultdict(list)
    for i,(special,kind) in enumerate(info):
        if name=="free":
            key=0
        elif name=="units":
            # Group every special opening with everything up to the next one.
            if special:
                unit=i
            key=unit
        elif special:
            key=("fixed",i)
        elif name=="keep_preambles":
            key="ordinary"
        elif name=="also_first":
            key=kind[0]
        else:
            assert name=="also_all_and_length"
            key=kind
        sets[key].append(i)
    return tuple(tuple(g) for g in sets.values())


def orders(groups,name,trials=B):
    rng=Random(SEED)
    yield list(range(100))
    if name=="units":
        for _ in range(trials):
            p=list(groups)
            rng.shuffle(p)
            yield [i for g in p for i in g]
    else:
        unfixed=[g for g in groups if len(g)>1]
        for _ in range(trials):
            p=list(range(100))
            for g in unfixed:
                if g==groups[0] and len(g)==100:
                    rng.shuffle(p)
                    break
                chosen=list(g)
                rng.shuffle(chosen)
                for place,sec in zip(g,chosen):
                    p[place]=sec
            yield p


def candidates(blocks,folded):
    """Every expression of 1..5 words that CAN match the rule under any section order."""
    _,here,loc=expressions(blocks,folded)
    possible=[]
    denominators=Counter()
    for item,at in sorted(here.items()):
        if len(at)<2:
            continue
        length=len(item.split())
        for k in ("any",f"length_{length}"):
            denominators[k+"_expressions"]+=1
            denominators[k+"_positions"]+=len(at)
            denominators[k+"_ranks"]+=min(31,len(at))-1
        numbers=numeric(item)
        for n in set(numbers.values()):
            q=isqrt(n)
            if q<2 or q>31 or q>len(at) or q*q!=n:
                continue
            slots=[[] for _ in blocks]
            for a in sorted(at):
                i,j=loc[a]
                slots[i-1].append(j)
            vector=tuple(tuple(k) for k in slots)
            full=[i+1 for i,k in enumerate(vector) if len(k)==len(blocks[i])==10]
            row=(item,n,q,len(at)," ".join(k for k in numbers if numbers[k]==n),
                 " ".join(map(str,full)),sorted(at)[q-1])
            possible.append((row,vector))
    return (dict(sorted(denominators.items())),possible)


def evaluate(lengths,p,table,prefix):
    # ranks count an expression at most once per address
    passes=set()
    for word,address,rank,what,slots,total in table:
        b,j=prefix[address]
        i=p[b]
        if j not in slots[i]:
            continue
        order=sum(map(total.__getitem__,p[:b]))+slots[i].index(j)+1
        if order!=rank:
            continue
        entire=len(slots[i])==lengths[i]==10
        for cls in what:
            passes.add(cls)
            if entire:
                passes.add(cls+"_full")
                if j==1:
                    passes.add(cls+"_full_first")
        if word=="كل شيء" and i==36 and j==1 and entire:
            passes.add("opens")
    return passes


def slow(lengths,p,table):
    passed=set()
    for word,num,rank,what,slots,total in table:
        seen=0
        shift=0
        for i in p:
            for place in slots[i]:
                seen+=1
                if seen==rank and place+shift==num:
                    for cls in what:
                        passed.add(cls)
                        if lengths[i]==len(slots[i])==10:
                            passed.add(cls+"_full")
                            if place==1:
                                passed.add(cls+"_full_first")
                    if i==36 and place==1 and word=="كل شيء" and lengths[i]==len(slots[i])==10:
                        passed.add("opens")
            shift+=lengths[i]
    return passed


def sweep(lengths,scheme,groups,tables,trials=B):
    labels=["opens","all","all_full","all_full_first","pairs","pairs_full","pairs_full_first"]
    fixed=["at_37","at_361","opening_of_37","at_361_in_37","opening_of_37_at_361"]
    stats={tag:Counter() for tag in tables}
    tables={tag:[(item,n,q,("all","pairs") if len(item.split())==2 else ("all",),vec,list(map(len,vec)))
                for (item,n,q,*_),vec in rows] for tag,rows in tables.items()}
    positions={n for rows in tables.values() for item,n,*_ in rows}
    assert 361 in positions
    fixed_count=Counter()
    for t,p in enumerate(orders(groups,scheme,trials)):
        if t<10:
            assert sorted(p)==list(range(100))
        prefix={}
        for n in positions:
            pos=(n-1)//10
            actual=n-sum(map(lengths.__getitem__,p[:pos]))
            while actual<=0:
                pos-=1
                actual+=lengths[p[pos]]
            while actual>lengths[p[pos]]:
                actual-=lengths[p[pos]]
                pos+=1
            prefix[n]=(pos,actual)
        where,within=prefix[361]
        middle=p[where]==36
        criterion={"at_37":p[36]==36,"at_361":within==1,"opening_of_37":p[36]==36 and within==1,
                   "at_361_in_37":middle,"opening_of_37_at_361":middle and within==1}
        fixed_count.update([key for key,v in criterion.items() if v])
        for tag,table in tables.items():
            found=evaluate(lengths,p,table,prefix)
            if t<10:
                assert found==slow(lengths,p,table)
            s=stats[tag]
            if t==0:
                s.update("observed_"+key for key in found)
            s.update(found)
            if "opens" in found:
                s.update("opens_and_"+key for key,v in criterion.items() if v)
    return {tag:{"denominator":trials+1,"observed":[k for k in labels if s["observed_"+k]],
                 "hits":{k:s[k] for k in labels},
                 "condition":{"any":trials+1,**fixed_count},
                 "opening_given_position":{"any":s["opens"],**{key:s["opens_and_"+key] for key in fixed}}}
            for tag,s in stats.items()}


def main(work,out,trials=B):
    out.mkdir(parents=True,exist_ok=True)
    tests=defaultdict(dict)
    result={}
    potential=[]
    for ed in EDITIONS:
        raw=sections((work/"plates"/(ed+".html")).read_text(encoding="utf8"),ed)
        for mode in MODES:
            blocks=addresses(raw,mode)
            shape=form(raw,blocks)
            lengths=tuple(map(len,blocks))
            assert [i+1 for i,b in enumerate(blocks) if all(x[:4]==["يا","من","كل","شيء"] for x in b)]==[37]
            assert shape[0][0]
            for spelling in FORMS:
                name=f"{ed}-{mode}-{spelling}"
                totals,candidate=candidates(blocks,spelling=="expanded")
                result[name]={"opportunities":totals,"special":[i+1 for i,(a,b) in enumerate(shape) if a],
                              "schemes":{}}
                for row,_ in candidate:
                    potential.append([ed,mode,spelling,*row])
                for rule in SCHEMES:
                    groups=strata(shape,rule)
                    key=(lengths,rule,groups)
                    tests[key][name]=candidate
    for (lengths,rule,groups),jobs in tests.items():
        reduced=defaultdict(list)
        for name,candidate in jobs.items():
            reduced[tuple(candidate)].append(name)
        single={n[0]:cand for cand,n in reduced.items()}
        answer=sweep(lengths,rule,groups,single,trials)
        for names in reduced.values():
            for tag in names:
                record=result[tag]["schemes"][rule]=answer[names[0]].copy()
                record["same_group"]=[s+1 for s in next(g for g in groups if 36 in g)]
    txt(potential,out,"candidate-squares.csv","edition mode spelling expression value rank occurs tables full_in position_of_rank")
    (out/"conditioned.json").write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2)+"\n",
                                        encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path)
    cli.add_argument("out",type=Path)
    args=cli.parse_args()
    main(args.work,args.out)
