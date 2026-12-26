"""Count the BB00003 entries and keep the unaltered inventory positions.
python3 -B list_count.py RAW OUTPUT [PRIVATE_LIST]
"""
from collections import Counter
from pathlib import Path
import sys
from springs import fold,read,write

PIN='BB00003'
# In three paragraphs a single word occurs where the rest of the litany
# suggests two. Keep the original form as a separate incomplete entry.
SINGLETON={1586:{4},1611:{1},1616:{4}}


def raw_text(raw,pin):
    data={}
    for l in (raw/'forms.tsv').open():
        if not l.startswith(pin):continue
        h,p,*w=l.split()
        if w:data[int(p)]=w
    return data


def items(w):
    for p in range(1576,1658):
        chunks=[(i,fold(s)) for i,s in enumerate(w[p],1)
                if (p!=1576 or i>6) and fold(s)!='و']
        start,n=0,1
        while start<len(chunks):
            length=1 if n in SINGLETON.get(p,set()) else 2
            unit=chunks[start:start+length]
            assert len(unit)==length
            if length==2:assert unit[-1][1].startswith('ال'), (p,n)
            yield p,n,unit
            start+=length
            n+=1


def main(raw,out,private=None):
    w=raw_text(raw,PIN)
    assert fold(w[1576][6])=='سلطان'
    data=list(items(w))
    results=[]
    for j,(p,n,unit) in enumerate(data,1):
        a,t=unit[0]
        b,s=unit[-1]
        results.append(dict(item=j,section=p,slot=n,word=a,stop=b,words=len(unit),
                            conj_before=int(a>1 and fold(w[p][a-2])=='و'),
                            conj_inside=b-a-(len(unit)-1),first=len(t),
                            second=len(s) if b!=a else 0))
    assert all(r['conj_inside']>=0 for r in results)
    seq=w[1576][6:]+[t for p in range(1577,1658) for t in w[p]]
    c=sum(fold(t)=='و' for t in seq)
    assert sum(r['conj_before']+r['conj_inside'] for r in results)==c
    assert sum(r['words'] for r in results)+c==len(seq)
    out.mkdir(exist_ok=True,parents=True)
    write(out/'inventory.csv','item section slot word stop words conj_before conj_inside first second',results)
    print('All entries',len(results),'parts',Counter(r['words'] for r in results),'tokens',len(seq),'conjunctions',c)
    print('Paragraphs',Counter(Counter(r['section'] for r in results).values()))
    if private:
        with private.open('w') as f:
            for i,(p,n,pair) in enumerate(data,1):
                print(i,p,n,*[t for j,t in pair],file=f)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
