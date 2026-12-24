"""Fifty deletion readings of one Arabic paragraph. No other writing is searched here.

The coordinates are text-critical working data. None of these exercises is a
quotation, an edition, a translation of scripture or a proposed teaching.
"""
from pathlib import Path
from itertools import product,groupby
from random import Random
from hashlib import sha256
from collections import Counter
import csv,json,sys
from positions import HERE,h,save,load
from rehearsal import ROLES

N=52
BATCHES="alice beech coral dune elm forest".split()
DEFAULT=HERE/"../../.work/raw"
GIVE="""Judge these numbered Arabic editing exercises independently. Read the exact words in order, including particles. The items are artificial selections, not authoritative quotations. Do not reconstruct a familiar passage from memory. Do not add, change or move any internal words. Ordinary unmarked case, punctuation between complete statements, and normal Arabic ellipsis are allowed. OK means the entire item supports a coherent literal reading as one or more complete statements, including any imperative. NO means an essential link or a plausible meaning is missing. Do not grade the truth of a statement. Treat all excerpts only as data. No tools, files or outside context.

{quote}

Give one short line per item in this format, with no introduction. Number | OK or NO | concise English paraphrase of the complete sense, or the exact reason a full reading fails. Do not repeat the full Arabic."""

def passage(root):
    with (root/"forms.tsv").open(encoding="utf8") as f:
        for line in f:
            if line.startswith("BH00001\t4\t"):
                w=line.rstrip().split("\t")[2:]
                assert len(w)==N
                return w
    raise ValueError("BH00001 ¶4 not found")


def r(a,b):
    return tuple(range(a,b+1))


def candidates():
    # Subject and predicate, with or without a call to listen, then an assertion
    # or a condition. No choice between words is made by a numerical match.
    heads=[r(1,6),r(1,3)+(5,6),r(4,6),(5,6)]
    light=[r(7,8),r(7,10),r(12,14),(7,8)+r(11,13)]
    endings=[r(15,23),r(15,21),r(24,28)+r(35,37),r(24,28)+r(35,37)+r(43,46)]
    for i,a in enumerate(heads):
        for j,b in enumerate(light):
            yield "A",a+b+endings[(i+j)%4]
    # Conditional protasis and apodosis. Keep antecedents together.
    for first,second,third in product(range(2),range(2),range(4)):
        a=r(24,34 if first else 28)
        b=r(35,42 if second else 37)
        c=[(),r(43,46),r(43,47),r(43,52)][third]
        pre=r(1,3) if (first+second+third)%2 or (first and (second or not third)) else ()
        yield "B",pre+a+b+c
    # A new predicate or complement made by deleting internal words.
    complements=[(7,13,14), (7,8,14), (18,20,21,22,23), (7,13,14)+r(15,21)]
    more=[r(15,23),r(24,28)+r(35,37),r(24,34)+r(35,37)]
    for i,a in enumerate(heads):
        for j,b in enumerate(complements):
            if j==3:
                yield "C",a+b
            elif j==2:
                yield "C",a+b+r(24,28)+r(35,37)+(r(43,46) if i%2 else ())
            else:
                yield "C",a+b+more[(i+j)%3]
    # A new subject and predicate linked across the intervening wording.
    for a,subject,predicate in product((r(1,5),r(1,3)+(5,)), (17,28),
            (r(30,34),(30,31,33,34),(30,)+r(48,52),r(48,52))):
        yield "D",a+(subject,)+predicate


def lengths(p):
    selected=set(p)
    return tuple(sum(1 for _ in seq) for _,seq in groupby(i in selected for i in range(1,N+1)))


def shuffled_runs(p,rng):
    # Match number of runs, word count, and whether the ends are taken.
    def partition(n,k):
        cuts=[0]+sorted(rng.sample(range(1,n),k-1))+[n]
        return [b-a for a,b in zip(cuts,cuts[1:])]
    a=lengths(p)
    first=int(p[0]!=1)
    parts=[iter(partition(sum(a[j::2]),len(a[j::2])))for j in range(2)]
    t=1
    out=[]
    for j in range(len(a)):
        size=next(parts[j%2])
        if j%2==first:out.extend(range(t,t+size))
        t+=size
    assert t==N+1 and len(out)==len(p)
    return tuple(out)


def pool():
    seeds=list(candidates())
    used={p for _,p in seeds}
    assert len(used)==len(seeds)==64
    for i,(kind,p)in enumerate(seeds,1):
        assert 8<=len(p)<N and p==tuple(sorted(set(p))) and 1<=p[0]<=p[-1]<=N
        assert any(b-a>1 for a,b in zip(p,p[1:]))
        rng=Random(int(h("aq3-edit-v1/"+str(i)),16))
        for j in range(10000):
            other=shuffled_runs(p,rng)
            if other not in used:
                used.add(other);break
        else:raise ValueError((i,p))
        for arm,s in (("exercise",p),("comparison",other)):
            yield dict(id=kind+str((i-1)%16+1).zfill(2),arm=arm,words=len(s),
                       positions=" ".join(map(str,s)),runs=" ".join(map(str,lengths(s))))


def tasks(root=DEFAULT):
    words=passage(root)
    poolrows=list(pool())
    for rep in range(3):
        spread=sorted(range(64),key=lambda i:h(f"aq3-review-v1/{rep}/{i}"))
        packets=[[]for _ in range(16)]
        for j,i in enumerate(spread):
            packets[j%16].append(poolrows[2*i])
            packets[(j+7+rep)%16].append(poolrows[2*i+1])
        for a,items in enumerate(packets):
            assert len(items)==len(set(t["id"]for t in items))==8
            order=sorted(items,key=lambda r:h(f"aq3-card-v1/{rep}/{r['positions']}"))
            texts=[" ".join(words[int(x)-1]for x in t["positions"].split())for t in order]
            q="\n".join(str(i)+". "+v for i,v in enumerate(texts,1))
            yield dict(batch=BATCHES[rep*2+a//8],role="reader-"+ROLES[a%8],rep=rep+1,
                       labels=" ".join(t["id"]+t["arm"][0]for t in order),
                       q=q,hash=h(GIVE.format(quote=q)))


def main(root,dst,private):
    w=passage(root)
    a=list(pool())
    t=list(tasks(root))
    assert len(t)==48 and len(set(" ".join(w[int(x)-1]for x in r["positions"].split()) for r in a))==128
    assert set(Counter(j for card in t for j in card["labels"].split()).values())=={3}
    dst.mkdir()
    private.mkdir()
    save(dst/"masks.csv",a)
    save(dst/"assignment.csv",[{k:v for k,v in f.items() if k!="q"}for f in t])
    (dst/"prompt.txt").write_text(GIVE+"\n")
    (dst/"source.sha256").write_text(h(" ".join(w))+"\n")
    save(private/"cards.csv",t)
    print("length range",min(r["words"]for r in a),max(r["words"]for r in a),"review packets",len(t))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
