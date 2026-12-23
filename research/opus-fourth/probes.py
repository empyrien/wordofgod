"""Independent exercises before opening the collection. No public text is read.
python3 -B research/opus-fourth/probes.py
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, fsum, sqrt, log, isclose
from fractions import Fraction
from types import SimpleNamespace

import wording as w
import shuffle as sh
import study as s


def all_ties(size):
    buckets=defaultdict(list)
    for a,b in product(range(size+1),repeat=2):
        buckets[(2*a+1)*(2*b+1)].append((a,b))
    return [(a,b,c,d) for xs in buckets.values() for (a,d),(b,c) in product(xs,repeat=2)]


def ties():
    t=all_ties(100)
    d=[n for n in t if w.lean(n)!=(0,0.0,0.0,-1)]
    assert len(t)==31561 and not d
    print("ties",len(t),"mistaken directions",len(d),"example",d[:1])
    # A difference much smaller than a millionth is still nonzero.
    for n in [(1,4,11,6),(1,1,3,14),(10000,10001,10001,10002),(14700,14701,14699,14700)]:
        a,b,c,d=n
        sign=(2*a+1)*(2*d+1)-(2*b+1)*(2*c+1)
        x=w.lean(n)
        y=w.lean((c,d,a,b))
        z=w.lean((b,a,d,c))
        assert y==z and x[0]==-y[0] and x[1]==y[1]
        assert (x[0]>0)-(x[0]<0)==(sign>0)-(sign<0) and x[3]>=0
    for counts in product(range(13), repeat=4):
        a,b,c,d=[v+.5 for v in counts]
        val=log(a*d/(b*c))
        z=abs(val)/sqrt(1/a+1/b+1/c+1/d)
        side,mag,signed,level=w.lean(counts)
        assert isclose(signed,val,abs_tol=1e-12) and isclose(mag,z,abs_tol=1e-12)
        assert side==(val>0)-(val<0) and level==(-1 if not val else min(2,int(z)))
    print("All 28,561 small cases agree with direct ratio and level.")


def edges():
    # Sufficient text to cut the four nouns independently of their pairing.
    for between in ("", ".", "…", ". . .", "[...]", "انتهى", "الخ", "---", "•••", "[؟]"):
        raw="في العلم و العقل ثم "+between+" في الكلام و النظر ثم"
        data=[("BH00000","owner","BH","Ara",[raw])]
        for j in range(1,7):
            data.append((f"BH{j:05}","vocab"+str(j),"BH","Ara",
                         ["العلم في العقل ثم الكلام في النظر","علم عقل كلام نظر"]))
        st=s.Study(data)
        lengths=[len(group) for group in w.neighbours(st.text)]
        assert sum(lengths)==2 and (max(lengths)>1)==(between in ("",".")),(between,lengths)
        if not between:
            baseline=[st.text.address(i.pos) for i in st.text.pairs]
        if between not in ("انتهى", "الخ"):
            assert baseline==[st.text.address(i.pos) for i in st.text.pairs],(between,baseline,[st.text.address(i.pos) for i in st.text.pairs])
    print("Independent gaps and full stops passed.")
    vocab={"ليل":5,"نهار":5}
    c=w.Cutter(vocab)
    print("article",c.cut("لليل",False),c.cut("للنهار",False))
    for words in ("لليل والنهار","للنهار والليل","لليل و النهار","للنهار و الليل"):
        t=w.Text(c,w.Names(),w.Names(""),w.Names())
        line=t.line([t.toks[v] for v in w.tokens("قل "+words+" ثم")])
        assert not list(t.pairs_in(line))
    print("Both article positions are withheld.")


def exact_shuffles():
    """Small complete null. Two labels occur together twice. One place is in three edges."""
    kinds="aaabbbbccc"
    values=[0,1,0,0,1,1,0,1,1,0]
    groups=[[k for k,t in enumerate(kinds) if t==v] for v in sorted(set(kinds))]
    edges=[(0,3,1),(0,5,0),(0,7,0),(4,7,1),(1,8,0),(9,6,0)]
    places=[SimpleNamespace(type=t,author="BH",language="Ara",tag=0,form=b"",order=n) for t,n in zip(kinds,values)]
    universe=[list(combinations(g,sum(values[i] for i in g))) for g in groups]
    choices=list(product(*universe))
    assert len(choices)==comb(3,1)*comb(4,2)*comb(3,2)==54
    shuf=sh.Shuffles(places,set(range(len(places))),set(kinds),str,rounds=len(choices))
    orderings=[[int(any(i in item for item in opt)) for i in range(len(places))] for opt in choices]
    for group in groups:
        n=sum(values[i] for i in group)
        assert all(x==n for x in sh.tally([shuf.rows[k] for k in group],len(choices)))
    expected=[sum(row[i]^row[j]==bit for i,j,bit in edges) for row in orderings]
    for i in range(len(places)):
        shuf.rows[i]=int("".join(str(row[i]) for row in orderings),2)
    assert shuf.totals(edges)==expected
    assert abs(fsum(shuf.hope(e) for e in edges)-fsum(expected)/len(expected))<1e-12
    for n in range(len(edges)+1):
        for level in [0.01,0.05,0.10,0.25,0.50]:
            k=sh.least(expected,level)
            assert ((k is not None and n>=k)==(sh.upper(n,expected)<=level))
    # Compare the mean at two near positions with the mean in their own
    # sets of one and three controls. Enumerate the same 54 choices directly.
    def difference(flags):
        return (flags[0]-flags[1]+flags[2]-sum(flags[3:])/Fraction(3))/2
    flags=[[int(row[i]^row[j]==bit) for i,j,bit in edges] for row in orderings]
    dist=[difference(k) for k in flags]
    measured=sh.even_handed(shuf,edges,{0:[1],2:[3,4,5]})
    assert measured.totals==sorted(6*k for k in dist)
    for answer,delta in zip(flags,dist):
        direct=(1+sum(v>=delta for v in dist))/(len(dist)+1)
        assert measured.p(answer)==direct
        gains=measured.told(answer)["gains"]
        assert abs(gains["neighbours"]-gains["distant pairs"]-float(delta-sum(dist)/len(dist)))<1e-12
    print("All 54 weighted contrasts agree.")
    print("exact cases",len(choices),"tally",dict(sorted(Counter(expected).items())))


if __name__=="__main__":
    ties()
    edges()
    exact_shuffles()
