"""Find all strict letter routes to the very next occurrence of the opening word."""
from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys
from after import save, savezip, load, listnums, string, inv, HERE, h, phrase
from first_scan import inputs, at
from land_scan import prepare_table, matches
from return_select import groups, WORD


def span_tests(info, books):
    allowed={}
    for code,b in books.items():
        j=info[code]["next"]
        end=info[code]["final_letter"]
        assert b.v[0][0]==b.v[0][j-1]==WORD and WORD not in b.v[0][1:j-1]
        for k in range(end-len(WORD)+1,end+1):
            allowed.setdefault(k,[]).append(code)
    return allowed


def exact17(v, family, targets, books, info):
    """Only a 17-letter sum ending in the marked interval can be a match."""
    sums=[0]+list(accumulate(v))
    for i in range(len(v)-16):
        if not 0<v[i]<=len(WORD):continue
        stop=sums[i+17]-sums[i]
        for c in targets.get(stop,()):
            b=books[c]
            if family==b.pin:continue
            steps=tuple(v[i:i+17])
            p,q,t,_=b.read("letter",steps)
            if t!=17:continue
            assert p[0]==1 and p[-1]==info[c]["next"]
            yield i,c,p


def classify(book,stop,steps):
    p,_,t,why=book.read("letter",steps)
    assert t>=5 and p[0]==1 and p[4]<=12 and p[4]<stop
    for n,u in enumerate(p,1):
        if u>stop:return "past_marker",n
        if u==stop:
            return ("early" if n<11 else "primary" if n==17 else "secondary"), n
    return ("late" if t==23 else why),t


def run(raw,sample,out):
    a=groups(raw)
    books={r["code"]:b for r,b in a}
    info={r["code"]:r for r,b in a}
    targets=span_tests(info,books)
    frozen=load(sample/"frozen.csv")
    lookup={(r["code"],listnums(r["positions"])):r["seed"] for r in frozen}
    assert len(lookup)==len(frozen)
    table=prepare_table(books,frozen)
    for triple,rows in list(table.items()):
        table[triple]=[r for r in rows if r[1]=="letter"]
    outcomes=Counter()
    editor=[]
    starts=[]
    def record(code,k,seed,source,family,v,i,n,ends,stops):
        p=list(books[code].read("letter",v[i:i+n])[0])
        assert len(p)==n and p[-1]==info[code]["next"]
        par,word,letter=at("letter",i,ends,stops)
        return dict(code=code,kind=k,seed=seed,source=source,family=family,start=i+1,
                    paragraph=par,word=word,letter=letter,length=n,
                    steps=string(v[i:i+n]),positions=string(p),next6=string(v[i+n:i+n+6]))
    counts=Counter()
    for pin,fam,ends,stops,data in inputs(raw):
        v=data["letter"]
        counts["records"]+=1
        counts["letters"]+=len(v)
        for method,seed,c,i in matches(v,table,fam):
            assert method=="letter"
            status,n=classify(books[c],info[c]["next"],v[i:i+23])
            outcomes[seed,status]+=1
            if status in ("primary","secondary"):
                editor.append(record(c,status,seed,pin,fam,v,i,n,ends,stops))
        for i,c,p in exact17(v,fam,targets,books,info):
            seed=lookup.get((c,tuple(p[:5])),"")
            starts.append(record(c,"primary" if seed else "free",seed,pin,fam,v,i,17,ends,stops))
    def order(r):return r["code"],r["source"],r["start"]
    assert sorted([r for r in editor if r["kind"]=="primary"],key=order)==sorted(
                  [r for r in starts if r["kind"]=="primary"],key=order)
    rows=sorted(starts+[r for r in editor if r["kind"]=="secondary"],key=order)
    seen=set()
    for j,row in enumerate(rows,1):
        key=order(row)
        assert key not in seen
        seen.add(key)
        row["site"]=j
    out.mkdir()
    savezip(out/"sites.csv.gz",rows)
    columns=("primary","secondary","past_marker","early","repeat","past","end","unknown","late")
    assert all(status in columns for seed,status in outcomes)
    cols=["code","seed","origins",*columns]
    crows=[]
    for r in frozen:
        g={k:outcomes[r["seed"],k] for k in columns}
        crows.append(dict(code=r["code"],seed=r["seed"],origins=sum(g.values()),**g))
    save(out/"proposals.csv",crows,cols)
    calcs=[]
    for code in ["all"]+sorted(books):
        for tag in ("primary","secondary","free"):
            g=[r for r in rows if (r["code"]==code or code=="all") and r["kind"]==tag]
            digest=sha256()
            for t in g:
                digest.update(f'{t["code"]}:{t["source"]}:{t["start"]}:{t["length"]}\n'.encode())
            calcs.append(dict(code=code,kind=tag,occurrences=len(g),
                              distinct=len({(r["code"],r["positions"]) for r in g}),
                              records=len({r["source"] for r in g}),
                              digest=digest.hexdigest()))
    save(out/"counts.csv",calcs)
    save(out/"coverage.csv",[dict(counts)])


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
