"""Confirm the units-digit result on shorter BH records and diagnose the comparison."""
from collections import Counter, defaultdict
from math import log2
from pathlib import Path
from random import Random
import sys
sys.dont_write_bytecode = True
from inputs import HERE, abjad, distance, encode, lang, normalize, paragraphs, records, split, trace, train
from run import analyze, comparisons


def cohorts(folder):
    blocked, new, old = set(), {}, {}
    for pin,_,raw in records(folder):
        w = normalize(" ".join(paragraphs(raw))).split()
        if len(w)<241:
            continue
        if split(pin)==0 or len(w)>=475:
            blocked.add(tuple(w[:241]))
        if split(pin)==0 or pin[:2]!="BH":
            continue
        c = lang(w[:475])
        if c!="-":
            (old if len(w)>=475 else new)[pin] = (c,w[:241])
    shorter = {}
    counts = Counter(eligible=len(new))
    for pin in sorted(new):
        c,w = new[pin]
        if tuple(w) in blocked:
            counts["excluded"] += 1
            continue
        blocked.add(tuple(w))
        shorter[pin] = (c,w)
    return {"short":shorter, "original":old},counts


def permutations():
    rng = Random(73921)
    maps = [tuple(range(11))]
    seen = set(maps)
    while len(maps)<1000:
        next_map = (0,1)+tuple(rng.sample(range(2,11),9))
        if next_map not in seen:
            maps.append(next_map)
            seen.add(next_map)
    return maps


def reroute(w,model,maps):
    # Memoize transition weights for each index and distance.
    jumps = [distance(x,10) for x in w]
    scores = [[None]*11 for _ in w]
    row = []
    for mapping in maps:
        i = z = n = 0
        for _ in range(24):
            d = mapping[jumps[i]]
            if d>1:
                if scores[i][d] is None:
                    scores[i][d] = model.weight(w[i],w[i+d])
                z += scores[i][d]
                n += 1
            i += d
        row.append(round(z/n) if n else 0)
    return row


def breakdown(w, model, pos, ds):
    # Decompose actual score into the no-pair-count baseline and residual.
    total = cost = seen = n = 0
    for d in ds:
        if d>1:
            x,y = w[pos],w[pos+d]
            a,b = model.first[x],model.second[y]
            if min(a,b)>=5:
                cost += round(1e6*max(-6,log2(20/(a+20))))
            total += model.weight(x,y)
            seen += model.pairs[x,y]>0
            n += 1
        pos += d
    n = n or 1
    return dict(score=round(total/n)/1e6,baseline=cost/(n*1e6),
                increment=(total-cost)/(n*1e6),seen_rate=seen/n)


def average(rows):
    return {k:sum(row[k] for row in rows)/len(rows) for k in rows[0]}


def decompose(model,pin,w,p):
    gaps = [y-x for x,y in zip(p,p[1:])]
    rng = Random("step-v1/opening/10/"+pin)
    actual = breakdown(w,model,0,gaps)
    reference = []
    for _ in range(99):
        ds = list(gaps)
        rng.shuffle(ds)
        reference.append(breakdown(w,model,0,ds))
    return actual,average(reference)


def shuffled_stress(rows,models):
    rng = Random(364601)
    gains = []
    for _ in range(99):
        gain = 0
        for pin in sorted(rows):
            c,source = rows[pin]
            model = models[c]
            w = source.copy()
            rng.shuffle(w)
            p = trace(w,10)
            gaps = [b-a for a,b in zip(p,p[1:])]
            n = sum(d>1 for d in gaps)
            total = sum(model.weight(w[a],w[b]) for a,b in zip(p,p[1:]) if b>a+1)
            rng.shuffle(gaps)
            pos = 0
            for d in gaps:
                if d>1:
                    total -= model.weight(w[pos],w[pos+d])
                pos += d
            gain += total/(n or 1)
        gains.append(gain/(len(rows)*1e6))
        for m in models.values():
            m.cache.clear()
    return dict(runs=len(gains),positive=sum(v>0 for v in gains),mean_gain=sum(gains)/len(gains))


def evaluate(rows,models):
    panel_rows = []
    complete = {}
    weighted = [0]*1000
    maps = permutations()
    unit_one = Counter()
    stats = defaultdict(list)
    for pin in sorted(rows):
        c,w = rows[pin]
        model = models[c]
        p = trace(w,10)
        if len(p)>=5:
            panel,n,all_score = comparisons(pin,w,p,model,"opening",10)
            panel_rows.append((pin,c,panel,n,len(p)-1,all_score))
            x,y = decompose(model,pin,w,p)
            assert x["score"]==panel[0]/1e6
            assert abs(y["score"]-sum(panel[1:])/99e6)<1e-8
            unit_one.update(w[a] for a,b in zip(p,p[1:]) if b==a+1)
            for group in (c,"pooled"):
                stats[group].append((x,y))
        if all(map(abjad,w)):
            complete[pin] = (c,w)
            row = reroute(w,model,maps)
            assert row[0]==panel[0]
            weighted = [x+y for x,y in zip(weighted,row)]
            stats["fully_valued"].append((x,y))
        model.cache.clear()
    out = dict(eligible=len(rows),scored_ids=[r[0] for r in panel_rows],
               all_valued_ids=sorted(complete),top_ones=unit_one.most_common(8),
               completed=sum(r[4]==24 for r in panel_rows),gap_shuffle=analyze(panel_rows))
    out["parts"] = {group:dict(count=len(pairs),actual=average([x for x,y in pairs]),
                            shuffled=average([y for x,y in pairs])) for group,pairs in stats.items()}
    out["remap"] = dict(n=len(complete),languages=Counter(c for c,w in complete.values()),
                        mean=weighted[0]/(1e6*len(complete)),alternatives=sum(weighted[1:])/(999e6*len(complete)),
                        p=sum(z>=weighted[0] for z in weighted)/1000)
    out["destroyed"] = shuffled_stress(complete,models)
    return out


if __name__=="__main__":
    folder = Path(sys.argv[1])
    sets,counts = cohorts(folder)
    models = train(folder)
    report = dict(screen=counts)
    for group,rows in sets.items():
        data = evaluate(rows,models)
        report[group] = data
        print(group, data["gap_shuffle"],data["remap"],data["destroyed"],flush=True)
    assert report["original"]["gap_shuffle"]["mean_p"]==.0001
    path = HERE/"follow-up.json"
    if sys.argv[2:]==["--create"]:
        with path.open("xb") as handle:
            handle.write(encode(report))
    else:
        assert path.read_bytes()==encode(report)
    print("Follow-up verified")
