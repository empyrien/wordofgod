"""Two opportunities to exchange continuations. See double-plan.md.

python3 -B double.py                         # invented checks
python3 -B double.py make COLLECTION trial NEW
python3 -B double.py check COLLECTION INPUT NEW.json

"""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations,product
from math import comb
from pathlib import Path
import sys

import both_sides as b
from check_context import direct
from case_sources import inventory,listing
from order_check import load,encoded,put
from prior_verse import blocked,inclusion
import study as s

LABELS=tuple("".join(labels) for labels in product("AB","CD","XY"))
PAIRS=tuple(zip(LABELS[:4],reversed(LABELS[4:])))
assert PAIRS[0]==("ACX","BDY") and PAIRS[-1]==("ADY","BCX")


def sha(txt):
    return sha256(txt.encode("utf8")).hexdigest()


def key(m,n):
    return sha("double-source-1/"+" ".join(m)+"/"+" ".join(n))


def show(pieces,route):
    u,v,w=route
    return pieces[u]+pieces["M"]+pieces[v]+pieces["N"]+pieces[w]


def local(pieces):
    routes={k:show(pieces,k) for k in LABELS}
    assert len({tuple(x) for x in routes.values()})==8
    for k in range(1,10):
        counts=[Counter(b.windows(routes[x],k))+Counter(b.windows(routes[y],k)) for x,y in PAIRS]
        if k<9:
            assert all(c==counts[0] for c in counts)
        else:
            assert len({frozenset(c.items()) for c in counts})==4
    return routes


def supports(sequence,sets):
    return {a+c:sorted(sets[a]&sets[c]) for a,c in combinations(sequence,2)}


def grade(pieces,rare):
    sets={x:set(pieces[x])&rare for x in "ABCDXY"}
    options=[]
    for one,two in PAIRS:
        proof={**supports(one,sets),**supports(two,sets)}
        score=sum(len(x) for x in proof.values())
        ordered=sorted(" ".join(show(pieces,k)) for k in (one,two))
        rank=sha("couple-1/"+"/".join(ordered))
        options.append(dict(routes=[one,two],score=score,proof=proof,rank=rank))
    return sorted(options,key=lambda x:(-x["score"],x["rank"]))


def eligible(tape,previous,counts):
    """List every possible first and second pivot, without sampling or scores."""
    joins=defaultdict(list)
    for a,b2 in tape.twice(counts):
        i,j=tape.record(a),tape.record(b2)
        if tape.pins[i][:2]!=tape.pins[j][:2] or tape.families[i]==tape.families[j]:
            continue
        if min(a,b2)<24 or b2+31>len(tape.seq):
            continue
        if not all(tape.seq[a-24:a+31]) or not all(tape.seq[b2-24:b2+31]):
            continue
        if tape.seq[a-1]==tape.seq[b2-1] or tape.seq[a+7]==tape.seq[b2+7]:
            continue
        joins[i,j].append((a,b2))
    counts["record pairs"]=len(joins)
    counts["anchors"]=sum(map(len,joins.values()))
    result=[]
    for (i,j),pts in joins.items():
        if len(pts)<2:
            continue
        counts["multiple anchors"]+=1
        pts.sort()
        # For every window the first pivot has >=24 words to the left and
        # >=16+7+24 to the right. At the second the inequalities reverse.
        for at,(a,u) in enumerate(pts):
            for c,v in pts[at+1:]:
                if c-a>71:
                    break
                if c-a<23 or not 23<=v-u<=71:
                    continue
                counts["distance"]+=1
                if not all(tape.seq[a:c]) or not all(tape.seq[u:v]):
                    counts["boundary"]+=1
                    continue
                m=tuple(tape.text(a,7))
                n=tuple(tape.text(c,7))
                assert m!=n and m==tuple(tape.text(u,7)) and n==tuple(tape.text(v,7))
                terms=[Counter(b.windows(tape.text(start-24,end-start+55),7))
                       for start,end in ((a,c),(u,v))]
                if set(terms[0])&set(terms[1])!={m,n}:
                    counts["other shared seven"]+=1
                    continue
                assert all(x[m]==x[n]==1 for x in terms)
                if (set(terms[0])|set(terms[1]))&previous:
                    counts["previous"]+=1
                    continue
                counts["eligible "+tape.pins[i][:2]]+=1
                result.append((key(m,n),i,j,a,u,c,v))
    return sorted(result)


def choose(t,queue,counts):
    blocked_families=set()
    blocked_grams=set()
    kept={}
    decisions=[]
    for code,i,j,a,u,c,v in queue:
        author=t.pins[i][:2]
        fam={t.families[i],t.families[j]}
        assert len(fam)==2
        windows=[t.text(start-24,end-start+55) for start,end in ((a,c),(u,v))]
        grams={x for seq in windows for x in b.windows(seq,7)}
        if counts["kept "+author]>=24:
            reason="full"
        elif fam&blocked_families:
            reason="repeated family"
        elif grams&blocked_grams:
            reason="repeated seven"
        else:
            reason="kept "+author
            blocked_families.update(fam)
            blocked_grams.update(grams)
            parts={"A":t.text(a-24,24),"B":t.text(u-24,24),
                   "C":t.text(a+7,c-a-7),"D":t.text(u+7,v-u-7),
                   "X":t.text(c+7,24),"Y":t.text(v+7,24),
                   "M":t.text(a,7),"N":t.text(c,7)}
            all_eight=local(parts)
            assert [all_eight[z] for z in PAIRS[0]]==windows
            src=[dict(pin=t.pins[r],family=t.families[r],
                      positions=[[t.para[h],t.nums[h]] for h in range(first-24,last+31)])
                 for r,first,last in ((i,a,c),(j,u,v))]
            kept[code]=dict(author=author,pieces=parts,sources=src)
        counts[reason]+=1
        decisions.append([code,reason,t.pins[i],t.pins[j],a,u,c,v])
    return kept,decisions


def score_all(t,kept,cat):
    """Document frequency, never the number of tokens, with the entire family removed."""
    relevant=defaultdict(set)
    for row in kept.values():
        words={w for k in "ABCDXY" for w in row["pieces"][k]}
        for src in row["sources"]:
            relevant[src["family"]].update(words)
    by=defaultdict(Counter)
    totals=Counter(t.families)
    for i,f in enumerate(t.families):
        if f in relevant:
            right=t.starts[i+1] if i+1<len(t.starts) else len(t.seq)
            seen={t.forms[x] for x in t.seq[t.starts[i]:right] if x}
            by[f].update(relevant[f]&seen)
    for row in kept.values():
        x,y=row["sources"]
        fa,fb=x["family"],y["family"]
        size=len(t.pins)-totals[fa]-totals[fb]
        freqs={w:t.docs[w]-by[fa][w]-by[fb][w] for w in sorted(relevant[fa])}
        assert all(0<=v<=size for v in freqs.values()) and relevant[fa]==relevant[fb]
        rare={w for w in freqs if 100*freqs[w]<size}
        shared=set.intersection(*(set(listing(cat[u["pin"]]["Manuscripts"])["volumes"])
                                  for u in row["sources"]))
        row.update(records=size,frequency=freqs,rare=sorted(rare),shared=sorted(shared),
                   options=grade(row["pieces"],rare))


def tail(h,n):
    return sum(comb(n,i)*3**(n-i) for i in range(h,n+1))/4**n


def board(rows):
    n=len(rows)
    wins=unique=ties=0
    for obj in rows:
        r=obj["options"]
        top=tuple(r[0]["routes"])==PAIRS[0]
        tied=r[0]["score"]==r[1]["score"]
        wins+=top
        unique+=top and not tied
        ties+=tied
    return dict(n=n,wins=wins,unique=unique,ties=ties,p=tail(wins,n),p_unique=tail(unique,n),
                enough=n>=12,passes=(n>=12 and unique*2>=n and tail(unique,n)<=.01))


def make(collection,trial,dest):
    fam,prev=blocked(trial)
    fam.update(inclusion.GROUPS[p]["main"] for p in ("BH00176","BH00775","BH00002","BH02632"))
    t=b.Tape()
    for pin,f,pars in sorted(inclusion.readings(collection),key=lambda x:x[0]):
        if f not in fam:
            t.append(pin,f,pars)
    b.shapes.cache_clear()
    counts=Counter()
    kept,decisions=choose(t,eligible(t,prev,counts),counts)
    score_all(t,kept,inventory.catalog(collection))
    results={k:board([v for v in kept.values() if k=="all" or v["author"]==k]) for k in ("all","BB","BH")}
    dest.mkdir(exist_ok=False)
    put(dest/"cases.json",encoded(kept))
    put(dest/"design.json",encoded(dict(excluded=sorted(fam),previous=len(prev),decisions=decisions,
                                         counts=counts,rank=results,records=len(t.pins))))
    print(counts,results)


def check(collection,source,dest):
    cases=load(source/"cases.json")
    at={q:{t:[] for t in LABELS} for q in cases}
    find=defaultdict(lambda:defaultdict(dict))
    for q,z in cases.items():
        for choice,words in local(z["pieces"]).items():
            key=tuple(words)
            subset=find[words[0]][len(words)]
            assert key not in subset
            subset[key]=(q,choice)
    seen=0
    for pin,f,paras in inclusion.readings(collection):
        seen+=1
        words=[]
        pos=[]
        for par,text in paras:
            num=0
            for j,part in enumerate(s.OMISSION.split(text)):
                if j:
                    words.append(None)
                    pos.append(None)
                for chunk in part.split():
                    for w in direct(chunk):
                        num+=1
                        words.append(w)
                        pos.append([par,num])
        if len(words)<78:
            continue
        for i,w in enumerate(words):
            if w not in find:
                continue
            for size,keys in find[w].items():
                if i+size>len(words):
                    continue
                target=keys.get(tuple(words[i:i+size]))
                if target:
                    q,label=target
                    if label in PAIRS[0] and cases[q]["sources"][int(label=="BDY")]["pin"]==pin:
                        assert pos[i:i+size]==cases[q]["sources"][int(label=="BDY")]["positions"]
                    at[q][label].append([pin,f,pos[i],pos[i+size-1]])
    assert seen==12312
    for q,row in at.items():
        for t in PAIRS[0]:
            assert any(z[0]==cases[q]["sources"][int(t=="BDY")]["pin"] for z in row[t])
    hits=Counter({t:sum(bool(a[t]) for a in at.values()) for t in LABELS})
    print(seen,hits)
    put(dest,encoded(dict(all_hits=at,records=seen,hits=hits)))


def unit():
    a=dict(A=["طلب"]*24,B=["عفو"]*24,C=["طلب"]*16,D=["عفو"]*64,X=["طلب"]*24,Y=["عفو"]*24,
           M="هو من وضع هذه الكلمة في سياقها".split(),N="هل تعرف اين يكون موقع هذا القول".split())
    z=local(a)
    assert len(z["ACX"])==78 and len(z["BDY"])==126
    r=grade(a,{"طلب","عفو"})
    assert r[0]["routes"]==["ACX","BDY"] and [x["score"] for x in r]==[6,2,2,2]
    assert grade({**a,"C":a["D"],"D":a["C"]},{"طلب","عفو"})[0]["routes"]==["ADX","BCY"]
    assert [x["score"] for x in grade(a,set())]==[0]*4
    assert tail(2,2)==1/16 and tail(1,2)==7/16 and tail(0,0)==1
    assert not board([dict(options=r)]*11)["passes"] and board([dict(options=r)]*12)["passes"]
    t=b.Tape()
    t.append("BH001","one",[(1," ".join(z["ACX"]))])
    t.append("BH002","two",[(1," ".join(z["BDY"]))])
    c=Counter()
    q=eligible(t,set(),c)
    chosen,why=choose(t,q,c)
    assert len(q)==len(chosen)==1 and next(iter(chosen.values()))["pieces"]==a
    assert not eligible(t,{tuple(a["M"])},Counter())
    t.append("BH003","three",[(1," ".join(a["N"]))])
    assert not eligible(t,set(),Counter())


if __name__=="__main__":
    unit()
    if len(sys.argv)>1:
        {"make":make,"check":check}[sys.argv[1]](*map(Path,sys.argv[2:]))
