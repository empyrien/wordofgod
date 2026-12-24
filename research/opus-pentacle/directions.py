"""Reproduce paired-directions.md, without imputing a missing word.
python3 -B directions.py WORK_DIRECTORY NEW_DIR
"""
from pathlib import Path
import csv,json,sys
from hashlib import sha256
from collections import defaultdict,Counter
from bisect import bisect_right
from itertools import combinations
from twenty_find import stream,blocks,writed
from ten_rows import digits,emit,SUBJECTS
from ending import normalize

MAP=Path("../last-gate/key.json")
CHART=json.loads(MAP.read_text())["comparison"]["rows"]
NUM=[(k,19*(a-1)+b)for k,a,b,*_ in CHART]
assert sorted(NUM)==NUM
def lookup(site):
    p=int(site.split(".")[0])
    i=bisect_right([q[0]for q in NUM],p)-1
    if i<0:return {}
    k,n=NUM[i];r=CHART[i]
    return dict(header=k,unit=r[1],gate=r[2],head=r[3],verse=r[5],ordinal=n,before=n-1,
                through=n,left_inclusive=362-n,left_exclusive=361-n)


# Deliberately broad for inspection. A suffix alone is not a verbal analysis.
WORDS=["حفظ","بلغ","كتب","رسل","واح","اسم","عدد"]
def review(w,l,a,b):
    x=max(0,a-80);y=min(len(w),b+80)
    q=dict(left=a-x,right=y-b)
    for key in WORDS:
        hits=[i for i in range(x,y)if key in w[i]and not a<=i<b]
        q[key]=" ".join(w[i]for i in hits);q[key+"_loc"]=" ".join(l[i]for i in hits)
    q["both"]=int(bool(q["حفظ"]and q["بلغ"]))
    q["write"]=int(bool(q["كتب"]))
    q["complete"]=int(q["left"]==q["right"]==80)
    seq=[]
    first=[]
    for i in range(b,min(len(w),b+500)):
        u=w[i] if w[i].startswith("ال")else w[i][1:] if w[i].startswith(("و","ف"))else ""
        if u in SUBJECTS:first.append(SUBJECTS.index(u)+1)
        if len(seq)<len(SUBJECTS) and u==SUBJECTS[len(seq)]:seq.append(i)
    q["prefix"]=len(seq);q["locations"]=" ".join(l[i]for i in seq)
    q["order"]=" ".join(map(str,first))
    return q


def main(root,d):
    d.mkdir()
    ref=list(csv.DictReader(open("ten-rows/directions.csv",encoding="utf8")))
    todo={r["pin"]for r in ref}
    rows=[];mapped=[]
    for p,k,f,ps in stream(root):
        if k not in todo:continue
        for sec,(w,l) in enumerate(blocks(ps),1):
            for a,b,u in digits(w):
                ix=dict(panel=p,pin=k,family=f,section=sec,site=l[a],**u)
                assert all(str(v)==ref[len(rows)][name]for name,v in ix.items())
                q=review(w,l,a,b)
                rows.append(dict(**ix,**q))
                if k=="BB00003":
                    t=lookup(l[a])
                    m=[s for s in "before through left_inclusive left_exclusive".split()if t[s]==u["value"]]
                    mapped.append(dict(**ix,**t,hits=" ".join(m)))
    assert len(rows)==len(ref)
    emit(d,"windows",rows);emit(d,"positions",mapped)
    pairs=[]
    for ix,iy in combinations(rows,2):
        if ix["value"]!=iy["value"]:continue
        pairs.append(dict(value=ix["value"],first=ix["pin"],at=ix["site"],left=ix["signs"],
                     second=iy["pin"],to=iy["site"],right=iy["signs"],identical=int(ix["signs"]==iy["signs"]),
                     same_text=int(ix["pin"]==iy["pin"]),both=int(ix["both"]and iy["both"]),
                     write_both=int(ix["write"]and iy["write"])))
    emit(d,"pairs",pairs)
    print("map",sha256(MAP.read_bytes()).hexdigest())
    print("prefix",Counter(q["prefix"]for q in rows))
    print("whole windows",sum(r["complete"]for r in rows),"preserve and send",sum(r["both"]for r in rows))
    for q in rows:
        if q["both"]or q["signs"]=="قن":
            print(q["pin"],q["site"],q["left"],q["right"],q["حفظ"],q["بلغ"],q["كتب"],q["prefix"])
    print("same-value pairs",len(pairs),"with both",sum(q["both"]for q in pairs))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
