"""Compare the independently counted 96 with the 24 frozen positions.
python3 -B ink_alignment.py NEW_FOLDER
"""
from collections import Counter
from pathlib import Path
import sys,csv
from stem_crossing import PAST,KIND,profile,read,save
from assimilation import vi,viii,all_positions,conditions

def load(path,case=""):
    with Path(path+".csv").open(encoding="utf8")as f:
        return [x for x in csv.DictReader(f)if not case or x["source"]==case]


def long(replies,strict):
    keys=("clear","sure1","sure2")if strict else("word","next1","next2")
    seq=[]
    for j in range(1,97):
        r=[[s[w]for w in keys]for s in replies if int(s["item"])==j]
        assert len(r)==4
        seq.append({**read(r,False,3),**conditions(r,3)})
    return seq


def short(form):
    return [dict(head=x["subject"],both=x["stem"],eighth=x["stem"],sixth=x["stem"])for x in load("stems/links",form)]


def run(dest):
    dest.mkdir()
    m=load("ink-check/readings")
    assert len(m)==96
    readers=load("ink-check/detail")
    u=load("stems/long","print")
    p=load("stems/long","PI")
    allrows=[];tally=[];pairs=[];positions=[];scores=[]
    for strict,ms in enumerate(("ink","firm")):
        a=long(readers,strict)
        assert all(z["head"]==y["clear" if strict else "word"]for z,y in zip(a,m))
        for x,y,r,w in zip(a,m,u,p):
            positions.append(dict(source=ms,item=y["item"],page=y["leaf"],line=y["line"],printed=r["head"],
                                  PI=w["head"],**x))
        print(ms,"full list",Counter("unresolved"if not x["head"]else "agreed"if x["head"]==r["head"]else "different" for x,r in zip(a,u)))
        for case in ("print","certain","PI","Ocean"):
            name=case+"-"+ms
            first=short(case)
            out,stats=profile(name,first,a)
            allrows.extend(out)
            tally.extend(stats)
            _,rows=all_positions(name,first,a)
            pairs.extend(rows)
            for key in ("head","both","eighth","sixth","new"):
                cols=rows if key=="new"else out
                candidates=[int(y[key+"_unique"]or 0)for y in cols]
                agree=sum(x==y and y!=0 for x,y in zip(candidates,PAST))
                scores.append(dict(a=case,b=ms,kind=key,matched=sum(map(bool,candidates)),right_place=agree,
                             different_place=sum(x!=y and x!=0 for x,y in zip(candidates,PAST)),
                             expected=19,missing=" ".join(str(i+1)for i,(x,y)in enumerate(zip(candidates,PAST))if y and x!=y)))
            print(case,ms,[z["right_place"]for z in scores[-5:]])
    for f,z in [("links",allrows),("order",tally),("forms",pairs),("words",positions),("summary",scores)]:
        save(dest,f,z)


if __name__=="__main__":
    run(Path(sys.argv[1]))
