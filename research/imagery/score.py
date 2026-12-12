"""Check the locked forecasts, then score against the pinned originals."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean
from hashlib import sha256
from fit import HERE, encode, read, run, base
from sources import link

PINNED = "af61a33c0114f0071bd82f242b89c454dc86c4bdff330344389729c5b6d8e05f"
ARMS = ["plain","image","reuse","abjad"]


def overlap(a,b):
    return sum((Counter(a)&Counter(b)).values())


def measures(keys,fc,samples,truth,model):
    out=Counter()
    for k in keys:
        s,p,g=samples[k],fc[k],truth[k]["answer"]
        out["readings"]+=1
        out["positions"]+=len(g)
        out["vocabulary"]+=sum(w in model.candidates for w in g)
        out["prior_words"]+=sum(w in s["previous"] for w in g)
        out["has_image_token"]+=bool(s["surfaces"])
        out["n_orders"]+=len(g)
        for arm in ARMS:
            guess=p["guesses"][arm]
            out[arm]+=overlap(guess,g)
            out[arm+"_available"]+=len(guess)
            out[arm+"_new"]+=overlap(guess,[w for w in g if w not in s["previous"]])
            out[arm+"_sets"]+=int(sorted(guess)==sorted(g))
        for arm in ("neutral","conditioned","combined"):
            pred=p[arm]
            correct=pred["words"]==g
            out[arm]+=correct
            out[arm+"_unique"]+=pred["ties"]==1
            out[arm+"_unique_hits"]+=correct and pred["ties"]==1
        out["order_support"]+=p["conditioned"]["supported"]>0
        out["order_changed"]+=p["conditioned"]["words"]!=p["neutral"]["words"]
        out["order_gained"]+=p["conditioned"]["words"]==g and p["neutral"]["words"]!=g
        out["order_lost"]+=p["conditioned"]["words"]!=g and p["neutral"]["words"]==g
    return dict(out)


def randomize(fc,auto,truth,model):
    # Each row is a fixed passage. A column supplies a donor cue, not its answer order.
    matrices=[]
    for author in ("BB","BH"):
        ids=sorted(k for k in auto if k.startswith(author))
        mat=[]
        for k in ids:
            y=truth[k]["answer"]
            assert fc[k]["frame"]=="def" and len(y)==3
            mat.append([(overlap(fc[d]["guesses"]["image"],y),
                         int(model.order(tuple(sorted(y)),tuple(fc[d]["theology"]))["words"]==y))
                        for d in ids])
        matrices.append(mat)
    rng=Random(20261211)
    vals=[[],[]]
    for r in range(10000):
        a,b=0,0
        for mat in matrices:
            assignment=list(range(len(mat)))
            if r:
                rng.shuffle(assignment)
            for row,j in zip(mat,assignment):
                x,y=row[j]
                a+=x
                b+=y
        vals[0].append(a)
        vals[1].append(b)
    tests={}
    for name,v in zip(("image","conditioned"),vals):
        z=v[1:]
        tail=sum(i>=v[0] for i in z)
        tests[name]=dict(obs=v[0],mean=mean(z),tail=tail,count=len(z),p=(1+tail)/(1+len(z)),
                         distribution=dict(sorted(Counter(z).items())))
    return tests


def evaluate(folder):
    frozen,samples,truth,model=run(folder,read("coordinates.json"))
    assert sha256(encode(frozen)).hexdigest()==PINNED
    assert encode(frozen)==(HERE/"frozen.json").read_bytes()
    fc=frozen["forecasts"]
    auto=sorted(k for k,s in samples.items() if not s["human"])
    curated=sorted(set(samples)-set(auto))
    assert len(auto)==207 and len(curated)==12
    groups={"auto":auto,"readers":curated,"fresh":[k for k in curated if k!="B2"]}
    groups.update({author:[k for k in auto if k.startswith(author)] for author in ("BB","BH")})
    groups.update({author+"_fresh":[k for k in groups["fresh"] if k.startswith(author[1])]
                   for author in ("BB","BH")})
    stats={name:measures(ids,fc,samples,truth,model) for name,ids in groups.items()}
    checks=randomize(fc,auto,truth,model)
    for key in checks:
        assert checks[key]["obs"]==stats["auto"][key]
    for k,row in truth.items():
        row["source"]=link(row["pin"],row["paragraph"])
        row["image_tokens"]=samples[k]["surfaces"]
        row["previous_matches"]=[x for x in row["answer"] if x in samples[k]["previous"]]
    return dict(lock=PINNED,stats=stats,tests=checks,truth=truth)


if __name__=="__main__":
    result=evaluate(Path(sys.argv[1]))
    if "--save" in sys.argv:
        (HERE/"outcomes.json").write_bytes(encode(result))
    else:
        assert encode(result)==(HERE/"outcomes.json").read_bytes()
    print(result["stats"]["auto"],result["stats"]["fresh"])
    for k,test in result["tests"].items():
        print(k,{name:x for name,x in test.items() if name!="distribution"})
