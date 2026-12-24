"""Repeat the exact search using the twelve frequent whole-word step sizes."""
from pathlib import Path
import sys
from first_select import gaps
from first_scan import collect, summaries
from after import save, load, savezip, listnums
from whole_select import ALLOWED


def requests(folder):
    meta={a["code"]:a for a in load(folder/"targets.csv")}
    for x in load(folder/"frozen.csv"):
        if int(x["n"])==16:continue
        a=meta[x["code"]]
        for arm in ("actual","other"):
            p=listnums(x[arm]);q=gaps(p)
            assert set(q)<=set(ALLOWED)
            assert listnums(x["steps"if arm=="actual"else "reordered"])==q
            yield dict(id=int(x["id"]),code=x["code"],arm=arm,n=len(p),start=p[-1],words=360,
                   size=int(a["available"]),target=a["target"],q=bytes(q))


def main(raw,folder,out):
    req=list(requests(folder));out.mkdir()
    hits,totals=collect(raw,req,("word",))
    rows,paths,audit=summaries(req,hits,totals,("word",))
    save(out/"counts.csv",rows);save(out/"expected.csv",audit)
    if hits:savezip(out/"locations.csv.gz",hits)
    if paths:savezip(out/"paths.csv.gz",paths)
    for n in (3,4,6):
        for arm in ("actual","other"):
            a=[r for r in rows if r["n"]==n and r["arm"]==arm]
            print(n,arm,len(a),sum(r["hits"]>0 for r in a),
                  *(sum(r[k]for r in a)for k in ("hits","plus6","distinct6","distinct12")))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
