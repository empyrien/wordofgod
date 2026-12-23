"""Cross-check the compact representation against the last complete stored-block implementation.

Run in this folder with a path to the unmodified fifth_runs.py from bdc26b4e.
This script uses invented documents only.
"""
import sys,json,hashlib,random
from pathlib import Path
from collections import Counter
from importlib.util import spec_from_file_location,module_from_spec

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import check_counts as cc
import check_base as cb
import fifth_runs as runs
import fifth_invented as gen


def exercise(seed):
    # Independent mixtures of long repeats and short interrupted or shared quotations.
    g=random.Random(seed)
    words=cb.new(100)
    seqs=[g.choices(words[:k],k=g.randrange(6,34))for k in [2,6,12,20,80]]
    data=[]
    for i in range(6):
        doc=[]
        for _ in range(7):
            sub=list(g.choice(seqs))
            if g.randrange(2):
                doc+=[cb.SAID]
            for _ in range(g.randrange(4)):
                where=g.randrange(len(sub))
                what=g.choice([cb.SAID,"و",g.choice(words)])
                if g.randrange(2):
                    sub.insert(where,what)
                else:
                    sub[where]=what
            doc+=sub
        data.append(gen.record("BB%05d"%(i+1),doc,work="W%02d"%max(1,i)))
    return data


def main(f):
    name="prior_block_method"
    spec=spec_from_file_location(name,f)
    old=module_from_spec(spec)
    spec.loader.exec_module(old)
    print("Previous source",hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
    print("Revised source",hashlib.sha256(Path(runs.__file__).read_bytes()).hexdigest(),flush=True)
    counts=Counter()
    diffs=Counter()
    sample={}
    for seed in range(100):
        docs=exercise(seed) if seed<80 else cc.verse_library(47000+seed)
        st=cb.study(*docs)
        before,after=old.Runs(st),runs.Runs(st)
        n=len(st.t.works)
        pairs=[(i,j) for j in range(n) for i in reversed(range(n)) if i!=j]
        def check(key,x,y):
            counts[key]+=1
            if x!=y:
                diffs[key]+=1
                sample.setdefault(key,(seed,str(x)[:75],str(y)[:75]))
        for i,j in pairs:
            for method in ("unannounced","further","loosely"):
                x=getattr(before,method)(i,j)
                y=getattr(after,method)(i,j)
                if method=="loosely":
                    x,y=(cc.joined(list(v))for v in (x,y))
                check(method,x,y)
        check("quotations",before.quotations(),after.quotations())
        check("versions",before.versions,after.versions)
    print("Questions",dict(counts))
    print("Differences",dict(diffs),sample)
    if diffs:
        raise SystemExit(1)


if __name__=="__main__":
    main(Path(sys.argv[1]))
