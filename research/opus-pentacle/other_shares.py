"""Other-shares-plan.md. python3 -B other_shares.py WORK_DIRECTORY NEW_DIR [LOCAL_EXCERPTS]
Do not publish full original passages. Reader spellings used unaltered.
"""
from bisect import bisect_left
from collections import Counter,defaultdict
from pathlib import Path
from itertools import product,groupby
from fractions import Fraction as F
from tempfile import TemporaryDirectory
import sys
import delivery_pages
from reader_check import load
from ending import normalize
from twenty_find import stream,blocks,writed
from ten_rows import DICTIONARY,V,emit,digits
from math import prod
KEYS={p+n for p,n in product(("","و","ف","ب","ل","وب","فب","ول","فل"),("عدد","عدل"))}
TAKE=("اخذ","تاخذ","خذ","اعط")
GO=("بلغ","رسل")
SELF={"لنفسك","لك","لنفسه"}
SAME={"مثل","ومثل","فمثل"}
HDR={"الباب","الثاني","الثالث","الرابع"}
DEF={w for w,(a,article)in DICTIONARY.items()if article}
def within(arr,x,y):
    return arr[bisect_left(arr,x):bisect_left(arr,y)]


def persons(w):
    for i,u in enumerate(w):
        if u not in DEF:continue
        left=next((k for k in range(i-1,max(i-5,-1),-1)if any(s in w[k]for s in TAKE)),None)
        right=next((k for k in range(i+1,min(i+4,len(w)))if w[k]in SELF),None)
        if left is not None and right is not None:
            yield i,left,right


def content(z):
    return z.removeprefix("ال")


def leaps(w,loc,base,roll,excerpts):
    pos=[i for i,t in enumerate(w)if t in KEYS]
    marks=[i for i,t in enumerate(w[:-1])if (t=="الباب"or (t in HDR and w[i+1]=="في"))]
    stops=sorted(set(marks+pos))
    exact=[i for i,t in enumerate(w[:-1])if t=="مثل"and w[i+1]=="ذلك"]
    either=[i for i,t in enumerate(w[:-1])if t in SAME and w[i+1]=="ذلك"]
    persian=[i for i,t in enumerate(w[:-1])if t in SAME and w[i+1]=="ان"]
    people=list(persons(w))
    for which,t in (("that",either),("an",persian)):
        roll[which]+=len(t)
        for a,i in enumerate(t):
            roll[which+"_pairs"]+=bisect_left(t,i+159)-a-1
    for i,a,b in people:
        yield "persons",dict(**base,site=loc[i],form=" ".join(w[a:b+1]),
                             instances=len(within(either,b+1,i+80)))
        if excerpts is not None:
            excerpts.append(dict(**base,site=loc[i],tag="person",excerpt=" ".join(w[max(0,i-15):i+26])))
    pairs={a for a,b,r in digits(w)}
    for i in pos:
        if i+1>=len(w)or w[i+1]not in DICTIONARY:continue
        x=w[i+1]
        v,article=DICTIONARY[x]
        y=w[i+2]if i+2<len(w)else ""
        extra=within(stops,i+2,i+82)
        stop=extra[0]if extra else min(i+82,len(w))
        f=next((p for p,a,b in people if a>i+1 and b<stop),None)
        each=V[DICTIONARY[w[f]][0]]if f is not None else 0
        known=within(exact,f+1,stop-1)if f is not None else []
        prior=within(either,max(0,i-160),i-1)
        later=within(either,i+2,min(i+161,len(w)-1))
        fa=within(persian,max(0,i-160),i-1)+within(persian,i+2,min(i+161,len(w)-1))
        possible=bool(len(later)+len(prior)>=2 or len(fa)>=2)
        tail=[]
        if known:
            for t in range(known[-1]+2,stop):
                if any(r in w[t]for r in GO)and "الي"in w[t+1:min(t+6,stop-1)]:
                    tail.append(t)
        n=len(known);good=int(n>=2)
        k=1+n
        trial=dict(**base,site=loc[i],count=w[i],word=x,letter=v,amount=V[v],article=article,
                   other=int(i in pairs),nextword=y,initial=content(y)[:1],
                   after=stop-i-2,share=w[f]if f is not None else "",value=each,repeat=n,
                   earlier=len(prior),later=len(later),persian=len(fa),wide=int(possible),eligible=good,
                   product=k*each if good else "",fits=int(V[v]==k*each)if good else "",
                   extra=int(bool(tail)),alternative=each*(k+1)if tail and good else "",
                   alternative_fits=int(V[v]==each*(k+1))if tail and good else "",
                   matches=" ".join(loc[t]for t in known))
        yield "signs",trial
        if excerpts is not None and (possible or good or f is not None):
            excerpts.append(dict(**base,site=loc[i],tag="cue",excerpt=" ".join(w[max(0,i-160):i+162])))


def rotations(group):
    return [sum(a==b for a,(_,b)in zip([q[0]for q in group],group[i:]+group[:i]))for i in range(len(group))]


def exact(test):
    """Uniform common rotation phase, and independent rotations within consecutive groups of five."""
    scores=[rotations(g)for g in test]
    now=sum(s[0]for s in scores)
    breaks=sorted({F(i,len(s))for s in scores for i in range(len(s)+1)})
    total=F(0);mean=F(0)
    for a,b in zip(breaks,breaks[1:]):
        x=sum(s[int(a*len(s))]for s in scores)
        total+=(b-a)*(x>=now)
        mean+=(b-a)*x
    local=Counter({0:1})
    for t in test:
        for j in range(0,len(t),5):
            z=Counter(rotations(t[j:j+5]))
            q=Counter()
            for x,k in local.items():
                for y,m in z.items():q[x+y]+=k*m
            local=q
    n=sum(local.values())
    return dict(works=len(test),observations=sum(map(len,test)),actual=now,common_mean=round(float(mean),6),
                common_p=round(float(total),8) if test else "",
                local_mean=round(sum(i*m for i,m in local.items())/n,6),
                local_p=round(sum(m for i,m in local.items()if i>=now)/n,8) if test else "")


def collate(rows):
    for panel,select,strip,distinct in product(("BB","BH","AB","prayers","Q"),("single","all"),(True,False),(True,False)):
        x=defaultdict(list);seen=set();same=0;exactcopy={}
        for z in rows:
            if z["panel"]!=panel or select=="single"and z["other"]:continue
            b=content(z["nextword"])if strip else z["nextword"]
            if len(b)<3:continue
            key=(z["pin"],z["count"],z["word"],z["nextword"])
            if distinct and key in seen:continue
            seen.add(key)
            copy=int(b==content(z["word"])if strip else b==z["word"])
            x[z["pin"]].append((z["letter"],b[0],copy))
        groups=[[(a,b)for a,b,t in g] for g in x.values()if len(g)>1]
        yield dict(panel=panel,cues=select,remove_article=int(strip),dedup=int(distinct),
                   available=sum(map(len,x.values())),repeated=sum(t for g in x.values()for a,b,t in g),
                   repeated_in_test=sum(t for g in x.values()if len(g)>1 for a,b,t in g),
                   **exact(groups))


def test():
    q=exact([[("X","X"),("Y","Y")],[("b","b"),("a","a")]])
    assert q["actual"]==4 and q["common_p"]==.5 and q["local_p"]==.25
    for n,goal in ((4,30),(3,24)):
        w=("عدد لام لطيف فلتاخذن الواو لنفسك "+"مثل ذلك "*n+"فلتبلغن شيء عز منيع الي شجرة الابهي").split()
        r=[q for t,q in leaps(w,[str(j)for j in range(len(w))],{},Counter(),None) if t=="signs"]
        assert len(r)==1 and r[0]["product"]==goal and r[0]["extra"]==1


def pages():
    with TemporaryDirectory()as src:p=load(Path(src),"delivery",delivery_pages)
    for i,source in [(1,"INBA"),(4,"H-Net")]:
        for tag,z,_,_ in p[i]:
            w=normalize(z).split()
            for kind,r in leaps(w,list(map(str,range(1,len(w)+1))),dict(panel=source,pin=tag,family="BB00003",section=i),Counter(),None):
                if kind=="signs":yield r


def main(root,d,local=None):
    test()
    d.mkdir()
    c=defaultdict(Counter);rows=defaultdict(list);snips=[]if local else None
    for p,pin,f,ps in stream(root):
        den=c[p];den["records"]+=1
        for sec,(w,l)in enumerate(blocks(ps),1):
            den["words"]+=len(w)
            for k,r in leaps(w,l,dict(panel=p,pin=pin,family=f,section=sec),den,snips):
                rows[k].append(r)
                den[k]+=1
                if k=="signs":
                    den["wide"]+=r["wide"];den["tests"]+=r["eligible"]
    fields="records words signs persons that that_pairs an an_pairs wide tests".split()
    emit(d,"extent",[dict(panel=p,**{s:m[s] for s in fields})for p,m in c.items()])
    for s,g in rows.items():emit(d,s,g)
    emit(d,"initials",list(collate(rows["signs"])))
    emit(d,"witness",list(pages()))
    if local:
        local.mkdir()
        emit(local,"all",snips)
    for p,k in c.items():print(p,[k[r]for r in fields[-2:]],k["persons"])


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
