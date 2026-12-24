"""Report post-selection votes separately from the original study."""
from pathlib import Path
import sys
from after import HERE, readzip, save, load
from first_grade import graded,apply_grade


def review(panel,out):
    cov,rows=graded(panel)
    out.mkdir()
    save(out/"coverage.csv",cov)
    save(out/"review.csv",rows)
    groups=[]
    for tag,a,n in sorted({(r["method"],r["arm"],r["more"]) for r in rows}):
        u=[r for r in rows if (r["method"],r["arm"],r["more"])==(tag,a,n)]
        g={r["digest"]:r for r in u}
        t=dict(kind=tag,arm=a,more=n,paths=len(u),distinct=len(g))
        for field in ("whole","tail"):
            t[field+"_clear"]=sum(apply_grade(r,field,"Y")for r in u)
            t[field+"_possible"]=sum(apply_grade(r,field,"YU")for r in u)
            t[field+"_one_clear"]=sum(any(r[field+str(i)]=="Y" for i in range(1,r["votes"]+1))for r in u)
        groups.append(t)
    save(out/"summary.csv",groups)
    if panel=="join":
        prev={(a["path"],a["arm"]):a for a in readzip(HERE/"first-agreement/items.csv.gz")}
        t=[]
        for a in rows:
            if a["method"]!="pair":continue
            b=prev[a["path"],a["arm"]]
            assert b["positions"]==a["positions"]
            t.append(dict(path=a["path"],order=a["arm"],six=b["earlier"],original=b["whole1"]+b["whole2"],
                     additional=a["whole1"]+a["whole2"],both=apply_grade(a,"whole","YU")))
        save(out/"paired.csv",t)


if __name__=="__main__":review(sys.argv[1],Path(sys.argv[2]))
