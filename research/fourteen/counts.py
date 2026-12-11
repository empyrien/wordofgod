"""Reconstruct the stroke and point counts and measure inverse-abjad ambiguity."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
from addresses import ADDRESSES, SNAPSHOT, records, normalize, paragraphs

# Project spelling policy, copied explicitly to avoid Python's 'test' package.
ABC="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES=dict(zip(ABC, (*range(1,10),*range(10,100,10),*range(100,1000,100),1000)))
FOLD=str.maketrans("پچژگةؤئء","بجزكهويا")

@lru_cache(maxsize=250000)
def abjad(word):
    try:
        return sum(VALUES[c] for c in word.translate(FOLD))
    except KeyError:
        return None

def inventory(nums):
    digits="".join(map(str,nums))
    return dict(count=len(nums),ones=digits.count("1"),zeros=digits.count("0"),digits=len(digits))

def arithmetic():
    values=[1,10,100,1000]
    full=sorted(sum(s) for n in range(1,5) for s in combinations(values,n))
    assert full[1:]==ADDRESSES
    omission={str(v):inventory([x for x in full if x!=v]) for v in full}
    assert [k for k,r in omission.items() if (r['ones'],r['zeros'])==(31,17)]==['1']
    names="حب هو ديموم عال علي اعلي مظلل".split()
    assert list(map(abjad,names))==full[1:8]
    alternatives="هاد مليك ضاد عظم اعظم مغني ظهور باب ظاهر بابظاهر الف المظلل المستغيث مستغيث متكبر المتكبر المصركهيعطسحقن ال".split()
    table={}
    for capname in ["المستغيث","مستغيث"]:
        cap=abjad(capname)
        rows=[]
        for d in range(1,10):
            forms=[n*d for n in full if d*n<=cap]
            rows.append(dict(digit=d,terms=forms,digit_sum=sum(int(c) for n in forms for c in str(n))))
        table[capname]=dict(limit=cap,rows=rows,total=28+58+sum(r['digit_sum'] for r in rows))
    return dict(places=values,full=inventory(full),fourteen=inventory(full[1:]),
                stages=[dict(number=n,**inventory([n])) for n in full[1:]],
                seven_then_seven=[inventory(full[1:8]),inventory(full[8:])],
                omissions=omission,seven_names=names,
                values={s:abjad(s) for s in names+alternatives},table=table,
                simple_products=[values[0]*values[3],values[2]*values[1]],
                single_subtraction=1000-7,casting_out_sevens=1000%7,
                one_pair_then_sum_residue=(2*1000)%7)

def measure(folder):
    # Count original normalized token types. No lemmatization or frequency filter.
    vocab={cat:{n:Counter() for n in ADDRESSES} for cat in ("BB","BH")}
    citation={}
    named_seven=[]
    for pin,meta,raw in records(folder):
        rows=paragraphs(raw)
        if pin=="BB00067":
            names=normalize(rows[16]).split("اعني ",1)[1].split(" و اذا",1)[0].split(" و ")
            named_seven=names
        if pin=="BB00011":
            names=normalize(rows[46]).split("فصل اللهم علي ",1)[1].split(" اخر مراتب",1)[0]
            parts=names.replace(" في مقام العشرات ثم علي "," و").split(" و")
            assert len(parts)==14
            series=normalize(rows[48]).split("ثم بارفعيتك ",1)[1].split(" وما قد احصيت",1)[0]
            epithets=["بارفعيتك"]+[x for x in series.split() if x!="و"]
            assert all(x.endswith("يتك") for x in epithets)
            citation=dict(paragraph_47_people=parts,paragraph_49_count_including_bracket=len(epithets),
                          bracketed=epithets[10],paragraph_49_count_without_bracket=len(epithets)-1)
        for p in rows:
            lookup=vocab[pin[:2]]
            for word in normalize(p).split():
                value=abjad(word)
                if value in lookup:
                    lookup[value][word]+=1
    distinct=list(dict.fromkeys(t.split()[0] for t in citation["paragraph_47_people"]))
    assert len(distinct)==7
    assert [w.removeprefix("ال") for w in distinct]==[w.removeprefix("ال") for w in named_seven]
    citation.update(distinct_in_order=distinct, BB00067_paragraph_17=named_seven)
    data=arithmetic()
    check=data["seven_names"]+["ظهور"]
    for cat,groups in vocab.items():
        data[cat]=[dict(value=n,types=len(groups[n]),tokens=sum(groups[n].values()),
                        top=groups[n].most_common(2),
                        examples={w:groups[n][w] for w in check if abjad(w)==n}) for n in ADDRESSES]
    return dict(commit=SNAPSHOT["commit"],prayer=citation,**data)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(measure(a.collection),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
