"""Display an unabridged *selection* in its paragraph and the next steps if they fit."""
from positions import h,HERE,load
from library import volume,phrase,listnums,SLOTS,selections
from pathlib import Path
from neighbors import lists
import sys


def main(src,requests):
    book=dict(volume(src))
    j={r["anchor"]:r for r in load(HERE/"library/openings.csv")}
    if not requests:
        print("Supply one or more Library paragraph anchors or 'revisit'.")
        return
    if requests==["revisit"]:
        requests=[r["anchor"]for r in load(HERE/"library-review/revisit.csv")]
        if not requests:print("There are no selected twelve-word passages graded clear or uncertain.")
    for x in requests:
        row=j[x]
        sec,num,w=book[x]
        pos=listnums(row["all_positions"])
        assert h(phrase(w,pos))==row["digest"]
        print(sec,num,"https://www.bahai.org/r/"+x,"length",len(w))
        print("first six",phrase(w,pos[:6]))
        print("second six",phrase(w,pos[6:12]))
        print("next six available",phrase(w,pos[12:18]))
        print("remainder",phrase(w,pos[18:]))
        for i in pos:
            print(i," ".join(w[max(0,i-4):i-1]),"[",w[i-1],"]"," ".join(w[i:i+3]))
        if len(pos)>=12:
            for arm,p in selections(x,w).items():
                print(arm,phrase(w,p))
            for name,p in lists().items():
                print(name,phrase(w,p+pos[12:18]))


if __name__=="__main__":main(Path(sys.argv[1]),sys.argv[2:])
