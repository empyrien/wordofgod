"""Recover ordered adjacent attributes in four competing nineteen-item lists."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import sys, json, re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"partial-inventory"))
from inventory import normalize,records,paragraphs

HERE=Path(__file__).resolve().parent
SOURCES={"BB00296","BB00057","BB00678","BB00660"}
TRIALS=9999


def orders():
    out={}
    for line in (HERE/"plan.md").read_text().splitlines():
        if not line.startswith("- "): continue
        title=line.split(".")[0][2:]
        prefix="بهاء جمال جلال عظمة" if title.startswith("Dawn") else "بهاء جلال جمال عظمة"
        v=tuple(prefix.split()+line.split(". ")[-1].split())
        assert len(v)==len(set(v))==19
        out[title]=v
    assert len(out)==4
    return out


def forms(templates):
    table={}
    for x in sorted(set(sum(templates.values(),()))):
        bare={x,"ال"+x} if x!="من" else {"المن"}
        end=x[:-1]+"ت" if x.endswith("ة") else x
        for y in {end,end.replace("ء","ئ"),end.replace("ء","ؤ")}:
            if x!="من":bare.add(y+"ك")
            else:bare.add("بمنك")
        if x=="مسائل":bare.update(["مساءل","مساءلك","مسايل","مسايلك"])
        for y in bare:
            for start in ("","و","ب","وب"):
                if y=="بمنك" and "ب" in start:continue
                z=start+y
                assert table.setdefault(z,x)==x
    return table


def streams(ps,table):
    seq=[]
    j=0
    for n,p in enumerate(ps,1):
        for tok in p.split():
            j+=1
            if tok not in table: continue
            x=table[tok]
            if seq and j-seq[-1][-1]>30:
                yield seq
                seq=[]
            if seq and seq[-1][0]==x:
                seq[-1][-1]=j
            else:seq.append([x,tok,n,j,j])
    if seq: yield seq


def forecast(ps,orders):
    names=re.findall(r"(?:^| )و ?لله (\S+)"," ".join(ps[31:]))
    at=names.index("بهاء")
    v=[x.removeprefix("ال") for x in names[at:]]
    assert v[:4]==["بهاء","جلال","جمال","عظمة"]
    return dict(actual=v,scores={a:sum(x==y for x,y in zip(v[4:],w[4:])) for a,w in orders.items()})


def opportunities(series,orders):
    # Only the first qualifying position. Keep all lists matching these seven slots.
    windows=defaultdict(list)
    for name,v in orders.items():
        for i in range(13):windows[v[i:i+7]].append((name,i))
    for k,seqs in series.items():
        if k in SOURCES:continue
        for q,seq in enumerate(seqs):
            for i in range(len(seq)-6):
                key=tuple(x[0] for x in seq[i:i+7])
                if key in windows:
                    yield dict(pin=k,sequence=q,place=i,paragraph=seq[i][2],start=seq[i][3],
                        first=key,forecasts={a:orders[a][b+7:] for a,b in windows[key]})
                    break
            else:continue
            break


def family(sets,templates):
    def highest(v):
        hi=1
        for a in v:
            for i in range(len(a)-hi):
                if i+hi>=19:break
                while i+hi<19 and a[i:i+hi+1] in sets[hi+1]:hi+=1
        return hi
    obs=highest(list(templates.values()))
    rng=Random(305718)
    draws=Counter()
    for _ in range(TRIALS):
        ix=rng.sample(range(19),19)
        draws[highest([tuple(v[j] for j in ix) for v in templates.values()])]+=1
    return dict(observed=obs,draws=draws,p=(1+sum(n for k,n in draws.items() if k>=obs))/(TRIALS+1))


def scan(series,templates,author,exclude):
    seen=defaultdict(set)
    by_work={}
    for k,seqs in series.items():
        if not k.startswith(author) or (exclude and k in SOURCES): continue
        for seq in seqs:
            v=tuple(x[0] for x in seq)
            for i in range(len(v)):
                for j in range(i+2,min(i+19,len(v))+1):
                    key=v[i:j]
                    if key[-1] in key[:-1]:break
                    seen[len(key)].add(key)
        best={}
        for name,order in templates.items():
            positions={x:i for i,x in enumerate(order)}
            mx=0
            for seq in seqs:
                n=0
                prev=-2
                for i,row in enumerate(seq):
                    p=positions.get(row[0],-1)
                    n=(n+1 if p==prev+1 else 1) if p>=0 else 0
                    prev=p
                    if n>mx:
                        mx=n
                        best[name]=dict(length=n,offset=p-n+2,words=seq[i+1-n:i+1])
        if max((r["length"] for r in best.values()),default=0)>=7:
            by_work[k]=best
    return dict(peaks=family(seen,templates),runs=by_work)


def analyze(folder,first):
    o=orders()
    table=forms(o)
    series={}
    count=Counter()
    for k,_,raw in records(folder):
        count[k[:2]]+=1
        ps=[normalize(q) for q in paragraphs(raw)]
        if k=="BB00296":literal=forecast(ps,o)
        series[k]=[s for s in streams(ps,table) if len(s)>=2]
    items=list(opportunities(series,o))
    print("BB00296",literal,"eligible",len(items))
    if first:return items
    tails=[]
    for r in items:
        a=series[r["pin"]][r["sequence"]]
        tail=a[r["place"]+7:r["place"]+19]
        tails.append(dict(pin=r["pin"],next_words=tail,
            scores={n:dict(n=len(vals),exact=sum(q==p[0] for q,p in zip(vals,tail))) for n,vals in r["forecasts"].items()}))
    tests={a:scan(series,o,a[:2],a=="BB_other") for a in ("BB","BB_other","BH")}
    for a,part in tests.items():print(a,part["peaks"],len(part["runs"]))
    return dict(records=count,orders=o,word_forms=table,literal=literal,tests=tests,tails=tails)


if __name__=="__main__":
    first="--first" in sys.argv
    dest=HERE/("forecasts.json" if first else "litany.json")
    data=analyze(Path(sys.argv[1]),first)
    s=json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if "--create" in sys.argv:
        with dest.open("x",encoding="utf8") as f:f.write(s)
    else:assert dest.read_text()==s
