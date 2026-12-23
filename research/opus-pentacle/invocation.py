"""Where do the nineteen, the square and the verse coincide? See invocation-361-plan.md.

Use the section divisions of the two websites. Check field-level alternatives.
No literal prayer text or commercial data are needed from a new source.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
import json
from math import comb
from pathlib import Path
from random import Random

# Same integer weights as balance.py. Do not import its 'geometry' and
# 'score' modules because the history dependencies use different ones.
VALUES = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                  [*range(1,10),*range(10,100,10),*range(100,1000,100),1000]))
VALUES["ة"] = 5
from fifty_five import EDITIONS, mark_list, phrase, sections, txt
from protection import groups

Y = "يا من كل شيء".split()
Q = "كل شيء هالك الا وجهه".split()
SEED, B = 20261223, 99999
MODES = {"free":(False,False), "supplied":(True,False), "grouped":(True,True)}
EXTENDED = {**VALUES, "ؤ":6, " ":0, "پ":2, "ژ":7, "چ":3, "گ":20}
TABLES = {f"h{h}_y{y}":dict(EXTENDED, **{"ء":h, "ئ":y})
          for h,y in product((0,1),(1,10))}
COLS = ("a","b","c","d","e","interior_ok")
CASES = ("nominal","actual")


def numeric(s):
    return {k:sum(tab[c] for c in s) for k,tab in TABLES.items()}


def addresses(raw, mode):
    a,b = MODES[mode]
    out = [[["يا"]+entry.split() for entry in groups(s,True,a,b)] for s in raw.values()]
    assert len(out)==100 and all(9<=len(sec)<=11 for sec in out)
    return out


def expressions(blocks, folded):
    """Complete list of words and exact places, counting an address at most once."""
    by_offset = defaultdict(dict)
    by_line = defaultdict(set)
    ordered = {}
    ordinal = 0
    for i,sec in enumerate(blocks,1):
        for j,w in enumerate(sec,1):
            ordinal += 1
            ordered[ordinal]=(i,j)
            tokens = [phrase(x) for x in w] if folded else w
            for k in range(len(tokens)):
                for length in range(1,min(5,len(tokens)-k)+1):
                    pair = " ".join(tokens[k:k+length])
                    by_offset[pair,k+1][ordinal] = " ".join(w[k:k+length])
                    by_line[pair].add(ordinal)
    return by_offset,by_line,ordered


def whole_blocks(positions, order, size):
    counts = Counter(order[t][0] for t in positions)
    return {s for s in counts if counts[s]==10==size[s]}


def occurrences(blocks, folded):
    by_offset, by_line, order = expressions(blocks,folded)
    size = {i:len(b) for i,b in enumerate(blocks,1)}
    attr = defaultdict(list)
    for (pair,k),xs in by_offset.items():
        attr[pair].extend((i,k,p) for i,p in xs.items())
    def place(rows):
        return " ".join(str(x) for x in sorted(rows))
    any_complete = {pair:whole_blocks(ns,order,size) for pair,ns in by_line.items()}
    for (pair,k),xs in sorted(by_offset.items()):
        if pair in ("يا","يا من","يا ذا"):
            continue
        shared = whole_blocks(xs,order,size)
        if not shared:
            continue
        other = any_complete[pair]
        different = sorted((i,j,w) for i,j,w in attr[pair] if w!=pair)
        yield "repeat", [pair,k,len(pair.split()),len(xs),len(by_line[pair]),place(shared),
                         place(other)," | ".join(f"{i}.{j} {w}" for i,j,w in different)]
    eligible = 0
    possible = 0
    all_eligible = Counter()
    counts = Counter()
    for pair,places in sorted(by_line.items()):
        if len(places)<2 or pair.count(" ")!=1:
            continue
        eligible += 1
        possible += len(places)
        numbers = numeric(pair)
        for n,i in enumerate(sorted(places),1):
            sec,j=order[i]
            full = sec in any_complete[pair]
            valid_rank = 2<=n<=31
            fixed = n==19
            for name,flag in [("all",True),("full",full),("rank_2_31",valid_rank),
                              ("rank_2_31_full",valid_rank and full),
                              ("rank_19",fixed),("rank_19_full",fixed and full),
                              ("at_361",i==361),("at_361_full",i==361 and full)]:
                all_eligible[name]+=int(flag)
            square = valid_rank and n*n==i
            direct = [key for key,num in numbers.items() if i==num]
            if not (square or direct):
                continue
            for name,flag in [("square",square),("19²",square and fixed),("value",direct),
                              ("value_square",square and direct),("value_19²",square and fixed and direct)]:
                if flag:
                    counts[name]+=1
                    counts[name+"_full"]+=int(full)
            evidence = " | ".join(f"{offset} {p}" for loc,offset,p in sorted(attr[pair]) if loc==i)
            yield "hit",[pair,len(places),n,i,sec,j,evidence,int(full),int(square)," ".join(direct),*numbers.values()]
    assert all_eligible["all"]==possible
    yield "summary",{"eligible_pairs":eligible,"eligible_locations":all_eligible,"matches":counts}


def features(blocks, folded):
    data = []
    for sec in blocks:
        flags = []
        for w in sec:
            t = [phrase(a) for a in w] if folded else w
            ix = [k for k in range(len(w)-1) if t[k:k+2]==Q[:2]]
            assert len(ix)<=1
            if folded:
                assert len(ix)==len(list(mark_list(w,True)))
            quote = bool(ix) and t[ix[0]:ix[0]+5]==Q
            flags.append((int(bool(ix)),t[:4]==Y,quote))
        data.append(tuple(flags))
    return tuple(data)


def profile(db):
    return tuple((len(s),sum(a for a,b,c in s)) for s in db)


def actual_rank(db):
    total=rank=0
    rows=[]
    for s,sec in enumerate(db,1):
        for j,(found,opening,quote) in enumerate(sec,1):
            total+=1
            rank+=found
            if total in (19,361) or found and rank in (19,28) or s==37:
                rows.append([s,j,total,found,rank if found else "",int(opening),int(quote)])
    return rows


def evaluate(sec, j, count, series):
    # 'count' before this section, j zero based
    if not 0<=j<len(sec) or not sec[j][0]:
        return (False,)*len(COLS)
    r = count+sum(t[0] for t in sec[:j+1])
    same = r==19
    full = len(sec)==10 and all(t[1] for t in sec)
    has = same and full
    starts = has and not j
    center = sec[j][2] and series==55 and r==28
    complete = starts and sec[-1][2] and series==55 and count+10==28
    return (True,same,starts,complete,center,has)


def score(db,shuffle):
    total = markers = 0
    series = sum(n for _,n in profile(db))
    result = [None,None]
    for slot,k in enumerate(shuffle):
        sec = db[k]
        if slot==36:
            result[0]=evaluate(sec,0,markers,series)
        if total<361<=total+len(sec):
            result[1]=evaluate(sec,360-total,markers,series)
        if all(result):
            break
        total+=len(sec)
        markers+=sum(t[0] for t in sec)
    assert all(v is not None for v in result)
    # Center alone means at any section, independent of the selected slot.
    markers=0
    center=False
    for k in shuffle:
        if secquote(db[k]):
            for j,t in enumerate(db[k]):
                if t[2] and evaluate(db[k],j,markers,series)[4]:
                    center=True
        markers+=sum(t[0] for t in db[k])
    return [row[:4]+(center,)+row[5:] for row in result]


@lru_cache(None)
def secquote(sec):
    return any(t[2] for t in sec)


@lru_cache(None)
def choices(classes):
    """Count subsets, preserving the multiplicity of interchangeable whole sections."""
    dp = Counter({(0,0,0):1})
    for (size,hits),amount in classes:
        update=Counter()
        for (n,extra,past),ways in dp.items():
            for j in range(amount+1):
                update[n+j,extra+(size-10)*j,past+hits*j]+=ways*comb(amount,j)
        dp=update
    check = Counter()
    for (n,extra,past),ways in dp.items():
        check[n]+=ways
    assert len(check)==100 and all(check[n]==comb(99,n) for n in check)
    return dp


def exact(db):
    """For one specified section and a given preceding set of size n,
    the probability is n!(99-n)!/100! = 1/(100 choose(99,n))."""
    secinfo=profile(db)
    series=sum(c for s,c in secinfo)
    assert sum(t[2] for sec in db for t in sec)==1
    sums = defaultdict(Counter)
    for k,sec in enumerate(db):
        if secinfo[k][1]==0:
            continue
        others = Counter(secinfo[:k]+secinfo[k+1:])
        dp = choices(tuple(sorted(others.items(),key=lambda t:t[1])))
        for (n,extra,past),ways in dp.items():
            if secquote(sec):
                if any(t[2] and evaluate(sec,i,past,series)[4] for i,t in enumerate(sec)):
                    sums["e"][n]+=ways
            for count,slot in [(0,0 if n==36 else -1),(1,360-10*n-extra)]:
                if not 0<=slot<len(sec):
                    continue
                outcome=evaluate(sec,slot,past,series)
                for key,yes in zip(COLS,outcome):
                    if key!="e" and yes:
                        sums[(count,key)][n]+=ways
    def add(ways):
        ratio=sum((Fraction(x,100*comb(99,n)) for n,x in ways.items()),Fraction())
        return {"p":float(ratio),"fraction":str(ratio)}
    return [{k:add(sums["e" if k=="e" else (idx,k)]) for k in COLS} for idx in range(2)]


def monte(tables):
    # Cache identical comparisons. The two editions need not have the same
    # section lengths. Use exactly the same shuffles for different lengths.
    rng=Random(SEED)
    stats={db:[[0]*len(COLS) for _ in CASES] for db in tables}
    ready=[]
    for db,counts in stats.items():
        numbers=[c for _,c in profile(db)]
        extra=[s-10 for s,_ in profile(db)]
        series=sum(numbers)
        quote, = [(i,j) for i,sec in enumerate(db) for j,t in enumerate(sec) if t[2]]
        before=sum(t[0] for t in db[quote[0]][:quote[1]])
        ready.append((db,numbers,extra,series,quote[0],before,counts))
    for run in range(B+1):
        p=list(range(100))
        if run:
            rng.shuffle(p)
        for db,hits,extra,series,k,prior,total in ready:
            n=sum(map(hits.__getitem__,p[:36]))
            lag=sum(map(extra.__getitem__,p[:36]))
            center=(series==55 and sum(map(hits.__getitem__,p[:p.index(k)]))+prior==27)
            first=evaluate(db[p[36]],0,n,series)
            pos=36
            j=-lag
            while j<0:
                pos-=1
                n-=hits[p[pos]]
                j+=len(db[p[pos]])
            while j>=len(db[p[pos]]):
                n+=hits[p[pos]]
                j-=len(db[p[pos]])
                pos+=1
            actual=evaluate(db[p[pos]],j,n,series)
            for idx,res in enumerate((first,actual)):
                for m,flag in enumerate(res):
                    total[idx][m]+=int(center if m==4 else flag)
            if run<=24:  # independent slow count
                assert score(db,p)==[s[:4]+(center,)+s[5:] for s in (first,actual)]
    return stats


def shuffled(tables):
    sims=monte(tables)
    results={}
    for db,counts in sims.items():
        p=exact(db)
        obs=score(db,list(range(100)))
        result={}
        for j,tag in enumerate(CASES):
            for k,x in enumerate(COLS):
                q=p[j][x]["p"]
                r=counts[j][k]
                assert abs(r-B*q-int(obs[j][k]))<=6*(B*q*(1-q))**.5+4
                p[j][x].update(observed=int(obs[j][k]),inclusive_hits=r,trials_including_observed=B+1)
            result[tag]=p[j]
        results[db]=result
    return results


def main(work,out):
    out.mkdir(parents=True,exist_ok=True)
    dbs={}
    summary={}
    repeat,hits,ordinal,blocks=[],[],[],[]
    for key in EDITIONS:
        raw=sections((work/"plates"/(key+".html")).read_text(encoding="utf8"),key)
        for mode in MODES:
            address=addresses(raw,mode)
            for s,sec in enumerate(address,1):
                if s==37:
                    for i,line in enumerate(sec,1):
                        if mode=="supplied":
                            blocks.append([key,i," ".join(line)])
            for label,folded in (("literal",False),("expanded",True)):
                name=f"{key}-{mode}-{label}"
                record=summary[name]={"irregular_lengths":{i:len(sec) for i,sec in enumerate(address,1) if len(sec)!=10}}
                db=dbs[name]=features(address,folded)
                for r in actual_rank(db):
                    ordinal.append([key,mode,label]+r)
                record.update(addresses=sum(k for k,v in profile(db)),markers=sum(v for k,v in profile(db)),
                              whole_section_at_start=[i for i,s in enumerate(db,1) if len(s)==10 and all(t[1] for t in s)],
                              whole_section_anywhere=[i for i,s in enumerate(db,1) if len(s)==10 and all(t[0] for t in s)])
                for event,row in occurrences(address,folded):
                    if event=="summary":
                        record.update(row)
                    elif event=="hit":
                        hits.append([key,mode,label]+row)
                    elif mode=="supplied":
                        repeat.append([key,label]+row)
    results=shuffled(set(dbs.values()))
    for name,db in dbs.items():
        summary[name]["whole_section_permutations"]=results[db]
    txt(blocks,out,"section-37.csv","edition address normalized")
    txt(ordinal,out,"invocation-ranks.csv","edition mode spelling section within ordinal marker rank opening quote")
    txt(repeat,out,"whole-sections.csv","edition spelling phrase offset length same_offset anywhere ten_at_offset ten_anywhere changed_forms")
    txt(hits,out,"square-and-value.csv",
        "edition mode spelling pair count rank ordinal section within as_printed full square equal_to_ordinal "+" ".join(TABLES))
    (out/"address-check.json").write_text(json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2)+"\n",
                                           encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    main(args.work,args.out)
