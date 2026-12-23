"""Verify a retrospective identity in the Waw prayer and count subsets exactly.

Independent of the comparison, alphabet and slot code. No stored positions
or transcript corrections are inputs. Counts in alternative sample spaces
are conditional frequencies, never a discovery-wide p-value.
"""
import argparse
from collections import Counter
import csv
from itertools import combinations,permutations,product
from math import comb
from pathlib import Path
import re
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"all-records"))
import inclusion

LETTERS="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
SCHOOL="ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
VALUES=(1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,900,1000)
WEIGHT=dict(zip(LETTERS,VALUES))
VECTORS={"abjad":LETTERS,"descending":LETTERS[::-1],"hija":SCHOOL,"hija_reverse":SCHOOL[::-1]}
ALL=tuple(range(1,29))


def save(folder,title,cols,rows):
    with (folder/title).open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(cols.split())
        w.writerows(rows)


def tokens(raw):
    # Independent literal processing for this paragraph only. Keep the
    # hamza seat, ta marbuta and all word breaks except the bracket.
    t=unicodedata.normalize("NFC",raw).translate(str.maketrans("یکآأإ","يكااا"))
    return "".join(c for c in t if c.isalpha() or c.isspace() or c in "[]").split()


def parse(raw,mode):
    words=tokens(raw)
    boundary=words.index("بدل")
    left=words[:boundary]
    pos=[i for i,s in enumerate(left) if s=="عند"]
    subject=[left[j-1] for j in pos]
    addressed=[left[j+1] for j in pos]
    q=words[words.index("واجعل")+1:]
    q=q[:q.index("اذ")]
    assert len(pos)==28 and len(q)==56
    assert all(w.endswith("ك") for w in addressed)
    assert all(w.endswith("ي") for w in q[1::2])
    removed=[]
    attached=[]
    for i,word in enumerate(q[::2]):
        if i:
            assert word.startswith("و")
        if "[" in word:
            first,alt=word.rstrip("]").split("[")
            assert alt.endswith("ك") and i==25
            word=first if mode=="first" else "و"+alt
        attached.append(word)
        removed.append(word[int(i>0):])
    assert all(w.endswith("ك") for w in removed)
    return subject,addressed,removed,q[1::2],attached


def weight(i):
    # Positions are ordered 1 through 28. The four decimal places begin
    # at 1, 10, 19, 28. No wraparound or reduction modulo 28.
    k,d=divmod(i-1,9)
    return (d+1)*10**k


def matches(a,b):
    assert len(a)==len(b)==28
    return tuple(i for i,(x,y) in enumerate(zip(a,b),1) if x==y)


def total(m):
    return sum(weight(i) for i in m)


def score(a,b):
    m=matches(a,b)
    return len(m),total(m)


def join(seq):
    return " ".join(str(s) for s in seq)


def slide(sets):
    for label,(a,b) in sets.items():
        for orientation,v in (("forward",b),("reverse",b[::-1])):
            for k in range(28):
                m=matches(a,v[k:]+v[:k])
                for order,letters in VECTORS.items():
                    s=sum(WEIGHT[letters[j-1]] for j in m)
                    if order=="abjad":
                        assert total(m)==s
                    yield label,orientation,k,order,len(m),s,join(m)


def distribution(positions,n):
    """Coefficient table, number of ways to select n terms with each sum."""
    table=[Counter() for _ in range(n+1)]
    table[0][0]=1
    for i,p in enumerate(positions,1):
        a=weight(p)
        for k in range(min(i,n),0,-1):
            for value,count in table[k-1].items():
                table[k][value+a]+=count
    assert sum(table[n].values())==comb(len(positions),n)
    return table[n]


def with_grammar(count,first,tail,initial_hits=None,chosen_ten=None):
    """Split at 10 because only the first ten have a first-person suffix.

    Return a counter indexed by (total, same first-person forms, their sum).
    When 9 matches on the addressed side alone, the subject necessarily
    differs. The controls preserve that irregular pair and the grammar.
    """
    out=Counter()
    for n in range(first,min(count,10)+1):
        if initial_hits is not None and n!=initial_hits:
            continue
        k=count-n
        pool=tuple(range(11,29-tail))
        if k>len(pool):
            continue
        right=distribution(pool,k)
        prefixes=Counter()
        for b in combinations(range(first+1,11),n-first):
            a=tuple(range(1,first+1))+b
            if chosen_ten is not None and chosen_ten!=a:
                continue
            c=tuple(i for i in a if i!=9)
            prefixes[total(a),len(c),total(c)]+=1
        for (v,g,t),freq in prefixes.items():
            for cost,m in right.items():
                out[v+cost,g,t]+=freq*m
    return out


def prefix_joint(fixed_count,tail=0):
    pool=range(fixed_count+1,29-tail)
    return Counter({total(range(1,fixed_count+1))+x:m for x,m in distribution(pool,14-fixed_count).items()})


def grouped(pattern):
    m=tuple(sorted(pattern))
    return total(m),sum(i<=10 and i!=9 for i in m),total(i for i in m if i<=10 and i!=9)


def stats(label,dist,goal=1000):
    hist=Counter()
    for (s,g,u),count in dist.items():
        hist[s]+=count
    size=sum(hist.values())
    asrare=sum(n for n in hist.values() if n<=hist[goal])
    letter=sum(hist[v] for v in VALUES)
    seven=sum(v for (s,g,u),v in dist.items() if g==7)
    both=sum(v for (s,g,u),v in dist.items() if s==goal and g==7)
    return [label,size,len([h for h in hist.values() if h]),hist[goal],hist[goal]/size,
            letter,asrare,seven,both,dist[goal,7,31]]


def grouped_cases(m):
    # Binary runs, first six kept, finish after the final matched block.
    places=[i in m for i in ALL]
    from itertools import groupby
    runs=[(k,len(list(g))) for k,g in groupby(places)]
    assert runs==[(True,6),(False,2),(True,2),(False,3),(True,4),(False,3),(True,2),(False,6)]
    base=(2,4,2)
    breaks=(2,3,3,6)
    for swap in (False,True):
        for free in ("same","reorder","all"):
            if free=="all":
                gaps=[(a,b-a,c-b,14-c) for a,b,c in combinations(range(1,15),3)]
            elif free=="reorder":
                gaps=sorted(set(permutations(breaks)))
            else:
                gaps=[breaks]
            lengths=sorted(set(permutations(base))) if swap else [base]
            seen=set()
            for rates,blanks in product(lengths,gaps):
                q=[]
                for r,z in zip((6,)+rates,blanks):
                    q.extend([True]*r+[False]*z)
                assert len(q)==28
                sel=tuple(i for i in ALL if q[i-1])
                assert sel not in seen
                seen.add(sel)
            assert m in seen
            yield ("permuted_runs_" if swap else "fixed_runs_")+free+"_gaps",Counter(map(grouped,seen))


def assess(m):
    for name,fixed,tail,first,exact in (
            ("uniform",0,0,None,None),("opening6",6,0,None,None),
            ("opening6_tail4",6,4,None,None),("opening6_tail4_8of10",6,4,8,None),
            ("opening10_tail4",6,4,8,tuple(i for i in m if i<=10))):
        h=with_grammar(14,fixed,tail,first,exact)
        if first is None:
            by_sum=Counter()
            for (t,_,_),n in h.items():
                by_sum[t]+=n
            assert by_sum==prefix_joint(fixed,tail)
        yield stats(name,h)
    for name,h in grouped_cases(m):
        yield stats(name,h)
    early=tuple(i for i in m if i<=20)
    assert len(early)==12
    for stop in (28,24):
        yield stats(f"first20_choose2_to_{stop}",Counter(grouped(early+p) for p in combinations(range(21,stop+1),2)))

def pair_switches(a,b):
    pairs=((11,12),(18,19),(23,24))
    for switches in product((0,1),repeat=3):
        v=b[:]
        for flag,(i,j) in zip(switches,pairs):
            if flag:
                v[i-1],v[j-1]=v[j-1],v[i-1]
        m=matches(a,v)
        yield [*switches,len(m),total(m),join(m)]
    # The same pair order control for places 21-24 when only these
    # four terms are allowed to move is recorded separately below.


def sensitivity(a,b):
    for i in range(28):
        # Flip status, the only way to change the sum at a single place.
        u=b[:]
        u[i]="*" if a[i]==b[i] else a[i]
        yield ["flip",i+1,"",*score(a,u)]
    for i,j in combinations(range(28),2):
        u=b[:]
        u[i],u[j]=u[j],u[i]
        yield ["exchange",i+1,j+1,*score(a,u)]
    for o in permutations(range(21,25)):
        u=b[:20]+[b[i-1] for i in o]+b[24:]
        yield ["positions21_24",join(o),"",*score(a,u)]


def check():
    assert all(weight(i)==v for i,v in enumerate(VALUES,1))
    assert sum(VALUES)==5995
    for m in (6,11,15):
        for n in (2,4,5):
            opts=ALL[:m]
            assert distribution(opts,n)==Counter(map(total,combinations(opts,n)))
    assert sum(distribution(ALL,14).values())==40116600
    pool=range(1,15)
    assert with_grammar(6,0,14)==Counter(map(grouped,combinations(pool,6)))


def run(base,out):
    out.mkdir(exist_ok=True,parents=True)
    raw=next(dict(lines)[192] for key,f,lines in inclusion.readings(base) if key=="BB00011")
    xs=parse(raw,"first")
    ys=parse(raw,"editorial")
    assert all(x==y for i,(u,v) in enumerate(zip(xs,ys)) for j,(x,y) in enumerate(zip(u,v))
               if (i,j) not in ((2,25),(4,25)))
    sub,a,b,obj,attached=xs
    assert score(a,b)==score(ys[1],ys[2])==(14,1000)
    assert score(sub,obj)==(7,31)
    m=matches(a,b)
    equal=matches(sub,obj)
    assert total(m)==sum(VALUES[i] for i,(x,y) in enumerate(zip(a,b)) if x==y)
    assert equal==tuple(i for i in m if i<=10 and i!=9)
    assert all(i<=22 for i in m)
    sets={"addressed":(a,b),"speaker":(sub,obj),"attached":(a,attached),
          "addressed_variant":(ys[1],ys[2]),"attached_variant":(ys[1],ys[4])}
    cases=list(slide(sets))
    print("At least one match with 1000",[(s,d,k,order,n) for s,d,k,order,n,value,p in cases if value==1000])
    sums=distribution(ALL,7)
    print("7-term subsets",sum(sums.values()),"sum 31",sums[31])
    print("7-term solutions",list(q for q in combinations(range(1,13),7) if total(q)==31))
    # An element at position 12 or beyond alone exceeds 31
    # once the cheapest six others are included.
    assert sums[31]==sum(total(q)==31 for q in combinations(range(1,13),7))
    save(out,"same-shifts.csv","role order shift alphabet equal value positions",cases)
    save(out,"same-sums.csv","slot your1 your2 same letter value running my1 my2 same_my",
         [[i,a[i-1],b[i-1],int(i in m),LETTERS[i-1],weight(i),total(t for t in m if t<=i),
           sub[i-1],obj[i-1],int(i in equal)] for i in ALL])
    rows=list(assess(m))
    save(out,"same-sets.csv","space subsets sums hit1000 fraction any_letter no_more_frequent seven with_seven with_seven_sum31",rows)
    save(out,"same-pairs.csv","swap11 swap18 swap23 equal total positions",list(pair_switches(a,b)))
    save(out,"same-edits.csv","change first second equal total",list(sensitivity(a,b)))
    print("Cases",len(rows),"Shift comparisons",len(cases))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path,nargs="?")
    p.add_argument("dest",type=Path,nargs="?")
    arg=p.parse_args()
    check()
    if arg.collection:
        run(arg.collection,arg.dest)
