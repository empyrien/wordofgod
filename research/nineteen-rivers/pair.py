"""Change each adjacent order once and retain all exact longest matches.
python3 -B pair.py RAW OUTPUT
"""
from collections import Counter
from pathlib import Path
import sys
from paris import transcribed, MASTER
from order import read, write, lcs, masks, matched, fold, items, raw_text, PIN

CUT=19


def switches(left,right):
    idx=masks(right)
    for i in range(len(left)-1):
        order=left[:]
        order[i],order[i+1]=order[i+1],order[i]
        yield dict(item=i+1+CUT,following=i+2+CUT,length=lcs(idx,order))


def main(raw,out):
    data=list(items(raw_text(raw,PIN)))
    a=[u[0][1] for _,_,u in data][CUT:]
    b=[fold(t['closing_3']) for t in read(MASTER)][CUT:]
    assert len(a)==326 and len(b)==342
    ceiling=sum((Counter(a)&Counter(b)).values())
    print('Observed',len(matched(a,b)),'of',ceiling)
    assert len(matched(a,b))==233 and ceiling==234
    left=list(switches(a,b))
    right=list(switches(b,a))
    for rows,source,n in [(left,'inventory',164),(right,'summary',171)]:
        best=[r['item'] for r in rows if r['length']==ceiling]
        assert best==[n]
        for r in rows:r['source']=source
        print(source,Counter(r['length'] for r in rows),'at ceiling',best)
    coords=list(range(CUT+1,len(data)+1))
    j=164-1-CUT
    coords[j],coords[j+1]=coords[j+1],coords[j]
    revised=[a[i-1-CUT] for i in coords]
    forward=matched(revised,b)
    backward=matched(revised[::-1],b[::-1])
    reversed_path=[(len(revised)+1-i,len(b)+1-k) for i,k in backward[::-1]]
    assert len(forward)==ceiling
    print('Two backtracks agree',forward==reversed_path)
    rows=[dict(item=coords[i-1],row=k+CUT) for i,k in forward]
    assert rows==[dict(item=coords[i-1],row=k+CUT) for i,k in reversed_path]
    paris,unc=transcribed()
    for x,y in [(165,171),(164,172)]:
        assert dict(item=x,row=y) in rows
        assert len(data[x-1][2])==2
        w=data[x-1][2][0][1]
        assert a.count(w)==b.count(w)==1
        assert paris[y+1]==b[y-1-CUT]==w and y+1 not in unc
        print('PI',x,'Summary',y,'Paris',y+1,w,data[x-1][2][1][1])
    out.mkdir(exist_ok=True,parents=True)
    write(out/'switches.csv','source item following length',left+right)
    write(out/'single_pair.csv','item row',rows)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
