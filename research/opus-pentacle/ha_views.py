"""Render seventeen fresh, independent sets of three excerpts for ha-check.md.

Use the macOS environment in line-views.py. The images stay local.
"""
from pathlib import Path
from random import Random
from runpy import run_path
import argparse
import csv
import logging

HERE=Path(__file__).resolve().parent
helpers=run_path(str(HERE/"line-views.py"))
digest,window=helpers["digest"],helpers["window"]
SESSIONS="AL AM AN AO AP AQ AR AS AT AU AV AW AX AY AZ BA BB".split()
SEED=95278117


def main(scans,out):
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    with (HERE/"ha-pages.csv").open(encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==3*len(SESSIONS)
    rng=Random(SEED)
    out.mkdir(parents=True,exist_ok=False)
    answer=[]
    for code in SESSIONS:
        chosen=[r for r in rows if r["session"]==code]
        assert len(chosen)==3 and len({r["file"] for r in chosen})==3
        rng.shuffle(chosen)
        batch=out/code
        batch.mkdir()
        prompt=[(HERE/"line-instructions.txt").read_text(encoding="utf8").strip()]
        for i,r in enumerate(chosen,1):
            name=f"{rng.getrandbits(36):09x}"
            dest=batch/(name+".png")
            window(r,scans,dest)
            prompt.append(dest.name)
            answer.append([code,i,name,r["file"],r["passage"],digest(dest)])
        (out/(code+".txt")).write_text("\n".join(prompt)+"\n",encoding="utf8")
    assert len({r[2] for r in answer})==len(answer)==len(rows)
    with (out/"ha-views.csv").open("w",encoding="utf8",newline="") as f:
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow("session order id source passage sha256".split())
        wr.writerows(answer)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scans",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    main(args.scans,args.out)
