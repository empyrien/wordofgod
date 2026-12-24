"""Preserve every repeat decision, with one count per distinct sequence of positions."""
from pathlib import Path
from collections import Counter
import sys
from after import save
from first_grade import graded


def assess(root):
    cov,rows=graded("close")
    root.mkdir()
    save(root/"coverage.csv",cov)
    save(root/"review.csv",rows)
    table=[]
    for n,k in sorted({(r["more"],r["arm"])for r in rows}):
        group=[r for r in rows if r["more"]==n and r["arm"]==k]
        unique={(r["code"],r["positions"]):r for r in group}
        c=Counter(x["whole1"]+x["whole2"]for x in unique.values())
        a=dict(more=n,arm=k,rows=len(group),paths=len(unique),texts=len({r["digest"]for r in group}),
               both_clear=c["YY"],both_possible=sum(z for w,z in c.items()if "N"not in w))
        table.append(a)
    save(root/"summary.csv",table)


if __name__=="__main__":assess(Path(sys.argv[1]))
