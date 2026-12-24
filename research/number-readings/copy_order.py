"""Descriptive controls for the second and third paragraphs after all true matches."""
from pathlib import Path
from random import Random
from collections import Counter
from functools import lru_cache
import sys

from positions import load,save,lex,corpus,train,edges,score,h,HERE
from reverse import listnums,string
from reverse_next import join_counts


def main(root,dst):
    codes,values=lex(root)
    b,=list(corpus(root,values,lambda t:t=="BH00001"))
    need=set();tests=[]
    for r in load(HERE/"reverse-results/continuations.csv"):
        a=listnums(r["positions"])
        key="/".join(r[k]for k in ("method","label","source","match_start","section"))
        if r["valid"]!="1"or len(a)<4:
            tests.append((key,r,[],[]));continue
        para=int(r["section"])
        start=b.ends[para-1]
        def seq(p):return tuple(b.words[start+i-1] for i in p)
        actual=seq(a)
        need.update(edges(actual))
        rng=Random(int(h("copies-v1/"+key),16))
        orders=[]
        for trial in range(999):
            o=list(a)
            rng.shuffle(o)
            need.update(edges(seq(o)))
            orders.append((o,seq(o)))
        tests.append((key,r,actual,orders))
    link=lru_cache(None)(train(root,codes,values,need))
    rows=[]
    for key,r,actual,orders in tests:
        x=dict(case=key,review=r["review"],valid=r["valid"],size=r["selected"],joins=r["new_joins"],
            score="",at_least="",draws="",shuffled="")
        if orders:
            q=score(actual,link)
            x.update(score=q,at_least=sum(score(a,link)>=q for _,a in orders),draws=len(orders),
                     shuffled=string(orders[0][0]))
        rows.append(x)
    save(dst/"copy-orders.csv",rows)
    print("Scored cases",Counter((x["case"].split("/")[1][-1],int(x["joins"])>0)
                                  for x in rows if x["draws"]))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
