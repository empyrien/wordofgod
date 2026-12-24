"""Separate bilingual opinion on the two short clauses and their continuations."""
from pathlib import Path
import sys
from after import HERE, readzip, h, listnums, save, phrase
from first_opus import TASK
from first_cards import destinations


def compose(raw,out,private):
    w=destinations(raw)
    a=readzip(HERE/"first-join/items.csv.gz")
    sel={}
    for x in a:
        if x["method"]=="same9"and x["path"]=="125" and int(x["more"])<=18 or x["method"]=="persian":
            sel[x["digest"]]=x
    for lab in ("order0","order6"):
        options=sorted((x for x in a if x["method"]==lab and x["arm"]=="order"),key=lambda x:h("control/"+x["digest"]))
        for x in options[:2]:sel[x["digest"]]=x
    for lang in ("ar1","fa2"):
        for n in ("6","12","18"):
            for arm in ("plain","shuffle"):
                x=next(r for r in a if r["code"]==lang and r["arm"]==arm and r["more"]==n and r["n"]=="4")
                sel[x["digest"]]=x
    out.mkdir();private.mkdir(mode=0o700)
    body=TASK+"\n"
    key=[]
    for i,d in enumerate(sorted(sel,key=lambda q:h("mixed-interpreters-v1/"+q)),1):
        x=sel[d];z=phrase(w[x["code"]],listnums(x["positions"]))
        body+=str(i)+" "+z+"\n"
        key.append(dict(item=i,**x))
    (out/"instructions.txt").write_text(TASK)
    (private/"inkwell.txt").write_text(body)
    save(out/"key.csv",key)
    save(out/"packets.csv",[dict(reader="inkwell",items=len(sel),digest=h(body))])


if __name__=="__main__":compose(*map(Path,sys.argv[1:]))
