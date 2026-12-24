"""Freeze opening ranks without evaluating the second half."""
from positions import load,save,HERE,METHODS,SLOTS
import sys
from pathlib import Path


def main(d):
    a=load(d/"census.csv")
    b=load(d/"shortlist.csv")
    assert len(a)==200*8*2 and len(b)==200*8*4
    ranks=[]
    for m in METHODS:
        for slot in SLOTS:
            z=[r for r in b if r["method"]==m and r["slot"]==slot]
            assert [int(r["order"])for r in z]==list(range(200))
            q=[int(r["opening_score"]) for r in z if r["opening_score"]]
            lead=z[0]["opening_score"]
            rank=sum(e>=int(lead) for e in q) if lead else ""
            u=dict(z[0])
            u.pop("order")
            ranks.append(dict(**u,rank_including_ties=rank,orders_with_entry=len(q)))
    save(d/"opening-ranks.csv",ranks)
    for field in ("attempted","reached12","reached24","eligible"):
        print(field,sum(int(x[field])for x in a if x["order"]=="0"))


if __name__=="__main__":
    main(Path(sys.argv[1]))
