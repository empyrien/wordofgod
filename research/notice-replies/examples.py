"""Detect eligible whole embedded works using the previous rule before retrieving.
python3 -B examples.py RAW NEW_OUT
"""
import csv
from hashlib import sha256
import sys
from itertools import accumulate
from bisect import bisect_right,bisect_left
from collections import Counter,defaultdict
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'order-recovery'))
from find import read, locate, U
OLD=HERE.parent/'order-recovery/search/blocks.csv'
SKIP='BH00027'


def bounds(ws,a,b):
    pos=list(accumulate(map(len,ws),initial=0))
    assert 0<=a<b<=pos[-1]
    return bisect_right(pos,a)-1,bisect_left(pos,b)


def extend(rec,pages,words):
    indexed={p for a in pages.values() for n,p in a}
    items=[U.Query(p,rec[p]['family'],0,0,0,len(ws),0,'',''.join(ws),'')
        for p,ws in sorted(words.items()) if p not in indexed and rec[p]['family']!=SKIP and len(ws)>=60]
    print('New candidate set',len(items),flush=True)
    edges=U.edge_seeds(items)
    targets={c.pin:c.text for c in items}
    table=[]
    for h,ws in sorted(words.items()):
        if rec[h]['family']==SKIP or len(ws)<120:continue
        s=''.join(ws)
        limits=(len(''.join(ws[:30])),len(s)-len(''.join(ws[-30:])))
        found=list(locate(items,edges,h,s,limits))
        chosen=[]
        for p,a,b,d,c in sorted(found,key=lambda r:(-len(targets[r[0]]),r[3],r[0],r[1])):
            use=all((a>=z or b<=j) and r!=p and targets[r]!=targets[p] for r,j,z in chosen)
            if use:chosen.append((p,a,b))
            table.append([h,rec[h]['family'],p,len(targets[p]),a,b,d,c,int(use)])
    return table,len(items)


def choose(source,records,words,prior,rec,targets):
    review=[]
    occupied=set()
    for row in sorted(records,key=lambda r:fingerprint(r[0],r[2],r[4])):
        h,fam,p,n,a,b,d,c,retained=row
        k,t=bounds(words[h],int(a),int(b))
        phrase=any(U.REPORT.fullmatch(w) for w in words[h][max(0,k-7):k])
        stop=any(U.STOP.fullmatch(w) for w in words[h][max(0,t-2):t+3])
        text=''.join(words[p])
        assert fam==rec[h]['family'] and len(text)==int(n)
        selected='kept'
        if fam==SKIP or rec[p]['family']==SKIP:selected='example'
        elif int(retained)!=1:selected='overlap'
        elif fam in prior:selected='earlier'
        elif min(k,len(words[h])-t)<60:selected='edge'
        elif fam in occupied:selected='host'
        else:
            occupied.add(fam)
            if text in targets:selected='target'
            else:targets.add(text)
        review.append([source,h,fam,p,a,b,k,t,int(phrase),int(stop),selected])
    return review


def fingerprint(h,p,a):
    return sha256(f'notice26|{h}|{p}|{a}'.encode()).hexdigest()


def main(raw,out):
    assert bounds(['a','bbb','ccc','d'],2,6)==(1,3)
    assert bounds(['a','bbb','ccc','d'],1,7)==(1,3)
    U.check()
    rec,pages,words=read(raw)
    with OLD.open() as f:fields,*known=csv.reader(f)
    assert len(known)==55
    new,count=extend(rec,pages,words)
    out.mkdir()
    U.write(out,'extension.csv',' '.join(fields),new)
    targets=set()
    benchmark=choose('benchmark',known,words,set(),rec,targets)
    extension=choose('extension',new,words,{r[1] for r in known},rec,targets)
    U.write(out,'inclusions.csv','panel report family block start stop left right introduced closed decision',benchmark+extension)
    counts=dict(new_possible=count,benchmark=Counter(r[-1] for r in benchmark),extension=Counter(r[-1] for r in extension))
    (out/'counts.json').write_text(json.dumps(counts,sort_keys=True,indent=2)+'\n')
    print(counts)


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main(*(Path(p) for p in sys.argv[1:]))
