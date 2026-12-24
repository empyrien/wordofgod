"""Exact incidence counts for the observed ending and broader alternatives.

Position i is bit (i-1). Shifting a set down by (jump-1) tests every
permissible paragraph offset at once. Validate against explicit offsets.
"""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import groupby
from random import Random
import sys
from positions import HERE,load,save,h
from reverse import string,listnums
from prepare import inv,GROUPS
from clause_cards import P,pools
from six import gallery,online

ORDERS=pools()[0]
FOCUS=ORDERS.index(P)+1
FLAGS=("nah","slots","ending")
FUTURE=(197,201,261,262,292,293)


def bits(x):
    while x:
        b=x&-x
        yield b.bit_length()-1
        x-=b


def triples(mask,p):
    one=two=three=0
    for j in p:
        at=mask>>(j-1)
        three|=two&at
        two|=one&at
        one|=at
    return three


def patterns(words):
    w=[inv.normalize(t)for t in words]
    nah=0
    other=defaultdict(list)
    for i,t in enumerate(w):
        if t.endswith("ناه"):nah|=1<<i
        if len(t)>=5:other[t[-3:]].append(i)
    any_suffix=[sum(1<<i for i in ix)for ix in other.values()if len(ix)>=3]
    return nah,any_suffix


def count(p,n,nah,any_suffix):
    full=(1<<(n-p[-1]+1))-1
    t=triples(nah,p)
    fixed=(nah>>(p[0]-1))&(nah>>(p[1]-1))&(nah>>(p[4]-1))
    u=0
    for mask in any_suffix:u|=triples(mask,p)
    assert not fixed&~t
    return (t&full,fixed&full,u&full)


def simple(ws):
    assert len(ws)==6
    w=[inv.normalize(t)for t in ws]
    q=[t.endswith("ناه")for t in w]
    c=Counter(t[-3:]for t in w if len(t)>=5)
    return (sum(q)>=3,q[0]and q[1]and q[4],max(c.values(),default=0)>=3)


def checks():
    rnd=Random(99323)
    for n in (97,98,99,120,167,300):
        w=[rnd.choice(["ا","و","ناديناه","ذكرناه","ناه","مثال","اختيار","مقدار","المختار","الآمان","جعلته","السلطان"])for i in range(n)]
        pat=patterns(w)
        for p in ORDERS:
            bm=count(p,n,*pat)
            for offset in range(n-96):
                assert simple([w[j-1+offset]for j in p])==tuple(bool(b&(1<<offset))for b in bm)
    print("Direct checks pass",flush=True)


def labels(pin):
    cap=pin[:2]
    yield cap+"_inventory"
    if pin==GROUPS[pin]["main"]:
        yield cap+"_main"
        if pin[:2]=="BH"and pin!="BH00031":yield "BH_others"
    if pin[:2]=="BH"and GROUPS[pin]["main"]!="BH00031":yield "BH_inventory_others"


def audit(root,folder,dst):
    dst.mkdir()
    checks()
    bands=gallery()
    targets={t["target"]for t in bands.values()}
    corpus={};result=[];allpaths=[]
    joined=defaultdict(Counter);ids=defaultdict(set);families=defaultdict(set)
    def assess(sites,pin,key,fam,w,focus=False):
        n=len(w)
        if n<97:return
        nah,any_suffix=patterns(w)
        for category in sites:
            joined[category,0].update(paragraphs=1,starts=n-96)
            ids[category,0].add(pin);families[category,0].add(fam)
        for idx,p in enumerate(ORDERS,1):
            values=count(p,n,nah,any_suffix)
            if focus:
                # The two focal texts contribute every order and offset.
                at=tuple(i for i in p if nah&(1<<(i-1)))
                allpaths.append(dict(group=sites[0],order=idx,observed=int(p==P),
                                 positions=string(p),matching=string(at),n=len(at),
                                 **{k:string(bits(v))for k,v in zip(FLAGS,values)}))
            if not any(values):continue
            for group in sites:
                for name,v in zip(FLAGS,values):
                    if not v:continue
                    for part,num in (("all",bin(v).count("1")),("first",v&1)):
                        if not num:continue
                        col=part+"_"+name
                        joined[group,idx][col]+=num
                        ids[group,idx,col].add(pin);families[group,idx,col].add(fam)
            if p==P:
                for i in bits(values[0]):
                    a=[i+j for j in p]
                    extra=[i+j for j in FUTURE if i+j<=n]
                    selected=[w[j-1] for j in a]
                    assert simple(selected)==tuple(bool(v&(1<<i))for v in values)
                    result.append(dict(record=pin,family=fam,main=int(pin==fam),paragraph=key,
                                   size=n,offset=i,positions=string(a),
                                   matches=string(j for j in a if nah&(1<<(j-1))),
                                   next_positions=string(extra),digest=h(string(selected)),
                                   with_more=h(string(w[j-1]for j in a+extra))))
    with (root/"forms.tsv").open(encoding="utf8")as f:
        for line in f:
            if not line.startswith(("BB","BH")):continue
            if not line.strip():continue
            pin,key,*w=line.rstrip().split("\t")
            if pin in targets:corpus[pin,key]=w
            sites=list(labels(pin))
            focus=pin=="BH00031"and key=="16"
            if focus:sites.insert(0,"inventory")
            assess(sites,pin,key,GROUPS[pin]["main"],w,focus)
    if folder:
        a,w=next((a,w) for a,w in online(folder,"BH00031")if a=="765819249")
        assess(["reference"],"BH00031",a,"BH00031",w,True)
    else:
        print("Reference comparison not supplied")
    save(dst/"hits.csv",result)
    save(dst/"cases.csv",allpaths)
    rows=[];summary=[]
    groups=sorted(k for k,i in joined if not i)
    for g in groups:
        for idx,p in enumerate(ORDERS,1):
            stats=dict(group=g,order=idx,observed=int(p==P),positions=string(p),**joined[g,0],
                       records=len(ids[g,0]),families=len(families[g,0]))
            for part in ("first","all"):
                for name in FLAGS:
                    col=part+"_"+name
                    stats[col]=joined[g,idx][col]
                    stats[col+"_records"]=len(ids[g,idx,col])
                    stats[col+"_families"]=len(families[g,idx,col])
            rows.append(stats)
        for part in ("first","all"):
            for name in FLAGS:
                col=part+"_"+name
                vals=[joined[g,j][col]for j in range(1,61)]
                value=vals[FOCUS-1]
                summary.append(dict(group=g,start=part,test=name,
                    eligible=joined[g,0]["paragraphs"if part=="first"else "starts"],actual=value,
                    records=len(ids[g,FOCUS,col]),families=len(families[g,FOCUS,col]),
                    high=sum(t>=value for t in vals),equal=vals.count(value),
                    orders=len(vals),best=max(vals),total=sum(vals)))
    save(dst/"orders.csv",rows)
    save(dst/"counts.csv",summary)
    results=[]
    for i,t in bands.items():
        pin=t["target"];key=t["paragraph"]
        w=corpus[pin,key];n=len(w)
        p=listnums(t["positions"])+tuple(n+j for j in listnums(t["next_positions"]))
        w=w+corpus[pin,str(int(key)+1)]
        for a in range(len(p)-5):
            pos=p[a:a+6]
            status=simple([w[j-1]for j in pos])
            results.append(dict(site=i,source_start=t["start"],target=pin,paragraph=key,offset=a,
                        positions=string(pos),**dict(zip(FLAGS,map(int,status)))))
    save(dst/"bands.csv",results)
    print(len(results),"sliding windows in both parts",len(result),"overall case hits")


if __name__=="__main__":
    raw,html,out=sys.argv[1:]
    audit(Path(raw),Path(html)if html!="-"else None,Path(out))
