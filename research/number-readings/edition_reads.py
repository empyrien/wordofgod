"""Unmask the supplementary reference sheet only after sealing the analyst's marks."""
from editions import (HERE,load,save,targets,masked,Path,Counter,sys)


def show(root,html,dst,out):
    data,_=targets(root,html)
    info=load(dst/"paths.csv")
    rows={}
    for k in ("inventory","reference"):
        rows[k]=[dict(q,section=int(q["section"]),valid=int(q["valid"]))for q in info if q["edition"]==k]
    z=masked(data,rows)
    marks=load(HERE/"edition-marks.csv")
    notes={int(q["item"]):q["decision"] for q in marks}
    assert len(z)==432 and len(notes)==len(marks)==40
    for x in z:
        x.pop("text")
        x["decision"]=notes.get(x["item"],"no")
    save(out,z)
    print(Counter((r["arm"],r["decision"])for r in z))


if __name__=="__main__":show(*map(Path,sys.argv[1:]))
