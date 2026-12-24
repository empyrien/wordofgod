"""Separate voice from name order. See return-voices-plan.md.
python3 -B return_voices.py WORK_DIRECTORY NEW_DIRECTORY
"""
from collections import Counter,defaultdict
from itertools import permutations,groupby
from pathlib import Path
import sys
from twenty_find import stream,blocks,writed
from ending import inclusion
from evaluate_forms import put

VOICE=("هو","انا","انت")
MARK="لا اله الا".split()
LINK="ذي"
EXT=["انك","انت"]
OLD=inclusion.GROUPS["BB00005"]["main"]


def article(x):
    return x.startswith("ال") and len(x)>2


def parse_pronoun(w):
    for v in VOICE:
        if w==v:return v,""
        if w.startswith(v) and article(w[len(v):]):return v,w[len(v):]
    return "",""


def locate(w):
    return [i for i,s in enumerate(w)if s=="لا"and w[i+1:i+3]==MARK[1:]]


def adjacent(w,loc,expanded=False):
    # A physically merged pronoun and article use the same original coordinate.
    a=locate(w)
    for i,j in zip(a,a[1:]+[len(w)]):
        if i+3>=j:yield (i,loc[i],"","","",False);continue
        v,h=parse_pronoun(w[i+3])
        x=([h]if h else [])+w[i+4:j]
        if expanded and x[:2]==EXT:x=x[2:]
        first=x[0]if x else ""
        yield (i,loc[i],v,first,w[i+3],bool(h))


def cluster(s,cap=16):
    run=[]
    for row in s:
        if run and (row[0]-run[-1][0]>cap or not row[2]):
            yield run
            run=[]
        if row[2]:run.append(row)
    if run:yield run


def trios(entries):
    # First four article words within each group. The direct positions and the
    # first two positions are also given for short runs and intervening words.
    for u in cluster(entries):
        a=[list(k)for v,k in groupby(u,key=lambda z:z[2])]
        for i in range(len(a)-2):
            group=a[i:i+3]
            voices=[x[0][2]for x in group]
            if len(set(voices))!=3:continue
            words=[[t[3]for t in x]for x in group]
            arts=[[v for v in r if article(v)]for r in words]
            good=[len(k)for k in arts]
            enough=all(4*len(k)>=3*len(r)for k,r in zip(arts,group))
            sizes=[len(x)for x in group]
            def equal(a,n):
                return sum(len(set(k))==1 and article(k[0])for k in list(zip(*a))[:n])
            yield dict(first=group[0][0][1],last=group[-1][-1][1],voices=" ".join(voices),
                       sizes=" ".join(map(str,sizes)),articles=" ".join(map(str,good)),
                       min_run=min(sizes),qualified=int(enough),four=equal(arts,4),fixed=equal(words,4),
                       two=equal(arts,2),three_lists=" / ".join(" ".join(t[:4])for t in words))


def transfer(base,d):
    counts=defaultdict(Counter)
    seen=defaultdict(Counter)
    rows=[]
    for panel,pin,family,ps in stream(base):
        g="known" if family==OLD else panel
        a=counts[g];a["records"]+=1
        for w,loc in blocks(ps):
            fixed=list(adjacent(w,loc))
            a.update(dict(blocks=1,words=len(w),anchors=len(fixed),
                          merged=sum(z[-1]for z in fixed),recognized=sum(bool(z[2])for z in fixed)))
            if len(fixed)<3:continue
            for mode,data in (("strict",fixed),("expanded",list(adjacent(w,loc,True)))):
                for r in trios(data):
                    if r["min_run"]<2:continue
                    rows.append(dict(panel=g,mode=mode,pin=pin,family=family,**r))
                    for n in (2,4):
                        if r["min_run"]<n:continue
                        c=seen[g,mode,r["voices"],n];c["eligible"]+=1
                        if not r["qualified"]:continue
                        c["article"]+=1
                        c["pass4"]+=int(r["four"]>=2)
                        c["direct4"]+=int(r["fixed"]>=2)
                        c["pass2"]+=int(r["two"]>=1)
    fields="panel mode pin family first last voices sizes articles min_run qualified four fixed two three_lists".split()
    writed(d,"all-trios",fields,rows)
    put(d,"coverage",[dict(panel=g,**{f:c[f]for f in "records blocks words anchors merged recognized".split()}) for g,c in sorted(counts.items())])
    summary=[]
    for g in sorted(counts):
        for mode in ("strict","expanded"):
            for order in permutations(VOICE):
                s=" ".join(order)
                for n in (4,2):
                    c=seen[g,mode,s,n]
                    summary.append(dict(panel=g,mode=mode,voices=s,minimum=n,
                                        **{f:c[f]for f in "eligible article pass4 direct4 pass2".split()}))
    put(d,"counts",summary)


def raw_series(ps):
    for number,raw in ps:
        if not 1091<=number<=1098:continue
        [(w,loc)]=list(blocks([(number,raw)]))
        if number<=1092:
            hits=[j for j in range(len(w))if w[j:j+2]==["بالله","الله"]]
            prefix=[]
        else:
            hits=locate(w)
            prefix=w[:hits[0]]
        for k,(i,j) in enumerate(zip(hits,hits[1:]+[len(w)]),1):
            v=h=""
            pron=""
            if number<=1092:
                body=w[i+2:j]
            else:
                pron=w[i+3]
                v,h=parse_pronoun(pron)
                body=([h] if h else [])+w[i+4:j]
            yield number,k,loc[i],prefix,pron,v,h,body


def compare(a,b):
    n=len(a)
    padded=(b+[""]*n)[:n]
    return [sum(bool(x)and x==padded[(i+s)%n] for i,x in enumerate(a))for s in range(n)]


def local(base,d):
    ps=next(ps for pin,f,ps in inclusion.readings(base/"collection")if pin=="BB00005")
    data=list(raw_series(ps))
    rows=[];summary=[];shifted=[]
    for mode in ("strict","expanded"):
        series=defaultdict(list)
        for j,k,z,prefix,raw,v,h,body in data:
            cut=mode=="expanded"and body[:2]==EXT
            x=body[2:]if cut else body
            singular=j%2==1
            width=2 if singular else 3
            ok=len(x)>=width and (singular or x[1]==LINK)
            head=x[0] if x else ""
            term=x[width-1] if ok else ""
            y=dict(mode=mode,paragraph=j,item=k,coord=z,intro=" ".join(prefix) if k==1 else "",written=raw,
                   pronoun=v,attached=int(bool(h)),removed=" ".join(EXT) if cut else "",head=head,
                   nextword=x[1] if len(x)>1 else "",ending=term,residual=" ".join(x[width:]),
                   exposed=0)
            if j==1098:
                y["exposed"]=int(int(z.split(".")[1])+7 in (23,119,131))
            rows.append(y)
            series[j].append(y)
        assert len(series[1092])==20
        assert sum(r["exposed"]for r in series[1098])==3
        for j,a in sorted(series.items()):
            if j<=1092:continue
            target=[1093 if j%2 else 1092]
            if j%2==1:target+=[1091]
            else:target+=[1094]
            for source in target:
                if j==source:continue
                b=series[source]
                singular=j%2==1
                def part(r):
                    if not r["ending"]:return ""
                    return r["head"]+" "+r["ending"] if singular else r["ending"]
                ref=[part(t)for t in b]
                trial=[part(t)for t in a]
                hits=compare(ref,trial)
                n=len(ref)
                excluded=[i for i,t in enumerate(a[:n])if t["exposed"]]
                unex=sum(bool(x)and x==y and i not in excluded for i,(x,y)in enumerate(zip(ref,trial)))
                summary.append(dict(mode=mode,source=source,destination=j,expected=n,available=len(a),
                                   exact=hits[0],best_other=max(hits[1:]),clean_n=n-len(excluded),clean=unex,
                                   voice=VOICE[(j-1093)//2],correct=sum(t["pronoun"]==VOICE[(j-1093)//2]for t in a),
                                   attached=sum(t["attached"]for t in a),extra=len(a)-n))
                shifted.extend(dict(mode=mode,source=source,destination=j,shift=i,hits=z)for i,z in enumerate(hits))
    put(d,"calls",rows);put(d,"base",summary);put(d,"rotations",shifted)


def main(base,d):
    d.mkdir()
    local(base,d)
    transfer(base,d)


if __name__=="__main__":
    assert parse_pronoun("هوالقدم")==("هو","القدم")
    assert parse_pronoun("انتبه")==("","")
    assert parse_pronoun("انا")==("انا","")
    main(*map(Path,sys.argv[1:]))
