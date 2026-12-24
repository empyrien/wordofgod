"""Construct predeclared controls and masked readings of stable continuations."""
from collections import defaultdict, Counter
from itertools import permutations
from pathlib import Path
import sys
from after import HERE, h, load, save, savezip, readzip, listnums, string, phrase, inv, shuffled
from first_cards import pack
from land_scan import catalogue

NAMES = ("maize","silver","ember","lagoon","maple","pearl","plum","slate",
         "ochre","cobalt","glacier","jasper","coral","wheat","rowan","aspen")


def choose(lookup):
    groups = defaultdict(dict)
    for hit in readzip(lookup/"sites.csv.gz"):
        for m in (6,12):
            if int(hit["stable"])<m:
                continue
            n = int(hit["n"])
            extras = listnums(hit["pi"])[n:n+m]
            code,method,seed = hit["code"],hit["method"],hit["seed"]
            key = code,method,m
            item = groups[key].setdefault((seed, extras),dict(
                rank=h("/".join([code,method,seed,string(extras)])), r=hit,count=0))
            item["count"]+=1
    for k in sorted(groups):
        for i,x in enumerate(sorted(groups[k].values(),key=lambda a:a["rank"]),1):
            yield k[2],x,i<=40


def near(start,p):
    return sum(y==x+1 for x,y in zip((start,)+p,p))


def reorder(book,method,steps,n,m):
    """At each endpoint exactly the same letter or word has been reached."""
    dx = steps[:n]
    tests = []
    for j in range(n,n+m,6):
        chunk = steps[j:j+6]
        p,q,s,_ = book.read(method,dx+chunk)
        assert s==j+6
        positions = tuple(p[j:])
        desired = near(p[j-1],positions)
        eligible = []
        for perm in sorted(set(permutations(chunk))):
            t,_,stable,_ = book.read(method,dx+perm)
            if stable==j+6 and near(t[j-1],tuple(t[j:]))==desired:
                assert t[-1]==p[-1]
                eligible.append((sum(x==y for x,y in zip(t[j:],positions)),perm))
        changed,perm = min(eligible)
        if changed==6:
            perm=chunk
        tests.append(len(eligible))
        dx+=perm
    t,_,stable,_ = book.read(method,dx)
    assert stable==n+m and len(dx)==n+m
    return dx,tuple(t),tests


def paths(lookup,books):
    for i,(m,x,take) in enumerate(choose(lookup),1):
        r = x["r"]
        n = int(r["n"])
        book = books[r["code"]]
        steps = listnums(r["steps"])[:n+m]
        p = listnums(r["pi"])[:n+m]
        row = dict(path=i,code=r["code"],seed=r["seed"],n=n,method=r["method"],more=m,
                   first=r["site"],sites=x["count"],rank=x["rank"],review=int(take),
                   steps=string(steps),positions=string(p),rival_steps="",rival="",mix="",
                   permutations="",difference="",same_words="")
        if take:
            competitor,t,tests = reorder(book,r["method"],steps,n,m)
            assert t[:n]==p[:n] and t[-1]==p[-1]
            mix = p[:n]+shuffled(p[n:],f"landing-v1/{i}")
            row.update(rival_steps=string(competitor),rival=string(t),mix=string(mix),
                       permutations=string(tests),difference=sum(a!=b for a,b in zip(p,t)),
                       same_words=int(inv.normalize(phrase(book.w[0],p))==inv.normalize(phrase(book.w[0],t))))
        yield row


def samples(book,code,n,more,num,tag):
    length = n+more
    pool = len(book.w[0])-length+1
    for i in range(num):
        k = f"land-prose/{tag}/{code}/{n}/{more}/{i}"
        start = 1+int(h(k)[:8],16)%pool
        p = tuple(range(start,start+length))
        for arm,t in (("plain",p),("shuffle",shuffled(p,k))):
            yield dict(code=code,path=0,seed=0,n=n,method="-",more=more,
                       arm=arm,positions=string(t))


def build(raw,volume,sample,lookup,out,private):
    books = catalogue(raw,volume)
    words = {k:v.w[0] for k,v in books.items()}
    out.mkdir()
    private.mkdir(mode=0o700)
    frozen = load(sample/"frozen.csv")
    table = list(paths(lookup,books))
    savezip(out/"paths.csv.gz",table)
    a = []
    for r in frozen:
        a.append(dict(code=r["code"],path=0,seed=r["seed"],n=int(r["n"]),
                      method="-",more=0,arm="actual",positions=r["positions"]))
    for code,b in books.items():
        for n in (5,6):
            a.extend(samples(b,code,n,0,1,"opening"))
    pack(raw,a,2,("linden","marine"),out/"open",private/"open","land-open-v1",False,words)
    b = []
    for t in table:
        if not t["review"]:continue
        for arm,f in (("actual","positions"),("rival","rival"),("mix","mix")):
            b.append(dict(code=t["code"],path=t["path"],seed=t["seed"],n=t["n"],method=t["method"],
                          more=t["more"],arm=arm,positions=t[f]))
    sizes = Counter((r["code"],r["n"],r["more"]) for r in b if r["arm"]=="actual")
    for (code,n,m),count in sorted(sizes.items()):
        b.extend(samples(books[code],code,n,m,max(1,(count+11)//12),"long"))
    if b:
        k = min(len(NAMES),max(2, (2*len(b)+141)//142))
        if k%2==1:k+=1
        pack(raw,b,2,NAMES[:k],out/"long",private/"long","land-long-v1",True,words)
    print(len(a),len(b),len(table),sum(sizes.values()))


if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))
