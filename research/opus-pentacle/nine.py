"""Search after the pair in BH00666.13. See nine-plan.md and six-plan.md.

Pass the source folder with collection/ and prayers/, and a destination.
Without arguments the program checks its handling of short made-up examples.
"""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
import re

from annual import compact
from fard import corpus, parts, save, tokenize
from gold import example, loc
from second_year import candidates, expression
from switch import hits

NAME=re.compile(r"هني[ئءي]ا?لجناب(?:ك|كم)")
REPEAT=re.compile(r"(?:تسعه?(?:ال)?تسعه?|نه(?:ال)?تسعه?|نه(?:و)?نه)")
# Simple neighboring number fragments (including exact digits) demand
# inspection of a possibly larger expression. Do not discard those rows.
CUES=re.compile(r"(?:[وفبل])?(?:ال)?(?:الف|هزار|ما[يئ]?ه|مائه|عشرين|خمسه?|ستين|مليون|نصف|سنه)")


def pairwise(a):
    z=list(hits(a))
    for h,(n,s,i,j,b) in enumerate(z):
        for m,t,f,g,c in z[h+1:]:
            if f-j>5:
                break
            if f<=j:
                continue
            if n==m:
                label="same" if s==t else "cross"
            elif s!=t and f==j+1:
                label="unequal"
            else:
                continue
            yield label,n,m,s,t,i,j,f,g,int(b and c)


@lru_cache(250000)
def quantity(w):
    return w.isdigit() or bool(CUES.fullmatch(w)) or any(expression(n).fullmatch(w.replace("ة","ه"))
                                                          for n in [*range(1,20),*range(20,100,10),100])


def look(a,g,n,m):
    stop=min(g+6,len(a))
    after=a[g+1:stop]
    if not after:
        return [],""
    needs={n*m:"product"}
    needs[n+m]="both" if n+m==n*m else "sum"
    out=[]
    for lo,hi,v,label,lead,tail in candidates(after,sorted(needs)):
        i,j=g+lo+1,g+hi+1
        signs=[]
        if label=="partial":
            signs.append("partial")
        if i>g+1 and quantity(a[i-1][2]):
            signs.append("previous")
        if j+1<len(a) and quantity(a[j+1][2]):
            signs.append("next")
        if (j+2<len(a) and a[j+1][2]=="و" and quantity(a[j+2][2])):
            signs.append("and-next")
        out.append([needs[v],v,loc(a,i),loc(a,j),label,lead,tail," ".join(signs)])
    return out,example(a,g+1,stop-1,0)


def flags(a):
    for category,pattern in (("address",NAME),("repeat",REPEAT)):
        for m,i,j,l,r in compact(a,pattern):
            # Record also true word shapes since a one-letter prefix
            # check confuses many unrelated words in Persian.
            yield [category,loc(a,i),loc(a,j),m[0],l,r,example(a,i,j,0),example(a,i,j,9)]


def exercise():
    def stream(t):
        return list(tokenize([(13,t)],digits=True))
    a=stream("نه تسع ٨١ هنیئا لجنابک")
    assert len(list(pairwise(a)))==1 and list(pairwise(a))[0][:3]==("cross",9,9)
    assert {x[0] for x in flags(a)}=={"address","repeat"}
    assert look(a,1,9,9)[0][0][:2]==["product",81]
    assert look(stream("نه تسع ثمان و ثمانون"),1,9,9)[0]==[]
    assert look(stream("نه تسع هشتاد و یک"),1,9,9)[0][0][:2]==["product",81]
    assert not look(stream("نه تسع 181"),1,9,9)[0]
    assert not look(stream("نه تسع قال هذا له و له 81"),1,9,9)[0]
    assert look(stream("دو اثنان 4"),1,2,2)[0][0][0]=="both"
    assert look(stream("نه تسع 18"),1,9,9)[0][0][0]=="sum"
    assert list(pairwise(stream("پنج تسع 45")))[0][0]=="unequal"
    assert list(pairwise(stream("تسع تسع 81")))[0][0]=="same"


def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    checks,picks,expressions,total=[],[],[],Counter()
    for pin,fam,raw in corpus(root):
        for a in parts(tokenize(raw,digits=True),False):
            expressions.extend([pin,fam,*r] for r in flags(a))
            for label,n,m,s,t,i,j,f,g,strict in pairwise(a):
                core=[pin,fam,label,loc(a,i),loc(a,j),loc(a,f),loc(a,g),n,m,s,t,strict,f-j]
                extras,following=look(a,g,n,m)
                matches={q[0] for q in extras if q[4]!="partial"}
                multi=int(bool(matches & {"product","both"}))
                add=int(bool(matches & {"sum","both"}))
                total[pin[:2],label,"first" if f-j==1 else "near",strict,multi,add]+=1
                checks.append([*core,example(a,i,g,0),n*m,n+m,following,multi,add])
                picks.extend([*core,*r,example(a,i,min(g+5,len(a)-1),4)] for r in extras)
    columns="work family type first last after end left right lang1 lang2 strict distance "
    save(out,"nine-pairs.csv",columns+"words product sum following possible_product possible_sum",checks)
    save(out,"nine-values.csv",columns+"operation result qstart qend status prefix suffix flags context",picks)
    save(out,"nine-clues.csv","work family clue start end match before after original context",expressions)
    save(out,"nine-counts.csv","source type group strict product sum total",[[*k,v] for k,v in sorted(total.items())])
    assert sum(q[2]=="cross" for q in checks)==82
    assert sum(q[0]=="BH00666" and q[3]=="13.16" and q[-2]==1 for q in checks)==1


if __name__=="__main__":
    exercise()
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path,nargs="?")
    cli.add_argument("out",type=Path,nargs="?")
    args=cli.parse_args()
    if args.root:
        if not args.out:
            cli.error("supply output directory")
        run(args.root,args.out)
