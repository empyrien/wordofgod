"""Separate replication on three consecutive forms in a shared syntactic frame."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import permutations
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean
from functools import lru_cache
from fit import read, encode, base, near, abjad, SPECS, HERE
from sources import (held, auto_rows, marked, records, paragraphs, link, normalize,
                     IMAGE, TOPIC, definite)

START = set("هو انت لهو انك انه الله لانت".split())
FA = set("است اين اينکه را در شده بود انچه فرمود از بر كرد ميشود استند".split())


def triples(lines):
    for j,words in enumerate(lines):
        for i,w in enumerate(words[:-3]):
            if w not in START:
                continue
            t = words[i+1:i+4]
            if not all(len(a)>=5 and definite(a) for a in t) or len(set(t))<3:
                continue
            if i+4<len(words) and definite(words[i+4]):
                continue
            ctx=((lines[j-1] if j else [])+words[:i+1])[-120:]
            if len(ctx)<10 or FA.intersection(ctx[-60:]):
                continue
            yield dict(paragraph=j+1, start=i+2, frame=w, answer=t,
                       context=ctx[-60:], images=near(ctx[-60:],IMAGE), topics=near(ctx,TOPIC))


def samples(folder):
    skip={x[0] for x in read("coordinates.json").values()}
    out={}
    omit=set()
    counts=Counter()
    for pin,m,b in sorted(records(folder),key=lambda r:r[0]):
        if not held(pin) or pin in skip:
            continue
        lines=[normalize(p).split() for p in paragraphs(b)]
        if next(auto_rows(lines),None) is not None:
            continue
        row=next((r for r in triples(lines) if r["images"] and r["topics"]),None)
        if row is None:
            continue
        counts[pin[:2]+"_eligible"]+=1
        ctx=row["context"]
        omit.update(tuple(ctx[k:k+10]) for k in range(len(ctx)-9))
        out[pin]=row
    train=[]
    for pin,m,b in records(folder):
        if held(pin) or pin in skip:
            continue
        lines=[normalize(p).split() for p in paragraphs(b)]
        for row in triples(lines):
            ctx=row["context"]
            if any(tuple(ctx[k:k+10]) in omit for k in range(len(ctx)-9)):
                counts["excluded_contexts"]+=1
                continue
            train.append(row)
    counts["training_triples"]=len(train)
    return train,out,counts


class Model:
    def __init__(self,train):
        self.train=train
        self.freq=Counter(w for t in train for w in t["answer"])
        self.N=len(train)
        self.pairs=Counter()
        for r in train:
            a,b,c=r["answer"]
            for x,y in [(a,b),(a,c),(b,c)]:
                self.pairs[x,y,tuple(r["topics"])]+=1
        self.by_pair={}
        for (x,y,t),n in self.pairs.items():
            self.by_pair.setdefault((x,y),[]).append((t,n))

    @lru_cache(maxsize=None)
    def rank(self,images):
        count=Counter(w for r in self.train if not set(images).isdisjoint(r["images"])
                      for w in r["answer"])
        return sorted(self.freq, key=lambda w:(-self.N*count[w]-20*self.freq[w],-self.freq[w],w))

    def words(self,images,context):
        ranked=self.rank(images)
        pics={base(w) for w in context if marked(w,IMAGE) in images}
        nums={abjad(w) for w in pics}-{None}
        restricted=[w for w in ranked if base(w) not in pics and abjad(base(w)) in nums]
        return dict(neutral=self.rank(())[:3],image=ranked[:3],abjad=restricted[:3],
                    values=sorted(nums))

    @lru_cache(maxsize=100000)
    def vote(self,x,y,topics):
        def weight(a,b):
            return sum(n*(1 if set(t).isdisjoint(topics) else 5)
                       for t,n in self.by_pair.get((a,b),()))
        f,r=weight(x,y),weight(y,x)
        return round(1000000*(f-r)/(f+r+1))

    @lru_cache(maxsize=200000)
    def order(self,bag,topics):
        scores={}
        for a,b,c in permutations(bag):
            scores[a,b,c]=self.vote(a,b,topics)+self.vote(b,c,topics)+self.vote(a,c,topics)
        hi=max(scores.values())
        possible=[s for s,h in scores.items() if h==hi]
        winner=min(possible,key=lambda s:sha256(" ".join(s).encode()).digest())
        return dict(words=list(winner),ties=len(possible))


def forecast(folder):
    train,test,census=samples(folder)
    model=Model(train)
    answers={}
    for pin,r in test.items():
        g=model.words(tuple(r["images"]),r["context"])
        topic=tuple(r["topics"])
        g["joint"]=model.order(tuple(sorted(g["image"])),topic)
        bag=tuple(sorted(r["answer"]))
        answers[pin]=dict(guesses=g, ordinary=model.order(bag,()),themed=model.order(bag,topic),
                          images=r["images"],topics=topic)
    return dict(census=dict(census),forecasts=answers),test,model


def group(pins,test,forecasts,model):
    out=Counter()
    known={tuple(sorted(r["answer"])) for r in model.train}
    for k in pins:
        y=test[k]["answer"]
        ctx=test[k]["context"]
        f=forecasts[k]
        out["sequences"]+=1
        out["words"]+=3
        out["seen_sets"]+=tuple(sorted(y)) in known
        out["vocabulary"]+=sum(w in model.freq for w in y)
        for arm in ("neutral","image","abjad"):
            z=f["guesses"][arm]
            out[arm]+=len(set(y)&set(z))
            out[arm+"_new"]+=len((set(y)&set(z))-set(ctx))
            out[arm+"_whole"]+=set(y)==set(z)
            out[arm+"_slots"]+=len(z)
        for arm in ("ordinary","themed"):
            right=y==f[arm]["words"]
            out[arm]+=right
            out[arm+"_unique_hits"]+=right and f[arm]["ties"]==1
            out[arm+"_unique"]+=f[arm]["ties"]==1
        out["gained"]+=f["themed"]["words"]==y!=f["ordinary"]["words"]
        out["lost"]+=f["ordinary"]["words"]==y!=f["themed"]["words"]
        out["joint"]+=y==f["guesses"]["joint"]["words"]
    return dict(out)


def permute(pins,test,fc,model):
    matrices=[]
    for author in ("BB","BH"):
        ids=sorted(k for k in pins if k.startswith(author))
        mat=[]
        for k in ids:
            y=test[k]["answer"]
            bag=tuple(sorted(y))
            mat.append([(len(set(y)&set(fc[d]["guesses"]["image"])),
                         len(set(y)&set(fc[d]["guesses"]["abjad"])),
                         int(model.order(bag,fc[d]["topics"])["words"]==y)) for d in ids])
        matrices.append(mat)
    rng=Random(20261212)
    results=[[],[],[]]
    for i in range(10000):
        a=b=c=0
        for mat in matrices:
            indices=list(range(len(mat)))
            if i:
                rng.shuffle(indices)
            for row,j in zip(mat,indices):
                u,v,w=row[j]
                a+=u
                b+=v
                c+=w
        for vals,x in zip(results,(a,b,c)):
            vals.append(x)
    out={}
    for name,v in zip(("image","abjad","themed"),results):
        z=v[1:]
        tail=sum(j>=v[0] for j in z)
        out[name]=dict(obs=v[0],mean=mean(z),tail=tail,p=(tail+1)/10000,
                       distribution=dict(Counter(z)))
    return out


def evaluate(frozen,test,model):
    fc=frozen["forecasts"]
    seen=set()
    pins=[]
    novel=[]
    trained={tuple(sorted(r["answer"])) for r in model.train}
    for pin,r in sorted(test.items()):
        sig=tuple(sorted(r["answer"]))
        r["kept"]=sig not in seen
        if r["kept"]:
            pins.append(pin)
            if sig not in trained:
                novel.append(pin)
            seen.add(sig)
    groups=dict(distinct=pins, all=list(test), unseen=novel,
                BB=[k for k in pins if k.startswith("BB")], BH=[k for k in pins if k.startswith("BH")])
    stats={k:group(ids,test,fc,model) for k,ids in groups.items()}
    tests=permute(pins,test,fc,model)
    assert all(t["obs"]==stats["distinct"][arm] for arm,t in tests.items())
    truth={}
    for k,r in test.items():
        truth[k]={key:r[key] for key in ("paragraph","start","frame","answer","kept")}
        truth[k]["source"]=link(k,r["paragraph"])
        truth[k]["image_tokens"]=[t for t in r["context"] if marked(t,IMAGE) in r["images"]]
        truth[k]["previous_matches"]=[t for t in r["answer"] if t in r["context"]]
    return dict(stats=stats,tests=tests,truth=truth)


if __name__=="__main__":
    locked,test,model=forecast(Path(sys.argv[1]))
    b=encode(locked)
    fpath=HERE/"second.json"
    if "--freeze" in sys.argv:
        with fpath.open("xb") as f:
            f.write(b)
        print(locked["census"],sha256(b).hexdigest())
    else:
        assert fpath.read_bytes()==b
        result=evaluate(locked,test,model)
        dest=HERE/"second-results.json"
        if "--save" in sys.argv:
            dest.write_bytes(encode(result))
        else:
            assert dest.read_bytes()==encode(result)
        print(result["stats"]["distinct"])
        print({k:t["p"] for k,t in result["tests"].items()})
