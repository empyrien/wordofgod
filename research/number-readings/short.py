"""Follow the 58 short paths. None of these is a new independently predicted result."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
from itertools import permutations, accumulate
from collections import Counter
import sys
from continue_mass import bank
from reverse_next import aq_text,join_counts
from reverse import rawbook,coord,listnums,load,save,HERE,string,apply,complete
from positions import train,edges,score
from whole import direct


def main(root,out):
    z=load(HERE/"capacity/five-or-more.csv")
    mass,ids,codes,values=bank(root)
    target=aq_text(root)
    assert len(ids)==sum(len(target[t]) for t in range(3,191))
    jpaths=[]
    spaths=[]
    wanted={r["source"]for r in z}
    sources={k:(ends,w,v)for k,f,ends,w,v in rawbook(root)if k in wanted}
    need=set()
    series=[]
    for j,r in enumerate(z,1):
        ends,w,v=sources[r["source"]]
        start=int(r["word"])-1
        p,q,_=coord(w,ends,start,False)
        ref=dict(row=j,source=r["source"],start=start+1,paragraph=p,word=q)
        cursor=start
        stable=True
        steps=listnums(r["values"])
        path=listnums(r["positions"])
        assert tuple(v[start:start+len(steps)])==steps and tuple(accumulate(steps))==path
        for sec in (3,4,5):
            s=cursor
            if stable:got,cursor,why=apply(v,cursor,len(target[sec]),"sum")
            else:got,why=(),"prior_stop"
            if sec==3:assert got==path
            changes,copy=join_counts(got)
            spaths.append(dict(**ref,section=sec,instruction=s+1 if stable else "",
                 consumed=cursor-s,reason=why,positions=string(got),length=len(got),
                 new_joins=changes,longest_copy=copy,used=string(v[s:cursor])))
            stable=complete(why)and cursor<len(v)
        vals=v[start:start+38]
        far=direct(vals,len(ids))
        assert tuple(far[:len(path)])==path
        n=len(far)
        stop=("full" if n==38 else "source_end" if n==len(vals)
              else "unvalued" if vals[n]<=0 else "target_end")
        jpaths.append(dict(**ref,reason=stop,length=n,positions=string(far),
             next_index=start+n+1 if start+n<len(v)else "",values=string(vals[:n])))
        actual=tuple(ids[t-1]for t in path)
        # Count distinct number orders, retaining ties if different routes read the same words.
        alts=[tuple(ids[t-1]for t in accumulate(a))for a in sorted(set(permutations(steps)))]
        same=sorted(set(permutations(actual)))
        for seq in alts+same:need.update(edges(seq))
        series.append((ref,actual,alts,same))
    out.mkdir()
    save(out/"paragraphs.csv",spaths)
    save(out/"continuous.csv",jpaths)
    link=lru_cache(None)(train(root,codes,values,need))
    ranks=[]
    for ref,actual,alts,same in series:
        t=score(actual,link)
        r=dict(**ref,score=t)
        rates=[]
        for label,results in (("steps",alts),("words",same)):
            n=sum(score(ws,link)>=t for ws in results)
            assert 1<=n<=len(results)
            r[label+"_ge"]=n
            r[label+"_total"]=len(results)
            rates.append(Fraction(n,len(results)))
        r["worse"]=str(max(rates))
        ranks.append(r)
    save(out/"ranks.csv",ranks)
    print("Short readings",len(ranks),"lengths",Counter(r["length"]for r in jpaths))
    print("Row 32",ranks[31])
    print("Most unusual",min(ranks,key=lambda a:Fraction(a["worse"])))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
