"""Look up all supplying locations for both address rules, including interior letters."""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product, accumulate, permutations
from pathlib import Path
import sys
from after import HERE, ab, save, load, savezip, readzip, string, listnums, h, inv, phrase
from first_scan import inputs, at
from land_select import sections, cumulative

METHODS = ("letter","word")


class Book:
    def __init__(self, meta, words, alternate):
        self.pin = meta["target"]
        self.code = meta["code"]
        self.w = (words,alternate)
        self.v = [[inv.normalize(t) for t in w] for w in self.w]
        self.b = {k: [cumulative(t) if k=="letter" else list(range(1,len(t)+1)) for t in self.w]
                  for k in METHODS}

    def limits(self,method,words):
        b = [0]+self.b[method][0]
        return tuple((b[j-1]+1,b[j]) for j in words)

    def read(self,method,values):
        """Positions in PI and Library, stable prefix length, and the first PI failure."""
        pi, lib = self.b[method]
        p, q = [], []
        stable, stop = 0, "end"
        for j,i in enumerate(accumulate(values)):
            if values[j]<=0:
                stop="unknown"
                break
            u = bisect_left(pi,i)
            if u==len(pi):
                stop="past"
                break
            if p and u+1==p[-1]:
                stop="repeat"
                break
            p.append(u+1)
            v = bisect_left(lib,i)
            if (stable==j and v<len(lib) and (not q or v+1>q[-1]) and
                    self.v[0][u]==self.v[1][v]):
                stable+=1
            q.append(v+1 if v<len(lib) else 0)
        return p,q,stable,stop


def catalogue(raw, volume):
    return {m["code"]:Book(m,w,z) for m,w,z in sections(raw,volume)}


def prepare_table(books, sample):
    table = defaultdict(list)
    values = set(ab.values())-{0}
    for row in sample:
        p = listnums(row["positions"])
        book = books[row["code"]]
        assert h(phrase(book.w[0],p))==row["digest"]
        for method in METHODS:
            lim = book.limits(method,p)
            for x,y,z in product(*(range(i,j+1) for i,j in lim[:3])):
                triple = (x,y-x,z-y)
                if all(k in values for k in triple):
                    table[triple].append((book.pin,method,row["seed"],row["code"],lim[3:]))
    return table


def matches(values,table,family):
    for i in range(len(values)-2):
        key = (values[i],values[i+1],values[i+2])
        for banned,method,seed,code,test in table.get(key,()):
            if family==banned or i+3+len(test)>len(values):
                continue
            total = sum(key)
            for j,(lo,hi) in enumerate(test,i+3):
                total+=values[j]
                if values[j]<=0 or not lo<=total<=hi:
                    break
            else:
                yield method,seed,code,i


def raw_hits(raw, books, sample):
    table = prepare_table(books,sample)
    seeds = {r["seed"]:r for r in sample}
    for pin,fam,ends,stops,data in inputs(raw):
        values = data["letter"]
        for method,seed,code,offset in matches(values,table,fam):
            n = int(seeds[seed]["n"])
            steps = values[offset:offset+n+18]
            p,q,s,failure = books[code].read(method,steps)
            assert tuple(p[:n])==listnums(seeds[seed]["positions"])
            row = dict(seed=seed,code=code,n=n,method=method,source=pin,family=fam,start=offset+1)
            par,w,l = at("letter", offset, ends, stops)
            yield dict(**row,paragraph=par,word=w,letter=l,steps=string(steps),pi=string(p),lib=string(q),
                       extra=len(p)-n,stable=s-n,stop=failure)


def summary(rows,sample,out):
    counts = []
    totals = []
    for label,cases in (("seed",[s["seed"] for s in sample]),
                        ("code",sorted({s["code"] for s in sample})),("all",["new"])):
        for seed in cases:
            for method in METHODS:
                g = [r for r in rows if r["method"]==method and
                     (r[label]==seed if label!="all" else r["code"]!="known")]
                if label=="seed":
                    counts.append(dict(seed=seed,method=method,hits=len(g),digest=h("".join(
                        f'{x["source"]}:{x["start"]}\n' for x in g))))
                for size in (0,6,12,18):
                    def key(r):
                        return (r["seed"],listnums(r["pi"])[:r["n"]+size])
                    t = [r for r in g if r["extra"]>=size]
                    same = [r for r in t if r["stable"]>=size]
                    failed = Counter(r["stop"] for r in g if r["extra"]<size)
                    totals.append(dict(group=label,entry=seed,method=method,extra=size,hits=len(g),
                              fits=len(t),stable=len(same),distinct=len(set(map(key,t))),
                              stable_distinct=len(set(map(key,same))),proposals=len({r["seed"] for r in same}),
                              repeat=failed["repeat"],past=failed["past"],end=failed["end"],unknown=failed["unknown"]))
    save(out/"expected.csv",counts)
    save(out/"counts.csv",totals)


def scan(raw,volume,sample,out):
    books = catalogue(raw,volume)
    frozen = sorted(load(sample/"frozen.csv"),key=lambda r:int(r["seed"]))
    hits = sorted(raw_hits(raw,books,frozen),key=lambda r:(r["source"],r["start"],int(r["seed"]),r["method"]))
    for i,r in enumerate(hits,1):
        r["site"]=i
    out.mkdir()
    savezip(out/"sites.csv.gz",hits)
    summary(hits,frozen,out)


if __name__=="__main__":
    scan(*map(Path,sys.argv[1:]))
