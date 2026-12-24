"""Audit the measured-clause conjecture of ten-rows-plan.md.
python3 -B ten_rows.py WORK_DIRECTORY NEW_DIR
No additions to the inventory text. Independent counts for a reading supported
by the photograph are in variants.csv only. See ten-rows.md for decisions.
"""
from collections import Counter,defaultdict
from itertools import groupby
from pathlib import Path
import csv,sys
from twenty_find import stream,blocks,writed
from next_blessings import MARK,MONTH,line
from written_score import SUBJECTS
from ending import attach,normalize

ARABIC="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
V=dict(zip(ARABIC,list(range(1,10))+list(range(10,100,10))+list(range(100,1000,100))+[1000]))
VOC="الف باء جيم دال هاء واو زاء حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
assert V["ق"]==100 and V["ن"]==50 and len(V)==len(VOC)==28
DICTIONARY={}
for a,b in zip(VOC,ARABIC):
    forms=[a]
    if a.endswith("ء"):forms.extend([a[:-1],a[:-1]+"ئ"])
    if b=="ز":forms+=["زاي","زي"]
    for word in forms:
        for article in ("","ال"):
            DICTIONARY[article+word]=(b,int(bool(article)))
# Flag an intentionally broad set of possible homographs (e.g. عين or الف).
AMBIG=set("الف با تا ثا را يا ها حا ذا فا زا طا ظا خا واو دال ذال نون عين غين سين صاد شين كاف لام ياء ماء ميم هاء".split())
NAME_START={"عدد","وعدد","فعدد","بعدد","وبعدد","فبعدد","لعدد","ولعدد","فلعدد"}
MIDDLE={"و","ف"}
def digits(w):
    for i,s in enumerate(w):
        if s not in NAME_START or i+2>=len(w):continue
        a=w[i+1]
        if a not in DICTIONARY:continue
        if w[i+2]=="و" and i+3<len(w):
            b=w[i+3];k=i+4
        elif w[i+2].startswith("و"):
            b=w[i+2][1:];k=i+3
        else:continue
        if b not in DICTIONARY:continue
        x,r=DICTIONARY[a];y,t=DICTIONARY[b]
        narrow=int(r==t==1 or all(u.removeprefix("ال")not in AMBIG for u in (a,b)))
        yield i,k,dict(phrase=" ".join(w[i:k]),signs=x+y,value=V[x]+V[y],literal=int(s=="عدد"),
                       both_articles=int(r==t==1),flag=narrow)


def allowance(w,i,q,drift):
    if w[i+2:i+7]==q:return 0
    if drift:
        v=w[i+2:i+6]
        if any(v==q[:j]+q[j+1:]for j in range(5)):return 1
    return -1


def chains(w,m,drift):
    # Enumerate all possible first rows. Learn the five fixed words from
    # a complete member among the first two, not the held-out ending.
    seen=set();groups=[]
    for k,a in enumerate(m[:-3]):
        start=m[k:k+2]if drift else [a]
        for first in start:
            proto=w[first+2:first+7]
            if len(proto)!=5:continue
            d=allowance(w,a,proto,drift)
            if d<0:continue
            stop=m[k+1]-int(w[m[k+1]-1]=="و")
            if not 7<=stop-a<=35:continue
            last=w[stop-1]
            expected=stop-a+d
            if expected>35:continue
            group=[];exception=0
            for j in range(k,len(m)):
                u=m[j]
                d=allowance(w,u,proto,drift)
                if d<0 or exception+d>int(drift):break
                expected_end=u+expected-d
                if j+1<len(m):
                    v=m[j+1]-int(w[m[j+1]-1]=="و")
                else:v=len(w)+1
                offsets=(0,-1,1) if drift or j==len(m)-1 or v!=expected_end else (0,)
                ends=[expected_end+dx for dx in offsets
                      if 7<=expected_end+dx-u<=35 and expected_end+dx<=min(v,len(w))
                      and w[expected_end+dx-1]==last]
                if not ends:break
                e=v if v in ends and (drift or v==expected_end) else ends[0]
                group.append((u,e))
                exception+=d
                if e!=v or (e!=expected_end and not drift):break
            if len(group)<4 or len({w[i+1] for i,j in group})<2:continue
            if tuple(group) in seen:continue
            seen.add(tuple(group))
            groups.append(group)
    # Only maximal complete runs. Two different overlapping runs with the
    # same size are both visible. Do not trim a run to fit 500 words.
    for g in groups:
        if not any(a[0][0]<=g[0][0] and a[-1][1]>=g[-1][1] and len(a)>len(g)for a in groups):
            yield g


def sizes(w,g):
    run=[w[a:b]for a,b in g]
    span=w[g[0][0]:g[-1][1]]
    L=[len(z)for z in run]
    return dict(rows=len(g),body=sum(L),span=len(span),joined=sum(len(attach(x))for x in run),
                full_joined=len(attach(span)),lengths=" ".join(map(str,L)))


def describe(w,l,g):
    a,b=g[0][0],g[-1][1]
    subjects=[w[i+1]for i,j in g]
    shared=0
    while shared<min(len(g),19)and subjects[shared]==MONTH[shared]:shared+=1
    return dict(first=l[a],last=l[b-1],**sizes(w,g),names=" ".join(subjects),
                consecutive=shared,begins=" ".join(w[a+2:a+7]),ends=w[b-1])


def alternatives(d):
    d0=Path("written-checks")
    inspections=list(csv.DictReader((d0/"checks.csv").open()))
    q=next(x for x in inspections if x["target"]=="all ten")
    assert q["proposed"]=="4" and q["clear"]=="0"
    terms=[]
    for basis in ("inventory","proposed"):
        for join in (False,True):
            for split in ("as printed","split relative pronoun"):
                for connectors in ("inside","all"):
                    w=[]
                    for j,n in enumerate(SUBJECTS):
                        a=line(n)
                        if j==1 and basis=="inventory":a.remove("الله")
                        if split!="as printed":
                            t=a.index("الذينهم")
                            a[t:t+1]=["الذين","هم"]
                        if connectors=="all"and j:w.append("و")
                        w.extend(a)
                    x=list(attach(w))if join else w
                    terms.append(dict(text=basis,conjunctions=connectors,attach=int(join),relative=split,
                                      count=len(x),equals150=int(len(x)==150),letters=len("".join(x))))
    emit(d,"variants",terms)


def emit(d,s,rows):
    writed(d,s,list(rows[0]),rows)


def tests():
    def create(drop=None):
        w=[]
        for j,n in enumerate(SUBJECTS):
            words=line(n)
            if j==drop:words.remove("الله")
            if j:w.append("و")
            w.extend(words)
        return w+"فلتتلون حين ما تقنت".split()
    for drop in (None,1):
        w=create(drop)
        m=[i for i,x in enumerate(w) if x in MARK]
        for drift in (False,True):
            g,=list(chains(w,m,drift))
            r=sizes(w,g)
            assert r["rows"]==(8 if drop and not drift else 10)
            if drift:
                assert r["body"]==150-int(bool(drop))
                assert r["joined"]==130-int(bool(drop))
    assert [x[-1]["value"]for x in digits("عدد القاف و النون و عدد الراء والباء".split())]==[150,202]


def main(root,d):
    tests()
    d.mkdir()
    stat=defaultdict(Counter)
    pointers=[];found=[];trials=[]
    for panel,pin,f,paras in stream(root):
        c=stat[panel]
        c["records"]+=1
        for sec,(w,l)in enumerate(blocks(paras),1):
            ix=dict(panel=panel,pin=pin,family=f,section=sec)
            c["words"]+=len(w)
            pairs=list(digits(w))
            m=[i for i,z in enumerate(w)if z in MARK]
            c["markers"]+=len(m)
            runs=[]
            if len(m)>=4:
                for drift in (False,True):
                    case="short_ok" if drift else "strict"
                    for g in chains(w,m,drift):
                        data=dict(**ix,case=case,**describe(w,l,g))
                        runs.append((g[0][0],g[-1][1],data))
                        c[case]+=1
                        found.append(data)
            for i,j,y in pairs:
                info=dict(**ix,site=l[i],**y)
                c["pairs"]+=1;c["two_definite"]+=y["both_articles"];c["screened"]+=y["flag"]
                h=0;b=0
                for a,e,r in runs:
                    if not j<=a<j+500:continue
                    b+=1
                    if e>j+500:continue
                    h+=1
                    trials.append(dict(**r,site=l[i],**y,window=e-j,gap=a-j,match=int(r["body"]==y["value"]),
                                       match_attached=int(r["joined"]==y["value"])))
                pointers.append(dict(**info,available=min(500,len(w)-j),
                         after=" ".join(w[j:j+4]),starts=b,complete=h))
    for key,t in [("counts",[(k,stat[k])for k in stat])]:
        writed(d,key,"panel records words markers pairs two_definite screened strict short_ok".split(),
             [dict(panel=p,**{k:z[k]for k in "records words markers pairs two_definite screened strict short_ok".split()})for p,z in t])
    for key,t in [("directions",pointers),("runs",found),("trials",trials)]:emit(d,key,t)
    target=next(x for x in trials if x["case"]=="short_ok"and x["first"]=="4994.68" and x["pin"]=="BB00003")
    assert target["body"]==149 and target["names"]==" ".join(SUBJECTS)
    alternatives(d)
    print(len(pointers),"two-letter cues",len(found),"runs",len(trials),"comparisons")


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
