"""Compare reversal locations on lists preselected in position_lists.py.
python3 -B position_transfer.py LOCAL_LIST_FOLDER NEW_DIRECTORY
"""
from pathlib import Path
from fractions import Fraction as F
import sys,hashlib,json
from positional import parts,conv,mean,assess,write

def run(base,dest):
    f=base/"lists.jsonl"
    digest=(Path("position-runs")/"sha256.txt").read_text().strip()
    assert digest==hashlib.sha256(f.read_bytes()).hexdigest()
    cases=[json.loads(r)for r in f.read_text().splitlines()]
    dest.mkdir()
    tests=[];pairs=[];scores=[];distributions=[]
    for rule in ("main","wide"):
        for author in ("BB","BH"):
            rows=[z for z in cases if z[rule]and z["pin"][:2]==author and not z["discovery"]]
            assert len(rows)==len({z["family"] for z in rows})
            perm=rotate=[F(1)]
            k=nq=pt=ms=0
            families=[]
            for z in rows:
                words=z["words"]
                info=assess(words)
                loc,d,M,hits,a,b,shifts=parts(words)
                perm=conv(perm,a)
                rotate=conv(rotate,b)
                k+=len(hits)
                nq+=int(bool(d) and bool(M))
                pt+=len(d)
                ms+=len(M)
                label=dict(rule=rule,id=z["id"],pin=z["pin"],family=z["family"],anchor=z["anchor"])
                if hits:families.append(z["family"])
                for i,j in sorted(d):
                    p,q=z["coords"][i]
                    r,s=z["coords"][j]
                    pairs.append(dict(**label,word=words[i],first=i+1,second=j+1,paragraph=p,number=q,
                                      other_paragraph=r,other_number=s,hit=int((i,j)in M)))
                scores.append(dict(**label,**info))
            upper=sum(perm[k:],F(0))
            turns=sum(rotate[k:],F(0))
            for name,p in [("uniform",perm),("rotations",rotate)]:
                assert sum(p)==1 and min(p)>=0
                for t,u in enumerate(p):
                    distributions.append(dict(rule=rule,author=author,model=name,k=t,
                                              numerator=u.numerator,denominator=u.denominator,p=float(u)))
            tests.append(dict(rule=rule,author=author,families=len(rows),some_opportunity=nq,
                              doubles=pt,reverse_positions=ms,successes=k,contributors=len(families),
                              uniform_mean=float(mean(perm)),uniform_p=float(upper),
                              turns_mean=float(mean(rotate)),turns_p=float(turns),
                              passes=int(len(families)>=2 and max(upper,turns)<=F(1,40)),
                              contributing_families=" ".join(families)))
    write(dest,"controls",distributions)
    write(dest,"lists",scores)
    write(dest,"doubles",pairs)
    write(dest,"tests",tests)
    for x in tests:print(*x.values())
    for z in pairs:
        if z["hit"]or z["pin"].startswith("BH"):print(*z.values())


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
