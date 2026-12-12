"""Association of a named letter with the attribute preceding a relative pronoun."""
from prayers import Path, sys, records, normalize, paragraphs, LETTERS, save
from affirmation import AFFIRM, NEGATE
from collections import Counter


def pairs(raw,token):
    for number,p in enumerate(paragraphs(raw),1):
        w=normalize(p).split()
        mark=next((i for i,x in enumerate(w[:-1]) if x==token and w[i+1] in LETTERS),None)
        if mark is None:continue
        at=next((i for i in range(mark) if w[i] in ("التي","الذي")),None)
        attr=w[at-1] if at else ""
        reference=LETTERS[w[mark+1]]
        pred=attr[1:2]
        yield dict(p=number,marker=mark+1,name=w[mark+1],letter=reference,attribute=attr,
                   prediction=pred,hit=pred==reference)


def study(folder):
    data={}
    for pin,_,raw in records(folder):
        g="prayers" if pin.startswith("BB") and int(pin[2:]) in AFFIRM|NEGATE|{681} else pin[:2]
        for key in ("ذات","حرف"):
            allrows=list(pairs(raw,key))
            for label,rows in [(g,allrows)]+([("first28",allrows[:28])] if g=="prayers" and key=="ذات" else []):
                group=data.setdefault(key,{}).setdefault(label,dict(records={},trials=0,attempted=0,correct=0))
                if rows:
                    group["records"][pin]=rows
                    group["trials"]+=len(rows)
                    group["attempted"]+=sum(bool(x["prediction"]) for x in rows)
                    group["correct"]+=sum(x["hit"] for x in rows)
    for key,groups in data.items():
        for k,g in groups.items():
            g["record_count"]=len(g["records"])
            print(key,k,{n:x for n,x in g.items() if n!="records"})
    return data


if __name__=="__main__":
    save("attributes.json",study(Path(sys.argv[1])))
