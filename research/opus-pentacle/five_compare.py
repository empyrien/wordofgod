"""Compare exact family counts at the scales in five-numbers-plan.md.

Run without arguments for tests. Run on a census directory to produce
the small shared tables. Does not load any primary text.
"""
from collections import defaultdict, Counter
from pathlib import Path
from math import comb, log
from functools import lru_cache
from itertools import product
import csv
import sys

from five_numbers import TARGETS, FEATURES, SCANS, SPELLINGS, TAGS, FIELDS, TRIAL, digest, write

ALL = (*SPELLINGS, "both")
NEAR = set(n+i for n in TARGETS for i in range(-2,3))
PANELS = ("BB","BH")
EXPOSED = set(TAGS) | set("BB00001 BB00002 BB00003 BB00004 BB00005 BB00014 BB00139 BB00299 BH00197 BH00733".split())
CONTROL = (7, 11, 13, 15, 17, 21)
MATCH = NEAR | {v+j for v in CONTROL for j in (-1,0,1)}


def read(path):
    with path.open(encoding="utf8") as f:
        yield from csv.DictReader(f)


def source(dim, x):
    return ("short" if dim=="A" or (dim=="B" and x<=45) else
            "wide" if dim=="B" else "paragraph")


@lru_cache(maxsize=16000)
def tail(k, n):
    if k == 0:
        return 1.0
    assert 0 <= k <= n
    # Exact integer numerator, one division. Recur on successive coefficients.
    if k <= n//2:
        return 1.0 - tail(n-k+1,n)
    v = c = comb(n,k)
    for j in range(k+1,n+1):
        c = c * (n-j+1) // j
        v += c
    return v / (1 << n)


def compare(a,b):
    left = len(a-b)
    right = len(b-a)
    return left,right,tail(left,left+right)


def holm(q):
    ids = sorted(range(len(q)), key=q.__getitem__)
    best = 0.
    out = [0.]*len(q)
    for j,i in enumerate(ids):
        best = min(1.,max(best, (len(q)-j)*q[i]))
        out[i] = best
    return out


def census(path):
    for row in read(path/"five-checksums.csv"):
        assert digest(path/row["file"])==row["sha256"]
    works = {}
    sizes = Counter()
    for row in read(path/"work.csv"):
        group, pin, family = (row[k] for k in ("panel","pin","family"))
        assert row["tag"]==TAGS.get(pin,"")
        if row["spelling"]=="fold":
            works[group,pin] = (family,int(row["words"]))
            sizes[group,family] += int(row["words"])
        else:
            assert works[group,pin][0]==family
    stats = defaultdict(Counter)
    activity = Counter()
    for row in read(path/"trials.csv"):
        group, fam, spell, scan = (row[k] for k in ("panel","family","spelling","scan"))
        counts = stats[group,spell,scan]
        counts["works"] += 1
        for k in TRIAL[5:-1]:
            counts[k] += int(row[k])
        counts["max_answer"] = max(counts["max_answer"],int(row["max_answer"]))
        if scan in ("short","wide","paragraph"):
            activity[group,fam] += int(row["kept"])
    occurrences = Counter()
    families = defaultdict(set)
    by_work = defaultdict(set)
    by_start = defaultdict(set)
    excluded = {fam for (g,pin),(fam,n) in works.items() if pin in EXPOSED}
    eligible = defaultdict(set)
    for (g,p), (fam,sz) in works.items():
        if fam not in excluded:
            eligible[g].add(fam)
    rectangles = []
    for row in read(path/"chains.csv"):
        group, pin, fam, spell, scan = (row[k] for k in FIELDS[:5])
        for dim in FEATURES:
            x = int(row[dim])
            if x == 0:
                continue
            k = group,spell,scan,dim,x
            occurrences[k] += 1
            families[k].add(fam)
            if source(dim,x)==scan and x in MATCH and group in PANELS:
                by_work[k].add(pin)
                # Pre-data review tightened the screen for interrupted and diffuse runs.
                if (fam not in excluded and
                        (dim!="A" or row["identical_max"]=="1") and
                        (dim!="B" or 2*int(row["support"]) >= int(row["A"])-1)):
                    by_start[k].add((fam,pin,int(row["paragraph"]),int(row["folded_word"]),row["cue"]))
        if scan=="paragraph" and int(row["even"]):
            a,b = int(row["A"]), int(row["B"])
            score = "exact" if a in TARGETS and b in TARGETS else ("near" if a in NEAR and b in NEAR else "")
            rectangles.append([score,a*b]+[row[c] for c in FIELDS])
    for k in sorted(families):
        group, spell, scan, dim, x = k
        if spell != "fold":
            continue
        oth = (group,"attach",scan,dim,x)
        if oth in families:
            key = group,"both",scan,dim,x
            families[key] = families[k] & families[oth]
            if k in by_work:
                by_work[key] = by_work[k] & by_work.get(oth,set())
                by_start[key] = by_start[k] & by_start.get(oth,set())
    # A shared family can have different hits. The source-aligned start is stricter.
    write(path/"five-rectangles.csv", ["target","product"]+FIELDS, sorted(rectangles))
    rows = []
    for k,fams in sorted(families.items()):
        rows.append([*k,len(fams), occurrences.get(k,"")])
    write(path/"five-histogram.csv","panel spelling scan dim count families chains".split(),rows)
    counts = []
    for (g,s,a),t in sorted(stats.items()):
        for d in FEATURES:
            if d in "CD" and a!="paragraph":
                continue
            keys = [k for k in families if k[:4]==(g,s,a,d)]
            all_f = set().union(*(families[k] for k in keys))
            z = [k[-1] for k in keys]
            total = sum(occurrences[k] for k in keys)
            assert total == {"A":t["kept"], "B":t["kept"]-t["tied"], "C":t["slot"], "D":t["same_letters"]}[d]
            counts.append([g,s,a,d,t["works"],len([1 for x,y in sizes if x==g]),len(all_f),
                           total,min(z,default=0),max(z,default=0),*[t[i] for i in TRIAL[5:]]])
    write(path/"five-denominators.csv",
          "panel spelling scan dim works families eligible_families eligible_runs min max".split()+TRIAL[5:],counts)
    write(path/"five-retained.csv",["panel","families","held_aside"],
          [[g,len(fs)," ".join(sorted(f for a,f in sizes if a==g and f in excluded))] for g,fs in sorted(eligible.items())])
    return works,sizes,activity,families,by_work,by_start


def exclude(panel,sizes,activity):
    poss = [k for k in sizes if k[0]==panel]
    top = lambda c:{k[1] for k in sorted(poss,key=lambda k:(-c[k],k[1]))[:3]}
    return [("full", set()), ("words",top(sizes)), ("opportunities",top(activity))]


def leave_cue(maps):
    """Minimum surviving lead when each two-word opening is left aside.
    A family with multiple cues can never disappear on removing only one.
    """
    freq=[]
    size=[]
    for rows in maps:
        seen=defaultdict(set)
        for row in rows:
            seen[row[0]].add(row[-1])
        freq.append(Counter(next(iter(s)) for s in seen.values() if len(s)==1))
        size.append(len(seen))
    keys=set().union(*freq)
    cases=[[n-f[c] for n,f in zip(size,freq)] for c in keys]+[size]
    return min(b-max(a,c) for a,b,c in cases),min(b for a,b,c in cases)


def primary(path, sizes, activity, families, starts):
    entries = []
    details = []
    removal = []
    descriptive = []
    preconditions = []
    other = []
    for panel in sorted({g for g,f in sizes}):
        for d,x in product(FEATURES,TARGETS+CONTROL):
            scan = source(d,x)
            key = panel, d, x, scan
            for spell in ALL:
                cells = [families.get((panel,spell,scan,d,n),set()) for n in range(x-2,x+3)]
                descriptive.append([*key,spell,*map(len,cells)])
            if panel not in PANELS:
                continue
            for spell in ALL:
                rows = [starts.get((panel,spell,scan,d,n),set()) for n in range(x-2,x+3)]
                near = [{t[0] for t in row} for row in rows]
                low,high = compare(near[2],near[1]),compare(near[2],near[3])
                other.append([*key,spell,*map(len,near),*low,*high])
            if x in CONTROL:
                continue
            worst = 0.
            keep = True
            paired = []
            common = []
            for name,removed in exclude(panel,sizes,activity):
                measures = []
                for spell in ALL:
                    def event(i):
                        k = panel,spell,scan,d,i
                        return {e[0] for e in starts.get(k,set())} - removed
                    lower,mid,upper = map(event,(x-1,x,x+1))
                    minus,plus = compare(mid,lower),compare(mid,upper)
                    if name=="full":
                        worst=max(worst,minus[2],plus[2])
                        odd = len(mid)>max(len(event(x-2)),len(event(x+2)))
                        lead,remaining = leave_cue([starts.get((panel,spell,scan,d,n),set())
                                                    for n in (x-1,x,x+1)])
                        flags = int(lead>0 and remaining>=5 and odd)
                        preconditions.append([*key,spell,lead,remaining,int(odd),flags])
                        keep &= bool(flags)
                        if spell=="both":
                            if len(mid)<5 or not lower or not upper:
                                worst=1.
                            paired = [len(lower),len(mid),len(upper)]
                            common = sorted(mid)
                        details.append([*key,spell,len(lower),len(mid),len(upper),*minus,*plus])
                    else:
                        good = len(mid)>max(len(upper),len(lower))
                        keep &= good
                        measures.extend([len(lower),len(mid),len(upper),int(good)])
                if name!="full":
                    removal.append([*key,name," ".join(sorted(removed)),*measures])
            entries.append([*key,*paired,worst,int(keep)," ".join(common)])
    assert len(entries)==40
    adjusted = holm([e[7] for e in entries])
    decisions = [[*e[:8],q,e[8],int(q<=0.05 and e[8]),e[-1]] for q,e in zip(adjusted,entries)]
    cols = "panel dim target scan".split()
    write(path/"five-odd.csv",cols+"spelling minus2 minus1 at plus1 plus2 win_lo lose_lo p_lo win_hi lose_hi p_hi".split(),other)
    write(path/"five-removals.csv",cols+"spelling min_lead min_positive ahead_two_away retained".split(),preconditions)
    write(path/"five-neighbors.csv",cols+"spelling minus2 minus1 at plus1 plus2".split(),descriptive)
    write(path/"five-decisions.csv",cols+"lower at upper raw adjusted stable survives groups".split(),decisions)
    write(path/"five-tests.csv",cols+"spelling lower at upper win_lo lose_lo p_lo win_hi lose_hi p_hi".split(),details)
    write(path/"five-stability.csv",cols+["test","excluded"]+
          [m+"_"+k for m in ALL for k in ("lo","at","hi","persists")],removal)

def matching(path, works, by_work):
    rows = []
    universe = {(g,f) for (g,p),(f,size) in works.items() if p in TAGS}
    for pin,tag in sorted(TAGS.items()):
        g = pin[:2]
        if (g,pin) not in works:
            rows.append([g,tag,pin,"unavailable"]+[""]*10)
            continue
        fam,n = works[g,pin]
        bench = []
        seen = set()
        sample = [(abs(log(max(1,n)/max(1,sz))),p,f,sz) for (a,p),(f,sz) in works.items()
                  if a==g and (a,f) not in universe]
        for _,p,f,sz in sorted(sample):
            if f not in seen:
                bench.append((p,sz))
                seen.add(f)
            if len(bench)==10:
                break
        for d,x in product(FEATURES,TARGETS):
            scan = source(d,x)
            for s in ALL:
                hit = by_work.get((g,s,scan,d,x),set())
                found = [p for p,_ in bench if p in hit]
                rows.append([g,tag,pin,fam,n,d,x,s,int(pin in hit),len(bench),len(found),
                             " ".join(p for p,sz in bench)," ".join(str(sz) for p,sz in bench)," ".join(found)])
    write(path/"five-figures.csv",
          "panel tag pin family words dim count spelling hit matched matched_hits matched_pins lengths hits".split(),rows)


def test():
    for n in range(14):
        for k in range(n+1):
            assert tail(k,n)==sum(comb(n,i) for i in range(k,n+1))/(2**n)
    assert tail(15,15)==1/32768
    assert tail(10,20)>0.5
    assert compare({"a","b","c"},{"b"})==(2,0,0.25)
    assert compare(set(),set())==(0,0,1.0)
    assert holm([.03,.009,.05,.81])==[.09,.036,.1,.81]
    assert all(abs(q-r)<1e-12 for q,r in zip(holm([.009,.01,.099]),[.027,.027,.099]))
    assert source("A",95)=="short" and source("B",95)=="wide"
    assert leave_cue([[],[("a","same"),("b","same")],[]])==(0,0)
    assert leave_cue([[],[("a","same"),("b","same"),("a","extra")],[]])==(1,1)
    print("Exact tails and multiplicity checks passed")


if __name__=="__main__":
    test()
    if len(sys.argv)==2:
        path=Path(sys.argv[1])
        works,sizes,activity,families,pins,starts = census(path)
        primary(path,sizes,activity,families,starts)
        matching(path,works,pins)
    elif len(sys.argv)!=1:
        raise SystemExit("Use python3 -B five_compare.py [OUTPUT]")
