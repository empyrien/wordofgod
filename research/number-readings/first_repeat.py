"""Ask for a fresh grammatical judgment for both orders whenever either received Y or U."""
from pathlib import Path
import sys
from after import HERE,h,load,readzip,save,savezip
from first_grade import graded,apply_grade
from first_cards import destinations,pack
from first_continue import extras
from after_review import responses

LABELS={"next":["birchleaf","rose"],"more":["sageleaf","moss"]}


def select(panel):
    _,rows=graded(panel)
    ids={a["path"]for a in rows if a["arm"]in ("actual","rival")and a["whole1"]!="N"}
    return [{k:v for k,v in a.items()if k in ("code","seed","n","more","path","method","arm","positions")}
            for a in rows if a["arm"]in ("actual","rival")and a["path"] in ids]


def repeat(raw,which,out,private):
    chosen=select(which)
    codes=destinations(raw)
    extras(chosen,codes,4,"again-after-steps/"+which)
    pack(raw,chosen,1,LABELS[which],out,private,"after-steps-v1/"+which,True)


if __name__=="__main__":repeat(Path(sys.argv[1]),sys.argv[2],*map(Path,sys.argv[3:]))
